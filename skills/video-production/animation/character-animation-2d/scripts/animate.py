#!/usr/bin/env python3
"""Animate a cut-out (layered PNG) 2D character: lip sync from audio, blinking, breathing, jointed limbs.

  python animate.py check  rig.json
  python animate.py lipsync voice.wav --out mouth.json
  python animate.py render rig.json OUT.mp4 [--audio voice.wav] [--seconds 4] [--motion motion.json] [--background bg.png] [--seed 1]

rig.json (paths are relative to it, pixels are canvas pixels):
  {"canvas": [1080, 1080], "parts": [
     {"name": "torso", "image": "torso.png", "at": [400, 420], "pivot": [540, 800], "z": 1},
     {"name": "head",  "image": "head.png",  "at": [430, 180], "pivot": [540, 430], "z": 3, "parent": "torso"},
     {"name": "mouth", "at": [500, 340], "pivot": [540, 360], "z": 4, "parent": "head",
      "images": {"rest": "m_rest.png", "M": "m_m.png", "E": "m_e.png", "A": "m_a.png", "O": "m_o.png"}},
     {"name": "eyes",  "at": [470, 270], "pivot": [540, 290], "z": 4, "parent": "head", "images": {"open": "e_open.png", "closed": "e_closed.png"}}]}
  "at" is where the image's top-left corner lies, "pivot" is the joint it turns around.
motion.json: {"arm_l": {"rot": [[0, 0], [0.5, 35], [1.0, 0]]}, "torso": {"dy": [[0, 0], [1, -12]]}}   keys: rot (degrees), dx, dy
"""
import argparse
import json
import os
import random
import subprocess
import sys

import cv2
import numpy as np

SHAPES = ["rest", "M", "E", "A", "O"]
HOLD = 3            # frames every mouth shape stays at least; faster changes look like flicker


def load_png(f):
    im = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_UNCHANGED) if os.path.isfile(f) else None
    return im


def check(path):
    """Returns (rig, images, problems)."""
    if not os.path.isfile(path):
        sys.exit(f"ERROR: file not found: {path}")
    rig, base, bad, im = json.load(open(path, encoding="utf-8-sig")), os.path.dirname(os.path.abspath(path)), [], {}
    W, H = rig["canvas"]
    parts = {p["name"]: p for p in rig["parts"]}
    if len(parts) != len(rig["parts"]):
        bad.append("two parts share a name")
    for n, p in parts.items():
        for key, f in (p.get("images") or {"": p.get("image", "")}).items():
            a = load_png(os.path.join(base, f))
            if a is None:
                bad.append(f"{n}: image missing or unreadable: {f}")
                continue
            if a.ndim < 3 or a.shape[2] != 4 or a[..., 3].min() == 255:
                bad.append(f"{n}: {f} has no transparency, it would cover what is behind it")
                a = cv2.cvtColor(a, cv2.COLOR_GRAY2BGRA if a.ndim == 2 else cv2.COLOR_BGR2BGRA) if a.ndim == 2 or a.shape[2] == 3 else a
            elif a[..., 3].max() == 0:
                bad.append(f"{n}: {f} is fully transparent")
            if (a[..., 3] > 0)[[0, -1]].any() or (a[..., 3] > 0)[:, [0, -1]].any():
                bad.append(f"{n}: {f} touches its image border, the edge may be cut off")
            im[n, key] = a
        if not (0 <= p["pivot"][0] <= W and 0 <= p["pivot"][1] <= H):
            bad.append(f"{n}: pivot is outside the canvas")
        seen, q = {n}, p.get("parent")
        while q:
            if q not in parts or q in seen:
                bad.append(f"{n}: parent '{q}' is unknown or forms a loop")
                break
            seen.add(q)
            q = parts[q].get("parent")
    if "mouth" in parts and not set(SHAPES) <= set(parts["mouth"].get("images", {})):
        bad.append("mouth: needs the images " + ", ".join(SHAPES))
    if "eyes" in parts and not {"open", "closed"} <= set(parts["eyes"].get("images", {})):
        bad.append("eyes: needs the images open and closed")
    return rig, im, bad


def lipsync(audio, fps):
    """One mouth shape per frame, from loudness and brightness of the sound."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32)
    if r.returncode or not len(x):
        sys.exit(f"ERROR: not readable audio: {audio}")
    n, win = int(np.ceil(len(x) / 16000 * fps)), 640
    x = np.pad(x, (win, win))
    rms, centre = np.zeros(n), np.zeros(n)
    f = np.fft.rfftfreq(win, 1 / 16000)
    for i in range(n):
        c = win + int((i + .5) / fps * 16000)
        w = x[max(0, c - win // 2):c + win // 2]
        w = np.pad(w, (0, win - len(w)))
        rms[i] = np.sqrt((w ** 2).mean())
        s = np.abs(np.fft.rfft(w * np.hanning(win)))[f > 150]
        centre[i] = (s * f[f > 150]).sum() / (s.sum() + 1e-9)
    loud = rms / max(np.percentile(rms, 95), 1e-3)
    voiced = loud > .10
    mid = np.median(centre[voiced]) if voiced.any() else 1
    raw = ["rest" if v < .10 else "M" if v < .24 else ("O" if c < mid * .8 else "A") if v > .55 else ("E" if c >= mid else "O") for v, c in zip(loud, centre)]
    out = raw[:1]
    since = 1
    for s in raw[1:]:                            # hold each shape for a minimum time
        if s != out[-1] and since >= HOLD:
            out.append(s)
            since = 1
        else:
            out.append(out[-1])
            since += 1
    for i in range(n - 1, -1, -1):               # the mouth closes as soon as the speech is over
        if voiced[i]:
            break
        out[i] = "rest"
    return out


def blinks(n, fps, rnd):
    closed, t = set(), rnd.uniform(.8, 2.5)
    while t * fps < n:
        closed |= set(range(int(t * fps), int(t * fps) + max(2, round(.11 * fps))))
        t += rnd.uniform(2.2, 4.2)
    return closed


def curve(keys, t):
    """Eased interpolation between [time, value] keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            q = (t - t0) / (t1 - t0)
            return a + (b - a) * q * q * (3 - 2 * q)
    return keys[-1][1]


def turn(px, py, deg, dx=0, dy=0, sx=1, sy=1):
    a = np.radians(deg)
    M = np.array([[np.cos(a) * sx, -np.sin(a) * sy, 0], [np.sin(a) * sx, np.cos(a) * sy, 0], [0, 0, 1]])
    M[:2, 2] = np.array([px + dx, py + dy]) - M[:2, :2] @ [px, py]
    return M


def render(o):
    rig, im, bad = check(o.rig)
    if bad:
        sys.exit("ERROR: fix the rig first:\n  " + "\n  ".join(bad))
    if os.path.exists(o.out) and not o.overwrite:
        sys.exit("STOPPED: the output exists. Use --overwrite to replace it.")
    (W, H), fps, rnd = rig["canvas"], o.fps, random.Random(o.seed)
    if W % 2 or H % 2:
        sys.exit("ERROR: the canvas size must be even")
    motion = json.load(open(o.motion, encoding="utf-8-sig")) if o.motion else {}
    parts = {p["name"]: p for p in rig["parts"]}
    unknown = set(motion) - set(parts)
    if unknown:
        sys.exit(f"ERROR: motion for unknown parts: {', '.join(sorted(unknown))}")
    mouth = lipsync(o.audio, fps) if o.audio else []
    n = round(o.seconds * fps) if o.seconds else len(mouth) or 4 * fps
    closed = blinks(n, fps, rnd)
    pre = {k: np.dstack([a[..., :3] * (a[..., 3:] / 255.0), a[..., 3]]).astype(np.float32) for k, a in im.items()}   # premultiplied
    if o.background:
        b = cv2.imdecode(np.fromfile(o.background, np.uint8), cv2.IMREAD_COLOR)
        if b is None:
            sys.exit("ERROR: the background could not be read")
        back = cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    else:
        back = np.full((H, W, 3), 235, np.float32)
    root = next(p["name"] for p in rig["parts"] if not p.get("parent"))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    cmd += ["-i", o.audio, "-c:a", "aac", "-b:a", "192k"] if o.audio else []
    ff = subprocess.Popen(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-t", f"{n / fps:.3f}", o.out], stdin=subprocess.PIPE)
    sheet, level = [], 0.0
    for i in range(n):
        t, shape = i / fps, mouth[i] if i < len(mouth) else "rest"
        level += ((shape in "AEO") - level) * .2                      # smoothed: is the character talking?
        world = {}

        def matrix(name):
            if name not in world:
                p, m = parts[name], motion.get(name, {})
                rot, dx, dy = (curve(m[k], t) if k in m else 0 for k in ("rot", "dx", "dy"))
                sy = 1 + .006 * np.sin(2 * np.pi * t / 3.6) if name == root else 1        # breathing
                if name == "head":
                    rot += .5 * np.sin(2 * np.pi * t / 4.1) + 1.2 * level * np.sin(2 * np.pi * t / .9)
                M = turn(*p["pivot"], rot, dx, dy, 1, sy)
                world[name] = matrix(p["parent"]) @ M if p.get("parent") else M
            return world[name]
        canvas = back.copy()
        for p in sorted(rig["parts"], key=lambda p: p.get("z", 0)):
            key = "" if "images" not in p else shape if p["name"] == "mouth" else ("closed" if i in closed else "open") if p["name"] == "eyes" else next(iter(p["images"]))
            M = matrix(p["name"]) @ np.array([[1, 0, p["at"][0]], [0, 1, p["at"][1]], [0, 0, 1]], float)
            r = cv2.warpAffine(pre[p["name"], key], M[:2], (W, H), flags=cv2.INTER_LINEAR)
            canvas = canvas * (1 - r[..., 3:] / 255) + r[..., :3]
        f = np.clip(canvas, 0, 255).astype(np.uint8)
        if len(sheet) < 8 and i >= len(sheet) * n / 8:
            sheet.append(cv2.resize(f, (320, round(320 * H / W))))
        ff.stdin.write(f.tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("ERROR: ffmpeg failed")
    sheet += [np.zeros_like(sheet[0])] * (-len(sheet) % 4)
    page = os.path.splitext(o.out)[0] + "_frames.jpg"
    cv2.imencode(".jpg", cv2.vconcat([cv2.hconcat(sheet[i:i + 4]) for i in range(0, len(sheet), 4)]))[1].tofile(page)
    used = {s: mouth.count(s) for s in SHAPES if s in mouth}
    print(f"{o.out} {W}x{H} {n / fps:.2f} s, mouth frames {used or 'no audio'}, look at {page}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--fps", type=int, default=30)
    q = p.add_subparsers(dest="cmd", required=True)
    q.add_parser("check").add_argument("rig")
    a = q.add_parser("lipsync")
    a.add_argument("audio")
    a.add_argument("--out", required=True)
    a = q.add_parser("render")
    a.add_argument("rig")
    a.add_argument("out")
    a.add_argument("--audio")
    a.add_argument("--seconds", type=float)
    a.add_argument("--motion")
    a.add_argument("--background")
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--overwrite", action="store_true")
    o = p.parse_args()
    if o.cmd == "render":
        return render(o)
    if o.cmd == "lipsync":
        with open(o.out, "w", encoding="utf-8") as fh:
            json.dump({"fps": o.fps, "shapes": lipsync(o.audio, o.fps)}, fh)
        return print("Written:", o.out)
    bad = check(o.rig)[2]
    print("RIG", f"CHECK ({len(bad)})" if bad else "PASS")
    for x in bad:
        print("  ", x)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
