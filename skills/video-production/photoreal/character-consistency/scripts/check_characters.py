#!/usr/bin/env python3
"""Compare scene images with character references (face similarity + clothing colour). A pre-filter, not proof of identity.

  python check_characters.py --ref REF_DIR --scenes DIR_OR_FILE... --out REPORT_DIR [--plan plan.json]

The reference file name starts with the character code: K01.jpg, K01_side.jpg -> K01.
plan.json lists who should be visible: {"scene01.png": ["K01", "K03"]}
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import cv2
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_models import MODELS, model_dir  # noqa: E402

SAME, UNSURE = 0.363, 0.28       # SFace cosine: above SAME probably the same person, between the two unclear
IMAGES = {".jpg", ".jpeg", ".png", ".webp"}


def read(f):
    return cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR) if os.path.isfile(f) else None


def images(p):
    return sorted(f for f in Path(p).iterdir() if f.suffix.lower() in IMAGES)


def clothing(im, box):
    x, y, w, h = box
    H, W = im.shape[:2]
    p = im[max(0, int(y + 1.45 * h)):min(H, int(y + 3 * h)), max(0, int(x - .5 * w)):min(W, int(x + 1.5 * w))]
    if p.size == 0 or p.shape[0] < h * .5:
        return None
    hist = cv2.calcHist([cv2.cvtColor(p, cv2.COLOR_BGR2HSV)], [0, 1], None, [18, 8], [0, 180, 0, 256])
    return cv2.normalize(hist, None, 1, 0, cv2.NORM_L1)


class Faces:
    def __init__(self):
        det, rec = (model_dir() / n for n in MODELS)
        for f in (det, rec):
            if not f.is_file():
                sys.exit(f"ERROR: face model missing: {f}\nRun fetch_models.py once, or set YAS_FACE_MODELS.")
        self.det = cv2.FaceDetectorYN.create(str(det), "", (320, 320), 0.75, 0.3, 50)
        self.rec = cv2.FaceRecognizerSF.create(str(rec), "")

    def find(self, im):
        k = min(1.0, 1280 / max(im.shape[:2]))
        small = cv2.resize(im, None, fx=k, fy=k) if k < 1 else im
        self.det.setInputSize((small.shape[1], small.shape[0]))
        _, found = self.det.detect(small)
        out = []
        for v in (found if found is not None else []):
            v = v.copy()
            v[:14] /= k
            pts = v[4:14].reshape(5, 2)          # right eye, left eye, nose, mouth corners
            eyes = np.linalg.norm(pts[1] - pts[0])
            side = eyes < .30 * v[2] or abs(pts[2, 0] - (pts[0, 0] + pts[1, 0]) / 2) > .32 * max(eyes, 1)
            f = self.rec.feature(self.rec.alignCrop(im, v)).ravel().copy()
            out.append({"box": [int(a) for a in v[:4]], "side": bool(side), "f": f / np.linalg.norm(f), "cloth": clothing(im, v[:4])})
        return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ref", required=True)
    p.add_argument("--scenes", nargs="+", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--plan")
    p.add_argument("--min-face", type=int, default=90, help="faces smaller than this many pixels are not measured")
    o = p.parse_args()
    if not os.path.isdir(o.ref):
        sys.exit(f"ERROR: reference folder not found: {o.ref}")
    det, refs = Faces(), {}
    for f in images(o.ref):
        im = read(f)
        faces = det.find(im) if im is not None else []
        if not faces:
            print("WARNING no face found in reference:", f.name)
            continue
        refs.setdefault(re.split(r"[_\-. ]", f.name)[0], []).append(max(faces, key=lambda a: a["box"][2] * a["box"][3]))
    if not refs:
        sys.exit("ERROR: no usable reference face")
    codes = sorted(refs)

    def score(face, code):
        return max(float(face["f"] @ r["f"]) for r in refs[code])
    for i, a in enumerate(codes):
        for b in codes[:i]:
            s = max(score(x, b) for x in refs[a])
            if s > SAME:
                print(f"NOTE references {b} and {a} look alike ({s:.2f}): their matches can be confused")
    plan = json.loads(Path(o.plan).read_text(encoding="utf-8-sig")) if o.plan else {}
    scenes = [f for s in o.scenes for f in (images(s) if os.path.isdir(s) else [Path(s)])]
    os.makedirs(o.out, exist_ok=True)
    report, sheet = [], []
    for f in scenes:
        im, name = read(f), f.name
        if im is None:
            report.append({"file": name, "status": "UNREADABLE", "notes": ["the file could not be opened"]})
            continue
        faces, notes = [], []
        for y in det.find(im):
            if min(y["box"][2:]) < o.min_face or y["side"]:
                faces.append({"box": y["box"], "status": "not_measurable", "why": "side view" if y["side"] else "too small"})
                continue
            every = {c: round(score(y, c), 3) for c in codes}
            best = max(every, key=every.get)
            d = {"box": y["box"], "closest": best, "similarity": every[best], "all": every,
                 "status": "match" if every[best] >= SAME else "unsure" if every[best] >= UNSURE else "no_match"}
            col = [cv2.compareHist(y["cloth"], r["cloth"], cv2.HISTCMP_CORREL) for r in refs[best]
                   if y["cloth"] is not None and r["cloth"] is not None]
            if col:
                d["clothing_colour"] = round(float(max(col)), 2)
                if d["status"] == "match" and max(col) < 0.05:
                    d["note"] = "clothing colour differs from the reference (light or outfit may have changed)"
            faces.append(d)
        measured = [y for y in faces if "all" in y]
        want = plan.get(name)
        if want is not None:
            for c in want:
                if c not in refs:
                    notes.append(f"no reference for {c}")
                elif measured and len(measured) == len(faces) and max(y["all"][c] for y in measured) < UNSURE:
                    notes.append(f"expected {c} is not similar to any face")
            for y in measured:
                if want and max(y["all"].get(c, -1) for c in want) < UNSURE:
                    notes.append(f"a face unlike the expected people (closest {y['closest']} {y['similarity']})")
        elif any(y["status"] in ("unsure", "no_match") for y in measured):
            notes.append("a face unlike the references (it may be an extra)")
        status = "SUSPECT" if notes else "NO_FACE" if not faces else "NOT_MEASURABLE" if not measured else "MATCH"
        report.append({"file": name, "status": status, "notes": notes, "faces": faces})
        if notes:
            q = max(2, im.shape[1] // 600)
            for y in faces:
                x, yy, w, h = y["box"]
                cv2.rectangle(im, (x, yy), (x + w, yy + h), (0, 200, 0) if y["status"] == "match" else (0, 0, 255), q)
                cv2.putText(im, f"{y.get('closest', '?')} {y.get('similarity', '')}", (x, max(20, yy - 8)), 0, q * .35, (0, 255, 255), q)
            t = cv2.resize(im, (480, round(480 * im.shape[0] / im.shape[1])))
            t = cv2.copyMakeBorder(t, 28, 0, 0, 0, cv2.BORDER_CONSTANT)
            cv2.putText(t, name[-46:], (6, 20), 0, .5, (255, 255, 255), 1)
            sheet.append(t)
    with open(os.path.join(o.out, "character_report.json"), "w", encoding="utf-8") as fh:
        json.dump({"warning": "Supporting check only, not proof of identity. Decide by eye.", "references": codes, "scenes": report},
                  fh, ensure_ascii=False, indent=1)
    for b in range(0, len(sheet), 12):
        S = sheet[b:b + 12]
        h = max(t.shape[0] for t in S)
        S = [cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, 0, cv2.BORDER_CONSTANT) for t in S]
        S += [np.zeros_like(S[0])] * (-len(S) % 3)
        page = cv2.vconcat([cv2.hconcat(S[i:i + 3]) for i in range(0, len(S), 3)])
        cv2.imencode(".jpg", page)[1].tofile(os.path.join(o.out, f"suspects_{b // 12 + 1:02d}.jpg"))
    count = {}
    for r in report:
        count[r["status"]] = count.get(r["status"], 0) + 1
    print(len(report), "images:", count)
    if not plan:
        print("NOTE: no --plan given; without knowing who should be there the check is weak")
    for r in report:
        if r["status"] in ("SUSPECT", "UNREADABLE"):
            print(" ", r["file"], "|", "; ".join(r["notes"]))


if __name__ == "__main__":
    main()
