---
name: video-quality-control
description: "Checks a rendered video for technical defects - resolution, frame rate, length, codec, black or frozen frames, black bars, loudness, clipping, silence, missing scenes and subtitle errors. Use after every render, or when asked whether a video is ready to publish."
license: MIT
compatibility: "Requires Python 3.9+, FFmpeg, NumPy, OpenCV."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python ffmpeg numpy opencv"
---

# Video quality control

```
python scripts/check_video.py VIDEO --seconds 480 --srt SUBTITLES.srt --scenes plan.json --report quality.json
```
Vertical: `--size 1080x1920`. Other loudness target: `--lufs=-17,-13`. `plan.json`: `[{"start": 0, "end": 4.2, "image": "scene01.png"}]`.

- **FAIL**: do not deliver. Fix it and run again.
- **CHECK**: open that second and look or listen. If a black pause or silence is intended, say so in the report.
- Without `--seconds`, `--srt` or `--scenes` those items were **not checked**; do not write that they passed.
- Subtitle checks need the `subtitle-sync` skill next to this one.

## Not measurable, so report it separately
1. Pictures: extract frames from the start, middle, end and each CHECK second and really look at them (fingers, text, cut-off heads, changing faces).
2. Sound: pronunciation, disturbing music. If you cannot listen, write "not listened to".
3. Subtitle drift: `subtitle-sync` with word times from the finished video.
4. Story and pace: only watching shows it. If nobody watched it, write "not watched".
