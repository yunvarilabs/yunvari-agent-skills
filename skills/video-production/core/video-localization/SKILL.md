---
name: video-localization
description: "Prepares a video for other languages - adapted translation, dubbed voice that fits the original timing, subtitles, titles and on-screen text. Use when a video needs a dub, a second audio track, translated subtitles or multi-language metadata."
license: MIT
compatibility: "Requires FFmpeg."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "ffmpeg"
---

# Video localization

1. **Freeze the original.** Final cut, final script, separate stems (speech, music, effects). Without stems the music would have to be rebuilt under the new voice.
2. **Glossary.** Names, places, recurring phrases, what stays untranslated, polite or informal address, tone of each character.
3. **Adapt, do not translate word for word.** Each line has a time budget: its original length plus the pause after it. Jokes, idioms, units and cultural references get an equivalent. Read it aloud.
4. **Voice.** One voice per character over all episodes. Measure each line. Too long: shorten the text first, then up to about 8 % faster (`atempo`). Too short: leave a pause. Never cut a word.
5. **Mix** with the same music and effects, the same loudness and exactly the original length (within one frame).
6. **Subtitles** for the dub come from the dubbed text; subtitles for the original voice come from the translation. They are different files.
7. **On-screen text, title, description, thumbnail**: translate for how people search in that language.

## Check
- Same length as the original: compare `ffprobe` durations.
- A native speaker, or at least a second independent pass, has read names, numbers and jokes. Otherwise write "not reviewed by a native speaker".
- The beginning, middle and end of the dub start with the picture.
- YouTube: a second audio track is uploaded to the same video; do not publish duplicates per language unless that is the plan.
- Voice cloning only with the consent of the person.
