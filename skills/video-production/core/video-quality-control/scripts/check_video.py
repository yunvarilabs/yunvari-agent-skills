#!/usr/bin/env python3
"""Technical check of a finished video with FFprobe/FFmpeg. The video is never modified.

  python check_video.py VIDEO [--size 1920x1080] [--fps 30] [--seconds 480] [--srt a.srt] [--scenes plan.json] [--lufs=-16.5,-13.5] [--report r.json]

plan.json: [{"start": 0, "end": 4.2, "image": "scene01.png"}] ("image" is optional)
Exit code 0: no FAIL, 1: at least one FAIL. CHECK means: a person has to look or listen there.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np


def ff(*a):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def frame(v, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-vf", "scale=640:-2",
                        "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r, np.uint8), 1) if r else None


def same_picture(im, f):
    """Does the frame come from this image? ORB + homography survive zoom and pan. None = cannot tell."""
    s = cv2.imdecode(np.fromfile(f, np.uint8), 1)
    if s is None:
        return False
    s = cv2.resize(s, (960, round(960 * s.shape[0] / s.shape[1])))
    orb = cv2.ORB_create(1500)
    a, da = orb.detectAndCompute(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), None)
    b, db = orb.detectAndCompute(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), None)
    if da is None or db is None or len(a) < 40:
        return None
    m = [x[0] for x in cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(da, db, k=2) if len(x) == 2 and x[0].distance < .75 * x[1].distance]
    if len(m) < 12:
        return False
    _, k = cv2.findHomography(np.float32([a[x.queryIdx].pt for x in m]), np.float32([b[x.trainIdx].pt for x in m]), cv2.RANSAC, 5)
    return k is not None and int(k.sum()) >= 12


def scenes(path, V, T):
    base, plan, bad, unknown, t = os.path.dirname(os.path.abspath(path)), json.load(open(path, encoding="utf-8-sig")), [], 0, 0
    for i, x in enumerate(plan, 1):
        if x["start"] > t + .1:
            bad.append(f"{i}: no scene between {t:.2f} and {x['start']:.2f}")
        t = x["end"]
        if x["start"] >= T - .04:
            bad.append(f"{i}: starts after the video ends")
            continue
        im = frame(V, min(T - .1, (x["start"] + x["end"]) / 2))
        if im is None or im.std() < 3:
            bad.append(f"{i}: empty frame")
            continue
        if x.get("image"):
            f = os.path.join(base, x["image"])
            if not os.path.exists(f):
                bad.append(f"{i}: image file missing: {x['image']}")
                continue
            k = same_picture(im, f)
            if k is False:
                bad.append(f"{i}: the frame does not look like {x['image']}")
            unknown += k is None
    if t < T - 1:
        bad.append(f"the plan ends at {t:.2f} s, the video at {T:.2f} s")
    return len(plan), unknown, bad


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video")
    p.add_argument("--size", default="1920x1080")
    p.add_argument("--fps", type=float, default=30)
    p.add_argument("--seconds", type=float)
    p.add_argument("--srt")
    p.add_argument("--scenes")
    p.add_argument("--report")
    p.add_argument("--lufs", default="-16.5,-13.5")
    o = p.parse_args()
    V, M = o.video, []

    def add(name, status, detail):
        M.append({"item": name, "status": status, "detail": detail})

    def ok(x):
        return "PASS" if x else "FAIL"
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", V], capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        sys.exit("ERROR: ffprobe was not found in PATH")
    if r.returncode:
        sys.exit("FAIL: the video could not be opened: " + r.stderr[-200:])
    J = json.loads(r.stdout)
    vs = [s for s in J["streams"] if s["codec_type"] == "video"]
    au = [s for s in J["streams"] if s["codec_type"] == "audio"]
    if not vs:
        sys.exit("FAIL: no video stream")
    v, T = vs[0], float(J["format"]["duration"])
    a, b = map(int, v["avg_frame_rate"].split("/"))
    fps = a / max(1, b)
    add("Resolution", ok(f"{v['width']}x{v['height']}" == o.size), f"{v['width']}x{v['height']} (target {o.size})")
    add("Frame rate", ok(abs(fps - o.fps) < .02), f"{fps:.3f}")
    add("Codec", ok(v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and bool(au) and au[0]["codec_name"] == "aac"),
        f"{v['codec_name']}/{v['pix_fmt']} + {au[0]['codec_name'] if au else 'NO AUDIO'}")
    add("Duration", ok(abs(T - o.seconds) <= max(.5, o.seconds * .005)) if o.seconds else "INFO", f"{T:.2f} s" + (f" (target {o.seconds})" if o.seconds else ""))
    if au:
        d = abs(float(v.get("duration", T)) - float(au[0].get("duration", T)))
        add("Audio/video length", ok(d < .25), f"difference {d:.3f} s")
    with ThreadPoolExecutor(3) as P:
        f1 = P.submit(ff, "-v", "info", "-i", V, "-an", "-vf",
                      "scale=480:-2,blackdetect=d=0.2:pic_th=0.97:pix_th=0.06,freezedetect=n=0.0003:d=2,cropdetect=limit=16:round=2:reset=0", "-f", "null", "-")
        f2 = P.submit(ff, "-i", V, "-vn", "-af", "ebur128=peak=true,silencedetect=n=-50dB:d=1.0", "-f", "null", "-") if au else None
        f3 = P.submit(ff, "-v", "error", "-xerror", "-i", V, "-f", "null", "-")
        g, s, h = f1.result().stderr, f2.result().stderr if f2 else "", f3.result()
    err = h.stderr.strip()
    add("Playable", ok(h.returncode == 0 and not err), err[:200] or "decoded from start to end")
    black = [(float(x), float(y)) for x, y in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", g)]
    inner = [x for x in black if x[0] > .6 and x[1] < T - 2.5]
    add("Black frames", "CHECK" if inner else "PASS", f"{len(black)} part(s) {black[:6]}")
    fr = re.findall(r"freeze_start: ([\d.]+)", g)
    add("Frozen picture", "CHECK" if fr else "PASS", f"{len(fr)} of 2 s or longer {fr[:8]}")
    c = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", g)
    if c:
        w, hh, full = int(c[-1][0]), int(c[-1][1]), round(480 * v["height"] / v["width"])
        good = w >= 474 and hh >= full - 6
        add("Black bars", "PASS" if good else "CHECK", "picture fills the frame" if good else f"content {w}x{hh} of 480x{full}")
    if au:
        q = s[s.rindex("Summary"):]
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", q)[0])
        tp = float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", q)[0])
        lo, hi = map(float, o.lufs.split(","))
        add("Loudness", ok(lo <= lufs <= hi), f"{lufs:.1f} LUFS (target {lo}..{hi})")
        add("True peak", ok(tp <= -.9), f"{tp:.1f} dBTP (at most -0.9)")
        S = re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", s)
        add("Silence", "CHECK" if S else "PASS", f"{len(S)} of 1 s or longer {S[:6]}")
    if o.srt:
        tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "subtitle-sync", "scripts", "subtitles.py")
        if os.path.exists(tool):
            q = subprocess.run([sys.executable, "-X", "utf8", tool, "check", o.srt, "--video", V] + (["--vertical"] if v["height"] > v["width"] else []),
                               capture_output=True, text=True, encoding="utf-8")
            add("Subtitles", "PASS" if q.returncode == 0 else "CHECK", (q.stdout + q.stderr).strip()[:600])
        else:
            add("Subtitles", "CHECK", "not checked: the subtitle-sync skill is not installed next to this one")
    if o.scenes:
        n, unknown, bad = scenes(o.scenes, V, T)
        add("Missing scenes", "CHECK" if bad else "PASS", f"{n} scenes, {unknown} not measurable {bad[:10]}")
    st = [x["status"] for x in M]
    result = "FAIL" if "FAIL" in st else "CHECK" if "CHECK" in st else "PASS"
    manual = ["character consistency", "story, acting and pacing", "listening: pronunciation, disturbing music", "picture errors such as extra fingers or broken text"]
    if o.report:
        with open(o.report, "w", encoding="utf-8") as fh:
            json.dump({"video": os.path.basename(V), "result": result, "items": M, "not_checked_automatically": manual}, fh, ensure_ascii=False, indent=1)
    for x in M:
        print(f"{x['status']:6}{x['item']}: {x['detail']}")
    print("RESULT:", result)
    print("Cannot be checked automatically:", "; ".join(manual))
    sys.exit(1 if result == "FAIL" else 0)


if __name__ == "__main__":
    main()
