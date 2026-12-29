---
name: video-production-workflow
description: "Plans and runs a video production from idea to checked file, choosing the right path for photoreal image-based video or 2D cartoon animation. Use when asked to make a whole video, an episode or a short, or when it is unclear which production step comes next."
license: MIT
compatibility: "Requires FFmpeg."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "ffmpeg"
---

# Video production workflow

## 1. Settle first
Purpose and platform, length, 16:9 or 9:16, language, photoreal or cartoon, available material, deadline. Look for an existing project template and scripts and extend them; do not build a second pipeline.

**Never mix the two paths in one scene**: photoreal uses images plus camera movement, cartoon uses layered characters.

## 2. Steps
Load only the skills that this job needs, when their step begins.

| Step | Photoreal | Cartoon |
|---|---|---|
| Script | `turkish-storytelling` for Turkish | same |
| Characters | `ai-character-sheet-generator` | rig of transparent PNG parts |
| Shots | `ai-storyboard-to-video`, `ai-cinematic-video-director` | shot list with acting notes |
| Images | generate, then `image-grid-splitter`, `character-consistency` | `character-animation-2d` (check) |
| Voice | record or synthesise, then `speech-transcription` | same |
| Movement | `cinematic-camera-motion` | `character-animation-2d` |
| Sound | `audio-mixing` | same |
| Subtitles | `subtitle-sync` | same |
| Other languages | `video-localization` | same |
| Title, thumbnail | `youtube-packaging`, `shorts-optimization` | same |
| **Every final render** | `video-quality-control` | same |

If one of these skills is not installed, do the step with the project's own tools and say so.

## 3. Rules that save rework
- The voice decides the timing. Measure each audio file, then set shot lengths; do not stretch speech to fit pictures.
- Keep the plan in a file (scene, start, end, image, audio, movement) that all steps read.
- Render ten seconds with voice, music and subtitles first. Continue when that looks right.
- Sources are read-only; outputs go to a separate folder; never overwrite a finished video.
- Fix the failed scene, not the whole video.
- Use only material with a known licence and note its source. Publishing is the user's decision.

## 4. Done means
The quality check has no FAIL, every CHECK was looked at, and the report names what nobody has watched or listened to.
