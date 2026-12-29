---
name: shorts-optimization
description: "Improves and checks vertical short videos for YouTube Shorts, Reels and TikTok - first two seconds, cutting pace, loop, safe area and text. Use when making or checking a Short, or when a long video is to be turned into short clips."
license: MIT
compatibility: "Requires Python 3.9+, FFmpeg, NumPy, OpenCV."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python ffmpeg numpy opencv"
---

# Shorts optimization

```
python scripts/check_short.py VIDEO
```
Also run `video-quality-control` with `--size 1080x1920`.

## Edit
- The first frame is the most curious picture; a voice or sound within 0.5 s. No logo, intro, fade from black or greeting.
- The first sentence raises a question whose answer comes at the end.
- Shots of 1.5-4 s. If a picture stays, change the framing.
- If the last sentence can lead into the first frame, build a loop. Do not force it.
- No separate "please subscribe" part.
- Keep faces and text away from the bottom 420 px and the right 130 px.
- Captions with at most two short lines.

## From a long video
Choose moments that make sense without context: a question with its answer, a turn, a surprising fact. Read the transcript, mark start and end, and reframe for 9:16 instead of adding black bars. Three strong clips are better than ten.

## Text
Title of 40-60 characters that does not give away the end; description of one or two sentences with a link to the long video; at most three to five relevant hashtags; one easy question as a pinned comment.

The script cannot measure whether the opening makes people curious. Watch it with and without sound.
