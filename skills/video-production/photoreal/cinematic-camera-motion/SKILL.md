---
name: cinematic-camera-motion
description: "Turns a still image into a video shot with smooth camera movement - zoom, pan, tilt, Ken Burns, handheld or layered parallax - without jitter or black edges. Use when asked to animate a photo or still, add a slow zoom, a Ken Burns effect or parallax."
license: MIT
compatibility: "Requires Python 3.9+, FFmpeg, NumPy, OpenCV."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python ffmpeg numpy opencv"
---

# Cinematic camera motion

```
python scripts/camera_move.py IMAGE OUT.mp4 --move slow_push --seconds 5 --focus .5,.4
python scripts/camera_move.py OUT.mp4 --move parallax --layer background.png:0 --layer person.png:1
```
Vertical: `--size 1080x1920`. `--focus` is x,y from 0 to 1.

| Scene | Movement |
|---|---|
| emotion, face | `slow_push`, focus on the eyes |
| showing a place | `pan_left`, `pan_right`, `pull_out` |
| tension | `push_in`, `handheld --strength .5` |
| object, clue | `push_in` with the focus on it, `ken_burns` |
| calm between moving shots | `static` |

- Do not repeat the same movement and direction in neighbouring shots.
- Shots of 3-6 s; with speech, cut at the end of a sentence.
- Parallax only when foreground and background are cleanly separated. The far layer must be **complete** (the area behind the person is filled), otherwise the tool refuses it.

Warnings: `cropped` (a face may be outside the frame), `enlargement` (source too small), `fast zoom`. Then look at the first, middle and last frame.
