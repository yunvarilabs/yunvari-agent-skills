#!/usr/bin/env python3
"""Speech-first mixing and loudness measurement with FFmpeg only. Sources are never modified.

  python mix_audio.py measure FILE
  python mix_audio.py mix --speech v.wav [--music m.wav] [--effect door.wav@3.2@-8]... --out mix.wav
         [--gap 16] [--lufs -15] [--tp -1.5] [--credits "music: own recording"]

--gap: how many dB the music sits below the speech while someone talks. --effect FILE@second@dB
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile


def ff(*a):
    try:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        sys.exit("ERROR: ffmpeg was not found in PATH")
    if r.returncode:
        sys.exit("ERROR ffmpeg: " + r.stderr[-600:])
    return r.stderr


def seconds(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ERROR: not a readable media file: {f}")
    return float(r.stdout)


def measure(f):
    e = ff("-i", f, "-vn", "-af", "ebur128=peak=true,silencedetect=n=-55dB:d=1", "-f", "null", "-")
    s = e[e.rindex("Summary"):] if "Summary" in e else ""

    def last(rx):
        m = re.findall(rx, s)
        return float(m[-1]) if m else None
    return {"seconds": round(seconds(f), 2), "lufs": last(r"I:\s+(-?[\d.]+) LUFS"), "true_peak_dbtp": last(r"Peak:\s+(-?[\d.]+) dBFS"),
            "range_lu": last(r"LRA:\s+(-?[\d.]+) LU"),
            "silences": [(float(a), float(b)) for a, b in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", e)]}


def speech_parts(f):
    total = seconds(f)
    e = ff("-i", f, "-af", "silencedetect=n=-42dB:d=0.25", "-f", "null", "-")
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", e)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)] + [total]
    t, out = 0.0, []
    for a, b in zip(starts, ends):
        if a - t > .1:
            out.append((t, a))
        t = b
    if total - t > .1 and len(starts) < len(ends):
        out.append((t, total))
    return out or [(0, total)]


def rms(f, parts):
    s = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in parts[:120])
    v = re.findall(r"RMS level dB: (-?[\d.]+)", ff("-i", f, "-af", f"aselect='{s}',astats=measure_perchannel=none", "-f", "null", "-"))
    if not v:
        sys.exit(f"ERROR: no measurable sound in {f}")
    return float(v[-1])


def mix(o, tmp):
    if os.path.exists(o.out) and not o.overwrite:
        sys.exit("STOPPED: the output exists. Use --overwrite to replace it.")
    if (o.music or o.effect) and not o.credits:
        print("WARNING: no --credits given; the right to use the music or effects is not recorded")
    total, parts = o.seconds or seconds(o.speech), speech_parts(o.speech)
    fmt = "aresample=48000,aformat=channel_layouts=stereo"
    inputs, chain, names = ["-i", o.speech], [f"[0:a]{fmt},apad,atrim=0:{total}[s]"], ["[s]"]
    rep = {"speech": os.path.basename(o.speech), "music": o.music and os.path.basename(o.music), "effects": o.effect, "credits": o.credits}
    if o.music:
        m, gain, level = os.path.join(tmp, "music.wav"), 0.0, rms(o.speech, parts)
        for _ in range(3):                       # measure the real distance after ducking and correct it
            ff("-i", o.speech, "-stream_loop", "-1", "-i", o.music, "-filter_complex",
               f"[0:a]{fmt},apad,atrim=0:{total}[s];[1:a]{fmt},atrim=0:{total},asetpts=N/SR/TB,volume={gain:.2f}dB,"
               f"afade=t=in:d={min(1, total / 5):.2f},afade=t=out:st={max(0, total - min(2, total / 4)):.2f}:d={min(2, total / 4):.2f}[m];"
               "[m][s]sidechaincompress=threshold=0.02:ratio=4:attack=25:release=450:knee=4[c]", "-map", "[c]", "-c:a", "pcm_f32le", m)
            gap = level - rms(m, parts)
            if abs(gap - o.gap) < .4:
                break
            gain += gap - o.gap
        rep["music_below_speech_db"] = round(level - rms(m, parts), 1)
        inputs += ["-i", m]
        chain.append(f"[1:a]{fmt}[m]")
        names.append("[m]")
    for x in o.effect:
        try:
            f, t, g = x.rsplit("@", 2)
            t, g = float(t), float(g)
        except ValueError:
            sys.exit(f"ERROR: --effect must look like FILE@second@dB, got {x}")
        i = inputs.count("-i")
        inputs += ["-i", f]
        chain.append(f"[{i}:a]{fmt},volume={g}dB,alimiter=limit=0.5:level=false,adelay={round(t * 1000)}:all=1[e{i}]")
        names.append(f"[e{i}]")
    raw = os.path.join(tmp, "raw.wav")
    chain.append(f"{''.join(names)}amix=inputs={len(names)}:duration=first:normalize=0,atrim=0:{total}[o]")
    ff(*inputs, "-filter_complex", ";".join(chain), "-map", "[o]", "-c:a", "pcm_f32le", raw)
    # constant gain plus a peak limiter: loudnorm's dynamic mode would pump quiet scenes
    start = measure(raw)["lufs"]
    if start is None or start < -69:
        sys.exit("ERROR: the mix is silent")
    gain, lim = o.lufs - start, 10 ** ((o.tp - .3) / 20)
    codec = ["-c:a", "pcm_s16le"] if o.out.lower().endswith(".wav") else ["-c:a", "aac", "-b:a", "192k"]
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    for _ in range(3):
        ff("-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit={lim:.4f}:attack=3:release=80:level=false,aresample=48000",
           "-ar", "48000", *codec, o.out)
        res = measure(o.out)
        if abs(res["lufs"] - o.lufs) < .4 and res["true_peak_dbtp"] <= o.tp + .1:
            break
        gain += o.lufs - res["lufs"]
        lim *= 10 ** (min(0, o.tp - res["true_peak_dbtp"]) / 20)
    rep["result"] = res
    with open(os.path.splitext(o.out)[0] + "_audio_report.json", "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False))
    ok = abs(res["lufs"] - o.lufs) < 1 and res["true_peak_dbtp"] <= o.tp + .2 and (not o.music or abs(rep["music_below_speech_db"] - o.gap) < 1.5)
    print("AUDIO", "PASS" if ok else "CHECK")
    return 0 if ok else 1


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="cmd", required=True)
    q.add_parser("measure").add_argument("file")
    a = q.add_parser("mix")
    a.add_argument("--speech", required=True)
    a.add_argument("--music")
    a.add_argument("--effect", action="append", default=[])
    a.add_argument("--out", required=True)
    a.add_argument("--gap", type=float, default=16)
    a.add_argument("--lufs", type=float, default=-15)
    a.add_argument("--tp", type=float, default=-1.5)
    a.add_argument("--seconds", type=float)
    a.add_argument("--credits")
    a.add_argument("--overwrite", action="store_true")
    o = p.parse_args()
    if o.cmd == "measure":
        print(json.dumps(measure(o.file), indent=1))
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        return mix(o, tmp)


if __name__ == "__main__":
    sys.exit(main())
