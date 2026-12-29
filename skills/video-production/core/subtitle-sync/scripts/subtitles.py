#!/usr/bin/env python3
"""Build SRT + ASS subtitles from measured voice-over lengths, and check existing ones.

  python subtitles.py make plan.json --out DIR/name [--vertical] [--font FILE.ttf]
         plan.json: [{"audio": "s1.wav", "text": "...", "start": 0.0, "words": "s1_words.json"}]
         "start" missing: lines follow each other. "words" is optional (output of the speech-transcription skill).
  python subtitles.py check name.srt [--video v.mp4] [--words w.json] [--vertical]

The measured audio length decides start and end; word times only refine the splits inside a line.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys

from PIL import ImageFont

FONTS = ["C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"]
# (canvas, font size, side margin, bottom margin)
WIDE, TALL = ((1920, 1080), 54, 190, 70), ((1080, 1920), 64, 130, 420)


def font(o, size):
    for f in [o.font or os.environ.get("YAS_FONT"), *FONTS]:
        if f and os.path.isfile(f):
            return ImageFont.truetype(f, size)
    print("NOTE: no known bold font found, line widths are approximate. Use --font FILE.ttf")
    return ImageFont.load_default(size)


def norm(t):
    return re.sub(r"[^\w]", "", t.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i"))


def seconds(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ERROR: not a readable media file: {f}")
    return float(r.stdout)


def stamp(x, ass=False):
    if ass:
        c = round(x * 100)
        return f"{c // 360000}:{c % 360000 // 6000:02d}:{c % 6000 // 100:02d}.{c % 100:02d}"
    m = round(x * 1000)
    return f"{m // 3600000:02d}:{m % 3600000 // 60000:02d}:{m % 60000 // 1000:02d},{m % 1000:03d}"


class Layout:
    def __init__(self, o):
        (self.w, self.h), self.size, self.side, self.bottom = TALL if o.vertical else WIDE
        self.font, self.room = font(o, self.size), self.w - 2 * self.side

    def width(self, t):
        return self.font.getlength(t)

    def wrap(self, t):
        """At most two balanced lines; None if the text does not fit."""
        if self.width(t) <= self.room:
            return t
        w, best = t.split(), None
        for i in range(1, len(w)):
            a, b = " ".join(w[:i]), " ".join(w[i:])
            m = max(self.width(a), self.width(b))
            if m <= self.room and (best is None or m < best[0]):
                best = (m, a + "\n" + b)
        return best and best[1]

    def split(self, text):
        out = []
        for c in re.findall(r".+?(?:[.!?…]+[\"'”’)]*(?=\s|$)|$)", " ".join(text.split())):
            c = c.strip()
            while c:
                if self.wrap(c):
                    out.append(c)
                    break
                w = c.split()
                n = len(w)
                while n > 1 and not self.wrap(" ".join(w[:n])):
                    n -= 1
                stops = [i for i in range(max(1, n // 2), n + 1) if w[i - 1][-1] in ",;:—"]
                n = stops[-1] if stops else n
                out.append(" ".join(w[:n]))
                c = " ".join(w[n:])
        merged = []
        for c in out:                            # very short leftovers join the part before them
            if merged and len(c) < 12 and self.wrap(merged[-1] + " " + c):
                merged[-1] += " " + c
            else:
                merged.append(c)
        return merged


def load_words(path):
    return json.load(open(path, encoding="utf-8-sig"))["words"]


def time_parts(parts, length, words):
    tok = [(norm(w), i) for i, p in enumerate(parts) for w in p.split() if norm(w)]
    if words:
        W = [(norm(k["w"]), k["start"], k["end"]) for k in words]
        pairs = {}
        for a, b, n in difflib.SequenceMatcher(None, [x[0] for x in tok], [x[0] for x in W], autojunk=False).get_matching_blocks():
            pairs.update({a + k: b + k for k in range(n)})
        if len(pairs) >= .6 * len(tok):
            out = []
            for i in range(len(parts)):
                hit = [pairs[k] for k, x in enumerate(tok) if x[1] == i and k in pairs]
                out.append([W[min(hit)][1], W[max(hit)][2]] if hit else None)
            if all(out):
                return [[max(0, a - .05), min(length, b + .15)] for a, b in out], "words"
    total, t, out = sum(len(p) for p in parts), 0, []
    for p in parts:
        d = length * len(p) / total
        out.append([t, t + d])
        t += d
    return out, "estimate"


def make(o, L):
    base, end, cues, how = os.path.dirname(os.path.abspath(o.plan)), 0.0, [], {}
    for x in json.load(open(o.plan, encoding="utf-8-sig")):
        length = seconds(os.path.join(base, x["audio"]))
        start = x.get("start", end)
        end = start + length
        parts = L.split(x["text"])
        if not parts:
            continue
        times, h = time_parts(parts, length, load_words(os.path.join(base, x["words"])) if x.get("words") else None)
        how[h] = how.get(h, 0) + 1
        cues += [[start + a, start + b, L.wrap(p) or p] for p, (a, b) in zip(parts, times)]
    if not cues:
        sys.exit("ERROR: the plan has no text")
    cues.sort(key=lambda c: c[0])
    for i, c in enumerate(cues):
        limit = cues[i + 1][0] - .04 if i + 1 < len(cues) else end + .3
        c[1] = min(max(c[1], c[0] + 1.0), max(limit, c[0] + .3))
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    with open(o.out + ".srt", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(cues, 1)))
    with open(o.out + ".ass", "w", encoding="utf-8-sig", newline="\n") as fh:
        fh.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {L.w}\nPlayResY: {L.h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
                 "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
                 f"Style: Main,{L.font.getname()[0]},{L.size},&H00FFFFFF,&H00000000,&H80000000,-1,1,3,1,2,{L.side},{L.side},{L.bottom},1\n\n"
                 "[Events]\nFormat: Layer,Start,End,Style,Text\n"
                 + "".join(f"Dialogue: 0,{stamp(a, 1)},{stamp(b, 1)},Main,{t.replace(chr(10), chr(92) + 'N')}\n" for a, b, t in cues))
    print(f"{len(cues)} subtitles, {end:.2f} s, timing {how} -> {o.out}.srt/.ass")
    return check(o.out + ".srt", L, end)


def read_srt(f):
    def sec(x):
        return sum(float(a) * b for a, b in zip(x.replace(",", ".").split(":"), (3600, 60, 1)))
    out = []
    for b in re.split(r"\n\s*\n", open(f, encoding="utf-8-sig").read().replace("\r", "").strip()):
        lines = b.split("\n")
        i = next((i for i, x in enumerate(lines) if "-->" in x), None)
        if i is None:
            sys.exit("ERROR: broken subtitle block: " + b[:60])
        a, c = lines[i].split("-->")
        out.append((sec(a.strip()), sec(c.split()[0]), "\n".join(lines[i + 1:])))
    return out


def check(f, L, total=None, words=None):
    C, bad = read_srt(f), []
    for i, (a, b, t) in enumerate(C, 1):
        q = [x for x in t.split("\n") if x]
        if not q:
            bad.append(f"{i}: empty")
        if b <= a:
            bad.append(f"{i}: ends before it starts")
        if i < len(C) and b > C[i][0] + .001:
            bad.append(f"{i}: overlaps the next one")
        if len(q) > 2:
            bad.append(f"{i}: {len(q)} lines")
        if any(L.width(x) > L.room for x in q):
            bad.append(f"{i}: leaves the safe area")
        cps = len(t.replace("\n", " ")) / max(.01, b - a)
        if cps > 23:
            bad.append(f"{i}: too fast to read ({cps:.0f} characters/s)")
        if total and b > total + .5:
            bad.append(f"{i}: ends after the video")
    if words:                                    # when is the first word of each subtitle really spoken?
        tok = [(norm(w), i) for i, c in enumerate(C) for w in c[2].split() if norm(w)]
        first, diff = {}, []
        for k, (_, i) in enumerate(tok):
            first.setdefault(i, k)
        for a, b, n in difflib.SequenceMatcher(None, [x[0] for x in tok], [norm(k["w"]) for k in words], autojunk=False).get_matching_blocks():
            diff += [(i + 1, C[i][0] - words[b + k - a]["start"]) for i, k in first.items() if a <= k < a + n]
        print(f"sync: {len(diff)}/{len(C)} measured, largest offset {max((abs(d) for _, d in diff), default=0):.2f} s")
        bad += [f"{i}: {d:+.2f} s away from the speech" for i, d in diff if abs(d) > .35]
        if len(diff) < .5 * len(C):
            bad.append("fewer than half of the subtitles could be measured: sync is not verified")
    print("SUBTITLES", "PASS" if not bad else f"CHECK ({len(bad)})")
    for x in bad:
        print("  ", x)
    return not bad


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="cmd", required=True)
    m, k = q.add_parser("make"), q.add_parser("check")
    m.add_argument("plan")
    m.add_argument("--out", required=True)
    k.add_argument("srt")
    k.add_argument("--video")
    k.add_argument("--words")
    for x in (m, k):
        x.add_argument("--vertical", action="store_true")
        x.add_argument("--font")
    o = p.parse_args()
    L = Layout(o)
    ok = make(o, L) if o.cmd == "make" else check(o.srt, L, seconds(o.video) if o.video else None, load_words(o.words) if o.words else None)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
