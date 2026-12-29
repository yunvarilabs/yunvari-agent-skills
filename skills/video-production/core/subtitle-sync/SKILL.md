---
name: subtitle-sync
description: "Creates SRT and ASS subtitles from the measured length of voice-over files and checks subtitles for overflow, reading speed, overlap and drift, in horizontal and vertical layouts. Use when asked for subtitles or captions, or when subtitles are out of sync."
license: MIT
compatibility: "Requires Python 3.9+, FFmpeg, Pillow."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python ffmpeg pillow"
---

# Subtitle sync

```
python scripts/subtitles.py make plan.json --out DIR/name [--vertical]
python scripts/subtitles.py check name.srt --video v.mp4 --words final_words.json [--vertical]
```
`plan.json`: `[{"audio": "s1.wav", "text": "...", "start": 0.0, "words": "s1_words.json"}]`

- The text comes from the **script**. Start and end come from the measured audio; `start` is the real position in the video.
- Give `words` (from `speech-transcription`) when you have it: splits inside a line then follow the voice instead of an estimate.
- For `check --words`, transcribe the **finished video**. Word times of single lines do not know the total time.
- At most two lines, at most 23 characters per second, inside the safe area. Vertical leaves 420 px free at the bottom for the buttons of the apps.
- Fonts: Arial or DejaVu Sans Bold is found automatically; otherwise `--font FILE.ttf`. The font must contain the letters of the language.

## Burning in or attaching
- Prefer a separate SRT for YouTube; burn in only for vertical clips.
- Burn in: copy the `.ass` file into the working folder and use a relative name, `-vf ass=name.ass`. A Windows drive letter breaks the filter.
- Attach: `-c copy -c:s mov_text`.
