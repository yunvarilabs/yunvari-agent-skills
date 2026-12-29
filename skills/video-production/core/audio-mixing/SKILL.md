---
name: audio-mixing
description: "Mixes speech, music and effects so that speech stays clear, with automatic ducking, loudness normalisation and a true-peak limit, and measures existing audio. Use when music is too loud, sound clips, voice-over needs background music, or loudness must be measured."
license: MIT
compatibility: "Requires Python 3.9+, FFmpeg."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python ffmpeg"
---

# Audio mixing

```
python scripts/mix_audio.py mix --speech voice.wav --music music.wav --effect door.wav@3.2@-8 --out mix.wav --credits "music: own recording"
python scripts/mix_audio.py measure FILE
```

## Targets
| What | Value |
|---|---|
| Finished mix for YouTube | -15 LUFS ±1, true peak at most -1.5 dBTP |
| Music below speech | 14-18 dB (`--gap 16`); 18-20 if it disturbs |
| Effects | audible, never over a word; move them by 0.2 s if needed |

The tool measures the real distance after ducking and corrects it. It uses a constant gain and a limiter, so quiet scenes are not pumped up.

- Clean the voice before mixing. Noise is raised together with the voice.
- An effect belongs to something visible or expected. Not every cut needs a whoosh.
- Use only sound with a known licence and record it in `--credits`.

`AUDIO PASS` means the numbers are right. Whether the music fits can only be heard.
