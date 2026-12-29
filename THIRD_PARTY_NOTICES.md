# Third-party notices

These skills were written by other people. Their licence text stays inside each skill folder. They are not works of Yunvari Labs.

## ai-character-sheet-generator

- Author: Aditya Raj
- Source: https://github.com/Adityaraj0421/ai-cinematic-video-director-claude-skill (commit `14f551131e0007b6b75479b310d2dfae05289445`, version 14f5511)
- Licence: MIT ([text](skills/video-production/photoreal/ai-character-sheet-generator/LICENSE))
- Changes: none

## ai-cinematic-video-director

- Author: Aditya Raj
- Source: https://github.com/Adityaraj0421/ai-cinematic-video-director-claude-skill (commit `14f551131e0007b6b75479b310d2dfae05289445`, version 14f5511)
- Licence: MIT ([text](skills/video-production/photoreal/ai-cinematic-video-director/LICENSE))
- Changes: none

## ai-storyboard-to-video

- Author: Aditya Raj
- Source: https://github.com/Adityaraj0421/ai-cinematic-video-director-claude-skill (commit `14f551131e0007b6b75479b310d2dfae05289445`, version 14f5511)
- Licence: MIT ([text](skills/video-production/photoreal/ai-storyboard-to-video/LICENSE))
- Changes: none

## ffmpeg-skill

- Author: kajisho5
- Source: https://github.com/kajisho5/ffmpeg-skill (commit `623946d0c95a5d528abe2e83484ea9c5a111e023`, version 5.6.0)
- Licence: MIT ([text](skills/video-production/core/ffmpeg-skill/LICENSE))
- Changes: none
- Note: Only the instructions are included. They run the npm package ffmpeg-skill, which is downloaded on first use; pin it with: npm install -g ffmpeg-skill@5.6.0

## frontend-design

- Author: Anthropic
- Source: https://github.com/anthropics/skills (commit `719bc4d770751e89b8937629f83a2f87bcdef070`, version 719bc4d)
- Licence: Apache-2.0 ([text](skills/web-development/frontend-design/LICENSE.txt))
- Changes: none

## image-edit

- Author: Peter Krueck
- Source: https://github.com/peterkrueck/Claude-Code-Development-Kit (commit `ba85375181c40580e7b51ed6e273d29dd5f26aec`, version ba85375)
- Licence: MIT ([text](skills/video-production/photoreal/image-edit/LICENSE))
- Changes: Setup and script paths made independent of operating system and agent; note about dark images added; non-standard frontmatter field removed. The scripts are unchanged.

## playwright-cli

- Author: Microsoft
- Source: https://github.com/microsoft/playwright-cli (commit `030f1f2d2e9462631507ec8a4957d79d5f9ae5c5`, version 0.1.27)
- Licence: Apache-2.0 ([text](skills/common/playwright-cli/LICENSE))
- Changes: none
- Note: Needs the npm package @playwright/cli (npm install -g @playwright/cli@0.1.27).

## ponytail

- Author: DietrichGebert
- Source: https://github.com/DietrichGebert/ponytail (commit `c01848810e995f356b91dfcf5d1d24fa8c5dda67`, version c018488)
- Licence: MIT ([text](skills/common/ponytail/LICENSE))
- Changes: none
## Software and models that are not included

The skills can use these projects. Nothing of them is stored in this repository; you install them from their own sources.

- FFmpeg (LGPL/GPL), https://ffmpeg.org
- faster-whisper (MIT), https://github.com/SYSTRAN/faster-whisper, and the Whisper models by OpenAI (MIT)
- OpenCV (Apache-2.0), NumPy (BSD-3-Clause), Pillow (MIT-CMU)
- YuNet face detection (MIT) and SFace face recognition (Apache-2.0) from the OpenCV Zoo, https://github.com/opencv/opencv_zoo

The idea of comparing a transcription with a script in a skill was inspired by
https://github.com/macrobert-com/faster-whisper-transcriber (MIT); no code was taken from it.
