---
name: app-size-performance
description: "Reduces app size, start time, jank, memory and battery use of Flutter and Android apps with measurements. Use when an app is too large, starts slowly, stutters, gets hot, runs out of memory, or shows ANR errors."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# App size and performance

Measure a **release or profile** build on a real, preferably slow phone. Debug numbers mean nothing.

## Size
```
flutter build appbundle --analyze-size --target-platform android-arm64
```
or inspect the file with `android-release-readiness`. What counts is the download of one device, not the size of the AAB.

| Usually large | Action |
|---|---|
| native libraries | remove unused SDKs; users get only their ABI from an AAB |
| images | WebP or AVIF at the displayed size; vector for simple shapes |
| fonts, audio | only used weights and glyphs; compressed mono for effects |
| code | R8 with resource shrinking; test the release build afterwards |
| languages in libraries | keep only the supported ones |

Do not exclude 64-bit ARM. Leaving out x86_64 affects emulators and some Chromebooks.

## Start
Show the first useful frame, then initialise ads, analytics and remote configuration. Measure cold start: `adb shell am start -W PACKAGE/ACTIVITY`. No synchronous file, database or network work before the first frame.

## Jank
16.7 ms per frame at 60 Hz, 8.3 ms at 120 Hz. In the frame chart, decide whether the UI or the raster thread is late.
- UI: too much rebuilt, work in `build`, large JSON on the main isolate.
- Raster: large images, blur, `saveLayer`, clipping, shadows in long lists.

## Memory and battery
Open and close a screen ten times; memory must return to about the same level. Decode images at display size. Stop timers, location and animations when invisible. Batch background work and let the system choose the time.

## Report
Device, build, before, after, number of runs. Undo changes without a measurable effect. Priority: stable, then small, then fast.
