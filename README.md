<p align="center"><img src="assets/logo.svg" alt="Yunvari Agent Skills" width="560"></p>

<h1 align="center">Agent Skills for Claude Code, Codex, Antigravity and other AI coding agents</h1>

<p align="center"><b>One skill library. Multiple AI agents.</b></p>

<p align="center">
  <a href="https://github.com/YunvariLabs/yunvari-agent-skills/actions/workflows/ci.yml"><img src="https://github.com/YunvariLabs/yunvari-agent-skills/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/YunvariLabs/yunvari-agent-skills/releases"><img src="https://img.shields.io/github/v/release/YunvariLabs/yunvari-agent-skills?include_prereleases" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/YunvariLabs/yunvari-agent-skills" alt="Licence"></a>
</p>

<p align="center">English · <a href="README.tr.md">Türkçe</a></p>

**53 free, ready-to-use skills** that teach your AI coding agent how to do real work: edit video with FFmpeg, build and release Flutter and Android apps, write Laravel, React and MySQL code, review pull requests, find bugs and fix security problems. Open source, no paid API, scripts tested on Windows, Linux and macOS.

[Install](#quick-start) · [All skills](#skills) · [Compatibility](#compatibility) · [Contribute](#contributing)

A *skill* is a folder with instructions (`SKILL.md`) and, where useful, scripts. Your agent loads it by itself when a task fits. All skills follow the open [Agent Skills specification](https://agentskills.io/specification).

## Quick start

### Claude Code: one command per package
Type the line of the package you want in Claude Code (2.1.275 or newer):
```
/plugin install yunvari-common --marketplace YunvariLabs/yunvari-agent-skills
/plugin install yunvari-video --marketplace YunvariLabs/yunvari-agent-skills
/plugin install yunvari-mobile --marketplace YunvariLabs/yunvari-agent-skills
/plugin install yunvari-web --marketplace YunvariLabs/yunvari-agent-skills
```
Use either this or the installer below for Claude Code, not both; otherwise every skill appears twice.

### Every agent: the installer
You need [Python](https://www.python.org/downloads/) 3.9 or newer and Git. Administrator rights are not needed.

```
git clone https://github.com/YunvariLabs/yunvari-agent-skills
cd yunvari-agent-skills
```

| | Windows (PowerShell) | Linux, macOS |
|---|---|---|
| Guided | `./install.ps1` | `./install.sh` |
| Preview only | `./install.ps1 --agent all --package all --dry-run` | `./install.sh --agent all --package all --dry-run` |

If Windows blocks the script, start it once with `powershell -ExecutionPolicy Bypass -File install.ps1`. This does not change your settings.

**One package, one agent**
```
./install.sh --agent claude-code --package web
```
**One skill, several agents**
```
./install.sh --agent claude-code,codex,antigravity --skill reviewing-code
```
**Only for one project**
```
./install.sh --agent codex --package mobile --project ../my-app
```
**Install only what you need**

| You make | Skills | What else they need |
|---|---|---|
| Videos | `--package video` | `./yas.sh deps --package video`: FFmpeg, Python packages, Node.js |
| Mobile apps | `--package mobile` | `./yas.sh deps --package mobile`: Python; your Flutter or Android tools stay as they are |
| Websites | `--package web` | `./yas.sh deps --package web`: Python, Git |
| Anything | `--package common` | `./yas.sh deps --package common`: Git, Python, Node.js |

Combine them (`--package mobile,web`) or take single skills (`--skill web-security`). Nothing outside your choice is installed; `deps` only reports what is missing.

Packages: `common`, `video`, `mobile`, `web`, `all`. `--agent all` means every agent found on this computer. Restart the agent afterwards.

The installer shows its plan, asks, makes a backup, verifies the copied files and can undo everything. It never replaces a skill that you made or changed, unless you add `--force`. Details: [installation guide](docs/en/installation.md).

### Then just ask
> "Review the changes on this branch." → `reviewing-code`
> "This query takes 8 seconds." → `mysql-database-design`
> "Split this 3x3 image grid into 16:9 scenes." → `image-grid-splitter`
> "Is this AAB ready for the Play Store?" → `android-release-readiness`

## Compatibility

**Official support**: the tool's own documentation describes skills. **Adapter**: the installer knows the documented folder. **Discovery** and **real use**: tried by us in the real tool. We do not claim more than we tested; last check 2026-12-29.

<!-- matrix:start -->
| Tool | Official support | Adapter | Discovery | Real use | Folder (user / project) |
|---|---|---|---|---|---|
| Claude Code | [documented](https://code.claude.com/docs/en/skills) | ready | tested on 2026-12-29 | tested on 2026-12-29 | `~/.claude/skills` / `.claude/skills` |
| OpenAI Codex | [documented](https://developers.openai.com/codex/skills) | ready | not tested yet | not tested yet | `~/.agents/skills` / `.agents/skills` |
| Google Antigravity | [documented](https://antigravity.google/docs/skills/) | ready | not tested yet | not tested yet | `~/.agents/skills` / `.agents/skills` |
| GitHub Copilot / VS Code | [documented](https://code.visualstudio.com/docs/copilot/customization/agent-skills) | ready | not tested yet | not tested yet | `~/.agents/skills` / `.agents/skills` |
| Gemini CLI | [documented](https://geminicli.com/docs/cli/skills) | ready | not tested yet | not tested yet | `~/.agents/skills` / `.agents/skills` |
| OpenCode | [documented](https://opencode.ai/docs/skills) | ready | not tested yet | not tested yet | `~/.agents/skills` / `.agents/skills` |
| Windsurf / Devin Desktop | [documented](https://docs.devin.ai/desktop/cascade/skills) | ready | not tested yet | not tested yet | `~/.agents/skills` / `.agents/skills` |
| Roo Code | [documented](https://roocodeinc.github.io/Roo-Code/features/skills) | ready | not tested yet | not tested yet | `~/.agents/skills` / `.agents/skills` |
| Cursor | [documented](https://cursor.com/docs/context/skills) | project only | not tested yet | not tested yet | - / `.cursor/skills` |
<!-- matrix:end -->

Operating systems, for the installer and the scripts: see [test status](docs/en/test-status.md).

## Skills

<!-- catalogue:start -->
### Common (12)

| Skill | What it does | Origin |
|---|---|---|
| [`debugging`](skills/common/debugging/SKILL.md) | Finds the root cause of a bug by reproducing it, narrowing it down and proving the cause before changing code | original |
| [`dependency-management`](skills/common/dependency-management/SKILL.md) | Chooses, updates, audits and removes third-party packages safely - need, maintenance, licence, size, lock files and known vulnerabilities | original |
| [`git-workflow`](skills/common/git-workflow/SKILL.md) | Keeps Git history readable and safe - branches, small commits, clear messages, conflicts, undoing mistakes, tags and releases | original |
| [`performance-profiling`](skills/common/performance-profiling/SKILL.md) | Makes slow code, pages, queries or builds faster by measuring first, fixing the largest cost and proving the gain | original |
| [`playwright-cli`](skills/common/playwright-cli/SKILL.md) | Automate browser interactions, test web pages and work with Playwright tests | Microsoft, Apache-2.0 |
| [`ponytail`](skills/common/ponytail/SKILL.md) | Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read | DietrichGebert, MIT |
| [`reviewing-code`](skills/common/reviewing-code/SKILL.md) | Reviews a change for real defects and for clean, simple code, and reports findings by severity with a concrete failure for each | original |
| [`security-hardening`](skills/common/security-hardening/SKILL.md) | Finds and fixes security problems in an application you are allowed to test - secrets in files and Git history, injection, access control, unsafe defaults and dependencies | original |
| [`skill-authoring`](skills/common/skill-authoring/SKILL.md) | Creates, improves and validates Agent Skills (SKILL.md) that work across Claude Code, Codex, Antigravity and other agents | original |
| [`software-architecture`](skills/common/software-architecture/SKILL.md) | Designs or simplifies the structure of a system - boundaries, dependencies, data ownership, trade-offs and decision records | original |
| [`technical-documentation`](skills/common/technical-documentation/SKILL.md) | Writes and repairs README files, guides, API docs, changelogs and decision records that match the real behaviour | original |
| [`testing-strategy`](skills/common/testing-strategy/SKILL.md) | Decides what to test, at which level, and writes tests that catch real regressions without being brittle | original |

### Video Production (18)

| Skill | What it does | Origin |
|---|---|---|
| [`character-animation-2d`](skills/video-production/animation/character-animation-2d/SKILL.md) | Animates layered 2D cartoon characters made of transparent PNG parts - joints, lip sync from audio, blinking, breathing and gestures - and checks the rig for errors | original |
| [`audio-mixing`](skills/video-production/core/audio-mixing/SKILL.md) | Mixes speech, music and effects so that speech stays clear, with automatic ducking, loudness normalisation and a true-peak limit, and measures existing audio | original |
| [`ffmpeg-skill`](skills/video-production/core/ffmpeg-skill/SKILL.md) | Edits video and sound with one command that checks its own result - cut, join, crossfade, resize, vertical 9:16 that follows a face, captions and subtitle files (from a file or from the speech), … | kajisho5, MIT |
| [`shorts-optimization`](skills/video-production/core/shorts-optimization/SKILL.md) | Improves and checks vertical short videos for YouTube Shorts, Reels and TikTok - first two seconds, cutting pace, loop, safe area and text | original |
| [`speech-transcription`](skills/video-production/core/speech-transcription/SKILL.md) | Transcribes speech locally with word timestamps and compares a voice-over with its script to find missing, extra or misread words | original |
| [`subtitle-sync`](skills/video-production/core/subtitle-sync/SKILL.md) | Creates SRT and ASS subtitles from the measured length of voice-over files and checks subtitles for overflow, reading speed, overlap and drift, in horizontal and vertical layouts | original |
| [`turkish-storytelling`](skills/video-production/core/turkish-storytelling/SKILL.md) | Writes and repairs natural Turkish scripts, dialogue and voice-over text for comedy, nostalgia, suspense and science fiction | original |
| [`video-localization`](skills/video-production/core/video-localization/SKILL.md) | Prepares a video for other languages - adapted translation, dubbed voice that fits the original timing, subtitles, titles and on-screen text | original |
| [`video-production-workflow`](skills/video-production/core/video-production-workflow/SKILL.md) | Plans and runs a video production from idea to checked file, choosing the right path for photoreal image-based video or 2D cartoon animation | original |
| [`video-quality-control`](skills/video-production/core/video-quality-control/SKILL.md) | Checks a rendered video for technical defects - resolution, frame rate, length, codec, black or frozen frames, black bars, loudness, clipping, silence, missing scenes and subtitle errors | original |
| [`youtube-packaging`](skills/video-production/core/youtube-packaging/SKILL.md) | Writes titles, thumbnail concepts, descriptions, chapters and tags for YouTube videos as one honest package | original |
| [`ai-character-sheet-generator`](skills/video-production/photoreal/ai-character-sheet-generator/SKILL.md) | This skill should be used when the user asks to "create a character sheet", "build a character reference", "design a consistent character", "generate character angles", "lock character appearance", … | Aditya Raj, MIT |
| [`ai-cinematic-video-director`](skills/video-production/photoreal/ai-cinematic-video-director/SKILL.md) | This skill should be used when the user asks to "generate an AI video prompt", "create a cinematic video prompt", "plan AI video scenes", "build a character sheet for video", "break down a … | Aditya Raj, MIT |
| [`ai-storyboard-to-video`](skills/video-production/photoreal/ai-storyboard-to-video/SKILL.md) | This skill should be used when the user asks to "convert a storyboard to video prompts", "turn a script into AI video", "plan a video sequence", "create a shot list", "build an AI film timeline", … | Aditya Raj, MIT |
| [`character-consistency`](skills/video-production/photoreal/character-consistency/SKILL.md) | Compares generated photoreal scene images with character reference images and lists the ones where a face or clothing colour differs | original |
| [`cinematic-camera-motion`](skills/video-production/photoreal/cinematic-camera-motion/SKILL.md) | Turns a still image into a video shot with smooth camera movement - zoom, pan, tilt, Ken Burns, handheld or layered parallax - without jitter or black edges | original |
| [`image-edit`](skills/video-production/photoreal/image-edit/SKILL.md) | Edit images with precision — crop, resize, mirror, rotate, trim, and reframe | Peter Krueck, MIT |
| [`image-grid-splitter`](skills/video-production/photoreal/image-grid-splitter/SKILL.md) | Cuts image grids (2x2, 3x3, 4x4) from image generators into single scene images by finding the real cell borders pixel by pixel, and warns about blurry, duplicate or empty cells | original |

### Mobile Development (11)

| Skill | What it does | Origin |
|---|---|---|
| [`admob-integration`](skills/mobile-development/admob-integration/SKILL.md) | Adds AdMob ads to a mobile app without policy violations or a bad experience - test ids, consent, banner, interstitial, native, rewarded and app-open ads, frequency limits and app-ads.txt | original |
| [`android-native-kotlin`](skills/mobile-development/android-native-kotlin/SKILL.md) | Writes and reviews native Android code in Kotlin - lifecycle, coroutines, Compose, permissions, background work, widgets and platform channels - and fixes Gradle problems | original |
| [`android-release-readiness`](skills/mobile-development/android-release-readiness/SKILL.md) | Verifies an Android release before Google Play upload - inspects the APK or AAB for debug flag, signature, versions, permissions, 64-bit and 16 KB support, test ad ids and size, and works through the … | original |
| [`app-size-performance`](skills/mobile-development/app-size-performance/SKILL.md) | Reduces app size, start time, jank, memory and battery use of Flutter and Android apps with measurements | original |
| [`firebase-integration`](skills/mobile-development/firebase-integration/SKILL.md) | Integrates Firebase into mobile apps safely - setup per build type, Analytics and Crashlytics with consent, Remote Config, Messaging, Auth, Firestore security rules and cost control | original |
| [`flutter-development`](skills/mobile-development/flutter-development/SKILL.md) | Builds and restructures Flutter apps in Dart - project structure, state management, navigation, async code, theming and widget performance | original |
| [`flutter-testing`](skills/mobile-development/flutter-testing/SKILL.md) | Writes reliable unit, widget, golden and integration tests for Flutter apps and fixes flaky ones | original |
| [`mobile-localization`](skills/mobile-development/mobile-localization/SKILL.md) | Localizes mobile apps - text extraction, plurals, dates, numbers, right-to-left layouts, store texts - and checks Flutter ARB files for missing keys and wrong placeholders | original |
| [`mobile-privacy-data-safety`](skills/mobile-development/mobile-privacy-data-safety/SKILL.md) | Checks what data an app really collects and keeps code, permissions, privacy policy, consent and store data-safety forms consistent | original |
| [`mobile-ui-ux`](skills/mobile-development/mobile-ui-ux/SKILL.md) | Designs and reviews mobile screens for clarity, reach, all states, accessibility and different screen sizes | original |
| [`offline-first-data`](skills/mobile-development/offline-first-data/SKILL.md) | Designs local databases and offline-first behaviour for mobile apps - schema, migrations, transactions, backup and restore, and optional synchronisation | original |

### Web Development (12)

| Skill | What it does | Origin |
|---|---|---|
| [`frontend-design`](skills/web-development/frontend-design/SKILL.md) | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one | Anthropic, Apache-2.0 |
| [`frontend-engineering`](skills/web-development/frontend-engineering/SKILL.md) | Builds semantic, responsive and maintainable web interfaces with HTML, CSS, JavaScript and TypeScript | original |
| [`laravel-development`](skills/web-development/laravel-development/SKILL.md) | Builds and reviews PHP and Laravel applications - routes, validation, Eloquent, authorization, queues, migrations, configuration and tests | original |
| [`mysql-database-design`](skills/web-development/mysql-database-design/SKILL.md) | Designs MySQL schemas, writes and optimises SQL, chooses indexes and plans migrations without downtime or data loss | original |
| [`react-development`](skills/web-development/react-development/SKILL.md) | Builds and reviews React applications - component boundaries, state, effects, data fetching, forms, performance and tests | original |
| [`rest-api-design`](skills/web-development/rest-api-design/SKILL.md) | Designs, documents and reviews REST APIs - resources, status codes, errors, pagination, versioning, idempotency and webhooks | original |
| [`technical-seo`](skills/web-development/technical-seo/SKILL.md) | Checks and improves how search engines read a website - titles, descriptions, canonical, indexing, sitemaps, structured data, redirects and multi-language pages - with an HTML audit script | original |
| [`web-accessibility`](skills/web-development/web-accessibility/SKILL.md) | Makes websites usable with keyboard, screen reader, zoom and reduced vision according to WCAG 2.2 AA, and reviews existing pages | original |
| [`web-authentication`](skills/web-development/web-authentication/SKILL.md) | Implements and reviews login, sessions, tokens, password reset, OAuth/OIDC, passkeys, two-factor login and roles for web applications | original |
| [`web-ci-cd`](skills/web-development/web-ci-cd/SKILL.md) | Sets up and repairs CI/CD pipelines, mainly GitHub Actions - checks, caching, secrets, preview, deployment and rollback | original |
| [`web-performance`](skills/web-development/web-performance/SKILL.md) | Improves loading speed and responsiveness of websites - Core Web Vitals (LCP, INP, CLS), images, fonts, JavaScript, caching and server time | original |
| [`web-security`](skills/web-development/web-security/SKILL.md) | Protects web applications against common attacks - XSS, CSRF, injection, SSRF, unsafe uploads, headers and CORS mistakes - with concrete fixes and tests | original |
<!-- catalogue:end -->

## Everyday commands

| Task | Windows | Linux, macOS |
|---|---|---|
| What is installed? | `./yas.ps1 status` | `./yas.sh status` |
| Update | `./update.ps1 --pull` | `./update.sh --pull` |
| Undo the last change | `./yas.ps1 rollback` | `./yas.sh rollback` |
| Check tools such as FFmpeg | `./yas.ps1 deps` | `./yas.sh deps` |
| Remove one / all | `./uninstall.ps1 --skill NAME` / `--all` | `./uninstall.sh --skill NAME` / `--all` |
| Save my setup | `./yas.ps1 export --out setup.json` | `./yas.sh export --out setup.json` |
| New or formatted computer | `./restore.ps1 --profile setup.json` | `./restore.sh --profile setup.json` |

Step by step after formatting: [restore guide](docs/en/restore.md).

## Questions

**Do the skills cost anything or call paid services?** No. The library is free, and no skill needs a paid API. Your AI agent has its own price.

**Do all skills use tokens all the time?** Agents first see only name and description, and read the rest when needed. Still, install only the packages you use.

**Why is there one folder for many agents?** Codex, Antigravity, Copilot, OpenCode and others read the shared `~/.agents/skills`. One copy there serves all of them. Claude Code documents only its own folder.

**A skill appears twice.** OpenCode and some Copilot modes read Claude's folder as well. Install for only one of them.

**What does it send to the internet?** The installer: nothing, except `git pull` and `pip` when you ask for them. Scripts that download models say so and verify checksums.

**Can I edit a skill?** Yes. An update keeps your version and reports the conflict.

## Security

Read [SECURITY.md](SECURITY.md). Every release is checked for secrets, including its Git history, and each skill's files are compared with checksums in `skills-lock.json` before installation. Skills are instructions that an agent follows: review those from any source, including this one, before you use them.

## Licence and credits

Original skills and tools: [MIT](LICENSE). Skills by other authors keep their own licence and are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

**Developer and maintainer:** Nuri Aykut, [@nuriaykut-commits](https://github.com/nuriaykut-commits)
**Brand:** Yunvari Labs, [@YunvariLabs](https://github.com/YunvariLabs)

## Contributing

Every kind of help counts, also without code:

- **Try it in your agent.** Codex, Antigravity, Gemini CLI, Copilot, OpenCode or Cursor: tell us what worked in an [issue](https://github.com/YunvariLabs/yunvari-agent-skills/issues).
- **Pick a small task** marked [good first issue](https://github.com/YunvariLabs/yunvari-agent-skills/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
- **Suggest or write a skill**: [CONTRIBUTING.md](CONTRIBUTING.md).
- **Ask or share** in [Discussions](https://github.com/YunvariLabs/yunvari-agent-skills/discussions).

If a skill saved you time, a ⭐ helps other people find the library.

## Roadmap

- Discovery and real-use tests in Codex, Antigravity and the other listed tools
- User-level support for Cursor as soon as its documentation confirms a folder
- Example projects for the video package
- 1.0.0 when the three main tools and three operating systems are verified
