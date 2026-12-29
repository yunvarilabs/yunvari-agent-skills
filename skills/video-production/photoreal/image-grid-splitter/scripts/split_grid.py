#!/usr/bin/env python3
"""Cut an image grid (2x2, 3x3, 4x4 ...) at its real cell borders. The source is never modified.

  python split_grid.py grid.jpg OUT_DIR --rows 3 --cols 3 [--aspect 16:9] [--size 1920x1080] [--name scene]

Writes <name>_01.png ..., grid_report.json and grid_check.jpg (the cut lines that were found).
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np


def read(path):
    if not os.path.isfile(path):
        sys.exit(f"ERROR: file not found: {path}")
    im = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)     # works with non-ASCII paths
    if im is None:
        sys.exit(f"ERROR: not a readable image: {path}")
    return im


def write(path, im):
    ok, data = cv2.imencode(os.path.splitext(path)[1], im)
    if not ok:
        sys.exit(f"ERROR: could not encode {path}")
    data.tofile(path)


def borders(im, n, axis):
    """Inner borders as (left edge, right edge, method). axis=1: vertical lines, axis=0: horizontal lines."""
    a = im.astype(np.float32)
    if axis == 0:
        a = a.transpose(1, 0, 2)
    width = a.shape[1]
    diff = np.abs(np.diff(a, axis=1)).mean(2)
    # A seam runs along the whole height, so even a low percentile of the difference stays high there.
    score = np.percentile(diff, 35, axis=0)
    base = np.median(score) + 1e-3
    flat = a.std(axis=0).mean(1) < 7                                     # one-colour column = gutter or frame
    inner = []
    for k in range(1, n):
        t = k * width / n
        r = max(6, int(width / n * 0.06))
        lo, hi = int(t) - r, int(t) + r
        run = [x for x in range(lo, hi) if flat[x]]
        if run and len(run) <= r * 1.6:
            inner.append((run[0], run[-1] + 1, "gutter"))
            continue
        i = int(score[lo:hi].argmax())
        if score[lo + i] > max(3.0, 3 * base):
            inner.append((lo + i + 1, lo + i + 1, "seam"))
        else:
            inner.append((round(t), round(t), "equal_split"))
    b0, b1 = 0, width                                                    # outer frame, at most 4 %
    while b0 < width * 0.04 and flat[b0]:
        b0 += 1
    while b1 > width * 0.96 and flat[b1 - 1]:
        b1 -= 1
    return [b0 if b0 < width * 0.04 else 0] + inner + [b1 if b1 > width * 0.96 else width]


def span(lines, i, pad):
    last = i == len(lines) - 2
    a = lines[i] if i == 0 else lines[i][1]
    b = lines[i + 1] if last else lines[i + 1][0]
    return a + (pad if i else 0), b - (0 if last else pad)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source")
    p.add_argument("out")
    p.add_argument("--rows", type=int, required=True)
    p.add_argument("--cols", type=int, required=True)
    p.add_argument("--aspect", help="16:9, 9:16 ...; the cell shape is kept if omitted")
    p.add_argument("--size", help="for example 1920x1080; original pixels are kept if omitted")
    p.add_argument("--name", default="cell")
    p.add_argument("--pad", type=int, default=2, help="safety pixels removed at inner borders")
    p.add_argument("--overwrite", action="store_true")
    o = p.parse_args()
    if o.rows < 1 or o.cols < 1 or o.rows * o.cols > 100:
        sys.exit("ERROR: rows and cols must be at least 1 (100 cells at most)")
    im = read(o.source)
    H, W = im.shape[:2]
    X, Y = borders(im, o.cols, 1), borders(im, o.rows, 0)
    files = [os.path.join(o.out, f"{o.name}_{i + 1:02d}.png") for i in range(o.rows * o.cols)]
    if os.path.abspath(o.source) in map(os.path.abspath, files):
        sys.exit("ERROR: the output would overwrite the source")
    exists = [f for f in files if os.path.exists(f)]
    if exists and not o.overwrite:
        sys.exit(f"STOPPED: {len(exists)} output file(s) already exist (first: {exists[0]}). Use --overwrite to replace them.")
    os.makedirs(o.out, exist_ok=True)

    report, thumbs = [], []
    for i, f in enumerate(files):
        r, c = divmod(i, o.cols)
        x0, x1 = span(X, c, o.pad)
        y0, y1 = span(Y, r, o.pad)
        cut, warn = 0.0, []
        if o.aspect:
            a, b = map(float, o.aspect.split(":"))
            h, w = y1 - y0, x1 - x0
            if w / h > a / b:
                nw = round(h * a / b)
                cut, x0 = 1 - nw / w, x0 + (w - nw) // 2
                x1 = x0 + nw
            else:
                nh = round(w * b / a)
                cut, y0 = 1 - nh / h, y0 + (h - nh) // 2
                y1 = y0 + nh
        cell = im[y0:y1, x0:x1]
        g = cv2.cvtColor(cell, cv2.COLOR_BGR2GRAY)
        body = g[8:-8, 8:-8]
        for side, s in {"left": g[:, :3], "right": g[:, -3:], "top": g[:3], "bottom": g[-3:]}.items():
            if s.std() < 3 and abs(float(s.mean()) - float(body.mean())) > 25 and (s.mean() < 12 or s.mean() > 243):
                warn.append(f"a flat strip may be left on the {side} edge")
        sharp = float(cv2.Laplacian(cv2.resize(g, (640, 360)), cv2.CV_64F).var())
        if g.std() < 6:
            warn.append("empty or single-colour cell")
        elif sharp < 15:
            warn.append("very blurry")
        if cut > 0.12:
            warn.append(f"{cut * 100:.0f}% cropped to reach the aspect: check the framing")
        out = cell
        if o.size:
            tw, th = map(int, o.size.lower().split("x"))
            if abs(tw / th - cell.shape[1] / cell.shape[0]) > 0.02:
                sys.exit("ERROR: --size does not match the cell shape and would stretch the picture. Add --aspect.")
            k = tw / cell.shape[1]
            if k > 2.2:
                warn.append(f"{k:.1f}x enlargement: use it only for short or detail shots")
            out = cv2.resize(cell, (tw, th), interpolation=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA)
        write(f, out)
        thumbs.append(cv2.resize(g, (32, 18)).astype(np.float32).ravel())
        report.append({"file": os.path.basename(f), "box": [int(v) for v in (x0, y0, x1, y1)],
                       "size": [int(x1 - x0), int(y1 - y0)], "sharpness": round(sharp, 1), "warnings": warn})
    for i in range(len(thumbs)):
        for j in range(i):
            if min(thumbs[i].std(), thumbs[j].std()) > 3 and np.corrcoef(thumbs[i], thumbs[j])[0, 1] > 0.97:
                report[i]["warnings"].append(f"almost identical to cell {j + 1}")
    method = {"vertical": [x[2] for x in X[1:-1]], "horizontal": [y[2] for y in Y[1:-1]]}
    with open(os.path.join(o.out, "grid_report.json"), "w", encoding="utf-8") as fh:
        json.dump({"source": os.path.basename(o.source), "source_size": [W, H], "borders": method, "cells": report},
                  fh, ensure_ascii=False, indent=1)
    k, q = im.copy(), max(2, W // 700)
    for x in X[1:-1]:
        cv2.line(k, (int(x[0]), 0), (int(x[0]), H), (0, 0, 255), q)
    for y in Y[1:-1]:
        cv2.line(k, (0, int(y[0])), (W, int(y[0])), (0, 0, 255), q)
    write(os.path.join(o.out, "grid_check.jpg"), cv2.resize(k, (1280, round(1280 * H / W))))
    print(f"{len(report)} cells written; borders: {method}")
    for r in report:
        if r["warnings"]:
            print("  WARNING", r["file"], "; ".join(r["warnings"]))
    if "equal_split" in method["vertical"] + method["horizontal"]:
        print("  WARNING some borders were not visible, an equal split was used: look at grid_check.jpg")


if __name__ == "__main__":
    main()
