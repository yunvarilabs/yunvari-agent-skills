---
name: character-consistency
description: "Compares generated photoreal scene images with character reference images and lists the ones where a face or clothing colour differs. Use when new scene images arrive, or when asked whether a character still looks like the same person."
license: MIT
compatibility: "Requires Python 3.9+, NumPy, OpenCV."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python numpy opencv"
---

# Character consistency

Use it for fictional characters and for people who agreed to it, not to identify strangers.

One-time setup, downloads two OpenCV Zoo models (about 37 MB) and verifies their checksums:
```
python scripts/fetch_models.py
```
```
python scripts/check_characters.py --ref REF_DIR --scenes SCENE_DIR --out REPORT_DIR --plan plan.json
```
- Reference names start with the character code: `K01.jpg`, `K01_side.jpg`. Give a front and a three-quarter view per character.
- `plan.json`: `{"scene01.png": ["K01", "K03"]}`. **Always give the plan**; without it the check is weak.
- Output: `character_report.json` and `suspects_XX.jpg`.

## How far to trust it
It is a pre-filter, not proof of identity. In one production of 66 scenes, 26 had only side or small faces that could not be measured, 12 had no detectable face, and all 4 "suspects" were correct characters lying down or bending forward. Relatives and people of similar age are confused easily.

## Decide
1. Compare every `SUSPECT` and `NOT_MEASURABLE` image with the reference **by eye**.
2. Also look at what the tool does not measure: hair, glasses, jewellery, clothes within one scene, place, light, fingers, text.
3. Create an image again only if the defect is real. "Suspect" alone is not a reason.
