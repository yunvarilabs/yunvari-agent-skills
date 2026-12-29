#!/usr/bin/env python3
"""Smooth camera movement from a still image: no jitter, no black edges.

  python camera_move.py IMAGE OUT.mp4 --move push_in --seconds 5 [--size 1920x1080] [--focus .5,.4] [--strength 1] [--ease inout]
  python camera_move.py OUT.mp4 --move parallax --layer far.png:0 --layer near.png:1 [--shift .04,0]

Moves: static push_in slow_push pull_out pan_left pan_right tilt_up tilt_down ken_burns handheld parallax
"""
import argparse
import math
import os
import subprocess
import sys

import cv2
import numpy as np

# (zoom start, zoom end); pan and tilt travel across the free space that their zoom leaves
ZOOM = {"static": (1, 1), "push_in": (1, 1.25), "slow_push": (1, 1.10), "pull_out": (1.25, 1), "ken_burns": (1.05, 1.22),
        "pan_left": (1.18, 1.18), "pan_right": (1.18, 1.18), "tilt_up": (1.18, 1.18), "tilt_down": (1.18, 1.18), "handheld": (1.06, 1.06)}


def read(f, alpha=False):
    im = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_UNCHANGED if alpha else cv2.IMREAD_COLOR) if os.path.isfile(f) else None
    if im is None:
        sys.exit(f"ERROR: not a readable image: {f}")
    if im.dtype != np.uint8:
        im = (im / 257).astype(np.uint8)
    return cv2.cvtColor(im, cv2.COLOR_GRAY2BGR) if im.ndim == 2 else im


def fit(im, W, H, focus):
    """Crop to the output shape around the focus, so nothing is stretched. Returns image, new focus, cropped share."""
    h, w = im.shape[:2]
    cw, ch = (round(h * W / H), h) if w / h > W / H else (w, round(w * H / W))
    x = int(min(max(focus[0] * w - cw / 2, 0), w - cw))
    y = int(min(max(focus[1] * h - ch / 2, 0), h - ch))
    f = [min(1, max(0, v)) for v in ((focus[0] * w - x) / cw, (focus[1] * h - y) / ch)]
    return im[y:y + ch, x:x + cw], f, 1 - cw * ch / (w * h)


def ease(t, kind):
    return {"inout": t * t * t * (t * (6 * t - 15) + 10), "in": t * t, "out": 1 - (1 - t) ** 2, "linear": t}[kind]


def endpoints(move, focus, strength):
    """Two windows (centre x, centre y, size), as shares of the image. Both lie inside the image. The set of
    windows inside the image is convex, so every window between the two is inside too: no clamping, no stalls."""
    z0, z1 = (1 + (z - 1) * strength for z in ZOOM[move])
    s0, s1 = 1 / z0, 1 / z1

    def inside(c, s):
        return min(max(c, s / 2), 1 - s / 2)
    a = [inside(focus[0], s0), inside(focus[1], s0), s0]
    b = [inside(focus[0], s1), inside(focus[1], s1), s1]
    lo, hi = s0 / 2, 1 - s0 / 2
    if move == "pan_right":
        a[0], b[0] = lo, hi
    elif move == "pan_left":
        a[0], b[0] = hi, lo
    elif move == "tilt_down":
        a[1], b[1] = lo, hi
    elif move == "tilt_up":
        a[1], b[1] = hi, lo
    elif move == "ken_burns":                    # start on the far side of the focus and drift to it
        a[0], a[1] = inside(1 - focus[0], s0), inside(1 - focus[1], s0)
    return a, b


def handheld(t, room):
    """Slow sum of sines, always within the free border."""
    x = .5 * math.sin(1.9 * t) + .3 * math.sin(3.1 * t + 1) + .2 * math.sin(5.3 * t + 2)
    y = .5 * math.sin(2.3 * t + 3) + .3 * math.sin(3.7 * t) + .2 * math.sin(4.9 * t + 4)
    return x * room, y * room


def window(im, cx, cy, s, W, H, border=cv2.BORDER_REPLICATE):
    """Render at double size and average down: hides the 1/32 pixel steps of OpenCV's warp."""
    h, w = im.shape[:2]
    kx, ky = 2 * W / (s * w), 2 * H / (s * h)
    M = np.float32([[kx, 0, W - cx * w * kx], [0, ky, H - cy * h * ky]])
    return cv2.resize(cv2.warpAffine(im, M, (2 * W, 2 * H), flags=cv2.INTER_CUBIC, borderMode=border), (W, H), interpolation=cv2.INTER_AREA)


def prepare(im, W, zmax):
    """Shrink very large sources once, so wide shots do not shimmer."""
    k = 2 * W * zmax / im.shape[1]
    return cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else im


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", help="IMAGE OUT.mp4, or only OUT.mp4 for parallax")
    p.add_argument("--move", default="slow_push", choices=[*ZOOM, "parallax"])
    p.add_argument("--seconds", type=float, default=5)
    p.add_argument("--size", default="1920x1080")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--focus", default=".5,.5", help="x,y from 0 to 1")
    p.add_argument("--strength", type=float, default=1)
    p.add_argument("--ease", default="inout", choices=["inout", "in", "out", "linear"])
    p.add_argument("--layer", action="append", default=[], help="FILE:DEPTH, far to near; depth 0 stands still, 1 moves most")
    p.add_argument("--shift", default=".04,0", help="parallax travel as a share of the frame")
    p.add_argument("--overwrite", action="store_true")
    o = p.parse_args()
    if len(o.files) != (1 if o.move == "parallax" else 2):
        p.error("give IMAGE and OUT.mp4 (parallax: only OUT.mp4 and --layer)")
    out = o.files[-1]
    W, H = map(int, o.size.lower().split("x"))
    if W % 2 or H % 2 or o.seconds <= 0 or not 0 < o.strength <= 3:
        p.error("size must be even, seconds above 0, strength between 0 and 3")
    if os.path.exists(out) and not o.overwrite:
        sys.exit("STOPPED: the output exists. Use --overwrite to replace it.")
    n, warn = max(2, round(o.seconds * o.fps)), []
    if o.move == "parallax":
        if len(o.layer) < 2:
            p.error("parallax needs at least two --layer")
        dx, dy = (float(v) for v in o.shift.split(","))
        layers = []
        for spec in o.layer:
            f, d = spec.rsplit(":", 1)
            im = fit(read(f, True), W, H, (.5, .5))[0]
            # each layer is enlarged by exactly the travel it needs
            layers.append((prepare(im, W, 1.3), float(d), 1 / (1 + 2 * max(abs(dx), abs(dy)) * abs(float(d)))))
        if layers[0][0].shape[2] == 4 and layers[0][0][..., 3].min() < 255:
            sys.exit("ERROR: the first (far) layer has transparent holes. Fill the area behind the subject first.")

        def frame(i):
            q = ease(i / (n - 1), o.ease) - .5
            canvas = None
            for im, d, s in layers:
                cx, cy = .5 + q * dx * d * s, .5 + q * dy * d * s
                if canvas is None:
                    canvas = window(im[..., :3], cx, cy, s, W, H).astype(np.float32)
                elif im.shape[2] == 4:
                    a = im[..., 3:].astype(np.float32) / 255
                    r = window(np.dstack([im[..., :3] * a, a * 255]).astype(np.float32), cx, cy, s, W, H, cv2.BORDER_CONSTANT)
                    canvas = canvas * (1 - np.clip(r[..., 3:], 0, 255) / 255) + r[..., :3]
                else:
                    canvas = window(im, cx, cy, s, W, H).astype(np.float32)
            return canvas
    else:
        im, focus, cut = fit(read(o.files[0]), W, H, [float(v) for v in o.focus.split(",")])
        a, b = endpoints(o.move, focus, o.strength)
        big = W / (min(a[2], b[2]) * im.shape[1])
        if cut > .35:
            warn.append(f"{cut * 100:.0f}% of the image was cropped to fit the output shape: check the framing")
        if big > 1.6:
            warn.append(f"{big:.1f}x enlargement at the closest point: it may look soft")
        if abs(1 / b[2] - 1 / a[2]) / o.seconds > .09:
            warn.append("fast zoom: use more seconds or a lower --strength")
        im = prepare(im, W, 1 / min(a[2], b[2]))

        def frame(i):
            q = ease(i / (n - 1), o.ease)
            cx, cy, s = (a[j] + (b[j] - a[j]) * q for j in range(3))
            if o.move == "handheld":
                r = handheld(i / o.fps, (1 - s) / 2)
                cx, cy = .5 + r[0], .5 + r[1]
            return window(im, cx, cy, s, W, H)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    try:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(o.fps),
                               "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                               "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    except FileNotFoundError:
        sys.exit("ERROR: ffmpeg was not found in PATH")
    try:
        for i in range(n):
            f = np.clip(frame(i), 0, 255).astype(np.uint8)
            if i in (0, n // 2, n - 1) and any(s.max() < 6 for s in (f[:2], f[-2:], f[:, :2], f[:, -2:])):
                warn.append("a fully black edge was seen: the source may contain a black bar")
            ff.stdin.write(f.tobytes())
        ff.stdin.close()
    except BrokenPipeError:
        pass
    if ff.wait():
        sys.exit("ERROR: ffmpeg failed")
    print(f"{out} {W}x{H} {n / o.fps:.2f} s {o.move}")
    for w in dict.fromkeys(warn):
        print("  WARNING", w)


if __name__ == "__main__":
    main()
