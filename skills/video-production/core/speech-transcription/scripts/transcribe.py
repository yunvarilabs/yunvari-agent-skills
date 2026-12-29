#!/usr/bin/env python3
"""Local speech to text with word times, plus an optional comparison with the script. Nothing is uploaded.

  python transcribe.py AUDIO... --out DIR [--model small|medium] [--lang tr|en|auto] [--script script.txt]

Writes <name>_words.json, and <name>_diff.json when --script is given. The first run downloads the model.
Set YAS_WHISPER_MODELS to a folder with <model>/ subfolders to work fully offline.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys

ONES = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
TENS = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]


def turkish_number(n):
    if n == 0:
        return ["sıfır"]
    out = []
    for b, name in ((10 ** 9, "milyar"), (10 ** 6, "milyon"), (1000, "bin")):
        if n >= b:
            k, n = divmod(n, b)
            out += ([] if (b == 1000 and k == 1) else turkish_number(k)) + [name]
    if n >= 100:
        out += ([] if n // 100 == 1 else [ONES[n // 100]]) + ["yüz"]
        n %= 100
    return out + [x for x in (TENS[n // 10], ONES[n % 10]) if x]


def tokens(t, lang):
    if lang == "tr":
        t = t.replace("İ", "i").replace("I", "ı").lower().translate(str.maketrans("âîû", "aiu"))
    else:
        t = t.lower()
    out = []
    for w in re.findall(r"\d+|[^\W\d_]+", re.sub(r"(?<=\w)['’](?=\w)", "", t)):
        out += turkish_number(int(w)) if w.isdigit() and lang == "tr" and len(w) < 13 else [w]
    return out


def compare(text, words, lang="tr"):
    a, b, where = tokens(text, lang), [], []
    for i, w in enumerate(words):
        for q in tokens(w["w"], lang):
            b.append(q)
            where.append(i)
    diffs = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        x, y = "".join(a[i0:i1]), "".join(b[j0:j1])
        if op == "equal" or x == y:              # x == y: only joined or separated spelling
            continue
        kind = {"delete": "missing", "insert": "extra"}.get(op) or ("close_spelling" if difflib.SequenceMatcher(None, x, y).ratio() >= .72 else "different")
        diffs.append({"kind": kind, "script": " ".join(a[i0:i1]), "heard": " ".join(b[j0:j1]),
                      "time": words[where[min(j0, len(where) - 1)]]["start"] if where else 0})
    return {"similarity": round(difflib.SequenceMatcher(None, "".join(a), "".join(b), autojunk=False).ratio(), 3),
            "differences": diffs, "listen_to": sum(d["kind"] != "close_spelling" for d in diffs)}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("audio", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--model", default="small")
    p.add_argument("--lang", default="auto")
    p.add_argument("--script")
    p.add_argument("--device", default="cpu")
    p.add_argument("--threads", type=int, default=4)
    o = p.parse_args()
    if o.model.endswith(".en") and o.lang != "en":
        sys.exit("ERROR: .en models understand only English. Use small or medium.")
    if o.script and len(o.audio) > 1:
        sys.exit("ERROR: --script works with one audio file")
    try:
        import numpy as np
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("ERROR: faster-whisper is not installed in this Python. Install it in a separate environment: pip install faster-whisper")
    local = os.path.join(os.environ.get("YAS_WHISPER_MODELS", ""), o.model)
    model = WhisperModel(local if os.path.isdir(local) else o.model, device=o.device, compute_type="int8", cpu_threads=o.threads)
    os.makedirs(o.out, exist_ok=True)
    for f in o.audio:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True)
        x = np.frombuffer(r.stdout, np.float32).copy()
        if r.returncode or not len(x):
            sys.exit(f"ERROR: not readable audio: {f} {r.stderr.decode('utf-8', 'replace')[-200:]}")
        seg, info = model.transcribe(x, language=None if o.lang == "auto" else o.lang, word_timestamps=True, beam_size=5,
                                     vad_filter=False, condition_on_previous_text=False)
        S = list(seg)
        words = [{"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 2)} for s in S for w in (s.words or [])]
        name = os.path.splitext(os.path.basename(f))[0]
        data = {"file": os.path.basename(f), "seconds": round(len(x) / 16000, 3), "language": info.language, "model": o.model, "words": words,
                "sentences": [{"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip()} for s in S]}
        with open(os.path.join(o.out, name + "_words.json"), "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
        print(f"{name}: {data['seconds']:.1f} s, language {info.language}, {len(words)} words, model {o.model}")
        if o.script:
            c = compare(open(o.script, encoding="utf-8-sig").read(), words, info.language)
            with open(os.path.join(o.out, name + "_diff.json"), "w", encoding="utf-8") as fh:
                json.dump(c, fh, ensure_ascii=False, indent=1)
            print(f"  similarity {c['similarity']}, places to listen to: {c['listen_to']}")
            for d in c["differences"]:
                print(f"  {d['time']:7.2f} s {d['kind']:15} script='{d['script']}' heard='{d['heard']}'")


if __name__ == "__main__":
    main()
