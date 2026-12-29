#!/usr/bin/env python3
"""Measurements that matter for vertical short videos: first two seconds, cutting pace, loop.

  python check_short.py VIDEO
"""
import re
import subprocess
import sys

import cv2
import numpy as np


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    path = sys.argv[1]
    c = cv2.VideoCapture(path)
    fps, W, H = c.get(cv2.CAP_PROP_FPS) or 30, int(c.get(3)), int(c.get(4))
    K = []
    while True:
        ok, f = c.read()
        if not ok:
            break
        K.append(cv2.resize(f, (90, 160), interpolation=cv2.INTER_AREA).astype(np.float32))
    if len(K) < 10:
        sys.exit("FAIL: the video could not be read")
    T, d, warn = len(K) / fps, np.array([np.abs(a - b).mean() for a, b in zip(K, K[1:])]), []
    cuts = [i + 1 for i in range(len(d)) if d[i] > 14 and d[i] > 4 * np.median(d[max(0, i - 12):i + 13]) + 1]
    shots = np.diff([0, *cuts, len(K)]) / fps
    e = subprocess.run(["ffmpeg", "-hide_banner", "-t", "3", "-i", path, "-vn", "-af", "silencedetect=n=-38dB:d=0.1", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace").stderr
    m = re.search(r"silence_start: (-?[\d.]+)\D+silence_end: ([\d.]+)", e, re.S)
    sound = None if "Audio:" not in e else float(m[2]) if m and float(m[1]) < .05 else 0.0
    loop = float(np.corrcoef(K[0].ravel(), K[-1].ravel())[0, 1]) if K[0].std() > 1 and K[-1].std() > 1 else 0.0
    if (W, H) != (1080, 1920):
        warn.append(f"size {W}x{H}, should be 1080x1920")
    if T > 180:
        warn.append("longer than 180 seconds: YouTube does not treat it as a Short")
    if sound is None:
        warn.append("no audio track")
    elif sound > .5:
        warn.append(f"sound starts at {sound:.2f} s: begin with a voice or a sound")
    if K[0].mean() < 14:
        warn.append("dark first frame: start on a picture instead of a fade from black")
    n = int(2 * fps)
    if d[:n].mean() < .25 and not [k for k in cuts if k <= n]:
        warn.append("almost no movement in the first 2 seconds")
    if shots.max() > 7:
        warn.append(f"longest shot {shots.max():.1f} s: cut or reframe it")
    print(f"{W}x{H} {T:.1f} s | {len(cuts) + 1} shots, average {shots.mean():.1f} s, longest {shots.max():.1f} s | "
          f"first sound {'none' if sound is None else f'{sound:.2f} s'} | first/last frame similarity {loop:.2f}{' (loops)' if loop > .85 else ''}")
    for x in warn:
        print("  WARNING", x)
    print("SHORT", "CHECK" if warn else "PASS")
    print("Whether the first 2 seconds make people curious cannot be measured: watch it.")


if __name__ == "__main__":
    main()
