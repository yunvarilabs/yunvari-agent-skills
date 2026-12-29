---
name: character-animation-2d
description: "Animates layered 2D cartoon characters made of transparent PNG parts - joints, lip sync from audio, blinking, breathing and gestures - and checks the rig for errors. Use when a cartoon character should talk, blink, wave or move. Not for photoreal images."
license: MIT
compatibility: "Requires Python 3.9+, FFmpeg, NumPy, OpenCV."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python ffmpeg numpy opencv"
---

# 2D character animation

```
python scripts/animate.py check  rig.json
python scripts/animate.py render rig.json OUT.mp4 --audio voice.wav --motion motion.json --background room.png
```
Then open `OUT_frames.jpg`. `python scripts/animate.py --help` shows the format of `rig.json` and `motion.json`; `examples/rig.json` is a complete example.

## Prepare the parts
- One transparent PNG per part, not touching its image border. Overlap the parts at the joints so that no gap opens when they turn.
- `pivot` is the joint in canvas pixels: neck, shoulder, elbow, hip. `parent` makes a part follow another one (hand → forearm → upper arm → torso).
- `mouth` needs `rest, M, E, A, O`; `eyes` needs `open, closed`. Both are children of `head`.
- `z` is the order from back to front.

## Acting
- Lip sync comes from the loudness and brightness of the voice; each shape stays at least three frames. It is a good approximation, not phoneme recognition.
- Blinks last 0.11 s, every 2-4 s. Use another `--seed` per character so they do not blink together.
- A character that listens still breathes, blinks and looks at the speaker.
- A gesture starts slightly before the word it belongs to, with one arm. Settle back after it.
- Walking: a foot on the ground must not slide. Move the character by exactly the step length.

Never change the original character files; new clothes or poses get a new folder. If a character is one single image, arms and legs cannot move separately: say so instead of faking it.
