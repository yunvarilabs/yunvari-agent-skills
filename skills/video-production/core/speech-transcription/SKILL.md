---
name: speech-transcription
description: "Transcribes speech locally with word timestamps and compares a voice-over with its script to find missing, extra or misread words. Works offline for Turkish, English and many other languages. Use for transcribing audio or video, checking a synthetic voice against the script, or getting word times for subtitles."
license: MIT
compatibility: "Requires Python 3.9+, FFmpeg, NumPy, faster-whisper."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python ffmpeg numpy faster-whisper"
---

# Speech transcription

No audio leaves the computer. Install the engine in a separate Python environment (about 200 MB, plus the model):
```
python -m venv .venv
.venv/bin/pip install faster-whisper        # Windows: .venv\Scripts\pip
```
```
python scripts/transcribe.py VOICE.wav --out DIR --script script.txt --lang tr --model small
```
Writes `<name>_words.json` and `<name>_diff.json`. The first run downloads the model from Hugging Face; ask first, `medium` is about 1.5 GB. With `YAS_WHISPER_MODELS` set to a folder of models it works offline.

## Model
- Start with `small`. If it reports differences, repeat that file with `medium`. If both show the same place, listen to it.
- `.en` models understand only English; the script refuses them for other languages.
- `medium` needs about 3 GB of free memory on the CPU.

## Reading the result
- `missing`, `extra`, `different`: listen at that second.
- `close_spelling`: usually a recognition error, not a reading error.
- Turkish numbers are compared as words: "1985" equals "bin dokuz yüz seksen beş".
- Recognition is a hint, not proof. Do not re-record a voice only because the model heard something else.

Subtitle text comes from the script, not from the transcription: use `subtitle-sync`.
