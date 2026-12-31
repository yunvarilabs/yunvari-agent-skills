<p align="center"><img src="assets/logo.svg" alt="Yunvari Agent Skills" width="560"></p>

<h1 align="center">Claude Code, Codex, Antigravity ve diğer yapay zekâ araçları için Agent Skills</h1>

<p align="center"><b>One skill library. Multiple AI agents.</b><br>Tek beceri kütüphanesi, birçok yapay zekâ aracı.</p>

<p align="center"><a href="README.md">English</a> · Türkçe</p>

Yapay zekâ aracına gerçek iş yapmayı öğreten **ücretsiz, hazır skill'ler**: FFmpeg ile video düzenleme, Flutter ve Android uygulaması geliştirip yayımlama, Laravel, React ve MySQL, kod inceleme, hata bulma ve güvenlik. Açık kaynak, ücretli API istemez; Windows, Linux ve macOS'ta test edilmiş betikler.

[Kur](#hızlı-kurulum) · [Bütün skill'ler](#skill-listesi) · [Katkı ver](#katkı)

*Skill*, içinde talimat (`SKILL.md`) ve gerekiyorsa betik bulunan bir klasördür. Yapay zekâ aracı, iş uygun olduğunda onu kendisi açar. Bütün skill'ler açık [Agent Skills standardına](https://agentskills.io/specification) uyar. Talimatlar İngilizcedir; araçla Türkçe konuşabilirsin.

## Hızlı kurulum

### Claude Code: paket başına tek komut
İstediğin paketin satırını Claude Code'a (2.1.275 veya yenisi) yaz:
```
/plugin install yunvari-common --marketplace YunvariLabs/yunvari-agent-skills
/plugin install yunvari-video --marketplace YunvariLabs/yunvari-agent-skills
/plugin install yunvari-mobile --marketplace YunvariLabs/yunvari-agent-skills
/plugin install yunvari-web --marketplace YunvariLabs/yunvari-agent-skills
```
Claude Code için ya bunu ya da aşağıdaki kurulum aracını kullan; ikisi birden kurulursa skill'ler çift görünür.

### Bütün araçlar: kurulum aracı
[Python](https://www.python.org/downloads/) 3.9 veya üstü ve Git gerekir. Yönetici yetkisi gerekmez.

```
git clone https://github.com/YunvariLabs/yunvari-agent-skills
cd yunvari-agent-skills
```

| | Windows (PowerShell) | Linux, macOS |
|---|---|---|
| Sorarak kurulum | `./install.ps1` | `./install.sh` |
| Yalnız önizleme | `./install.ps1 --agent all --package all --dry-run` | `./install.sh --agent all --package all --dry-run` |

Windows betiği engellerse bir kez şöyle başlat: `powershell -ExecutionPolicy Bypass -File install.ps1`. Bu, ayarlarını değiştirmez.

**Tek paket, tek araç**
```
./install.ps1 --agent claude-code --package web
```
**Tek skill, birkaç araç**
```
./install.ps1 --agent claude-code,codex,antigravity --skill reviewing-code
```
**Yalnız bir projeye**
```
./install.ps1 --agent codex --package mobile --project ../uygulamam
```
**Yalnız gerekeni kur**

| Ne yapıyorsun? | Skill'ler | Ek gereksinimi gör |
|---|---|---|
| Video | `--package video` | `./yas.ps1 deps --package video`: FFmpeg, Python paketleri, Node.js |
| Mobil uygulama | `--package mobile` | `./yas.ps1 deps --package mobile`: Python; Flutter ve Android araçlarına dokunulmaz |
| Web | `--package web` | `./yas.ps1 deps --package web`: Python, Git |
| Hepsi için genel | `--package common` | `./yas.ps1 deps --package common`: Git, Python, Node.js |

Birleştirebilir (`--package mobile,web`) veya tek skill seçebilirsin (`--skill web-security`). Seçmediğin hiçbir şey kurulmaz; `deps` yalnız eksikleri gösterir.

Paketler: `common`, `video`, `mobile`, `web`, `all`. `--agent all`, bilgisayarda bulunan bütün araçlar demektir. Kurulumdan sonra aracı yeniden başlat.

Kurulum aracı önce ne yapacağını gösterir, sorar, yedek alır, kopyayı doğrular ve geri alabilir. Senin yazdığın veya değiştirdiğin bir skill'i `--force` demedikçe ezmez. Ayrıntı: [kurulum rehberi](docs/tr/kurulum.md).

### Sonra yalnızca iste
> "Bu daldaki değişiklikleri incele." → `reviewing-code`
> "Bu sorgu 8 saniye sürüyor." → `mysql-database-design`
> "Bu 3x3 görseli 16:9 sahnelere böl." → `image-grid-splitter`
> "Bu AAB Play Store'a hazır mı?" → `android-release-readiness`

## Uyumluluk

**Resmî destek**: aracın kendi belgesi skill'leri anlatıyor. **Bağdaştırıcı**: kurulum aracı belgedeki klasörü biliyor. **Keşif** ve **gerçek kullanım**: gerçek araçta bizim denediğimiz. Denenmeyen şeye "uyumlu" denmez; son kontrol 29.12.2026.

<!-- matrix:start -->
| Araç | Resmî destek | Bağdaştırıcı | Keşif | Gerçek kullanım | Klasör (kullanıcı / proje) |
|---|---|---|---|---|---|
| Claude Code | [belgeli](https://code.claude.com/docs/en/skills) | hazır | denendi: 2026-12-29 | denendi: 2026-12-29 | `~/.claude/skills` / `.claude/skills` |
| OpenAI Codex | [belgeli](https://developers.openai.com/codex/skills) | hazır | henüz denenmedi | henüz denenmedi | `~/.agents/skills` / `.agents/skills` |
| Google Antigravity | [belgeli](https://antigravity.google/docs/skills/) | hazır | henüz denenmedi | henüz denenmedi | `~/.agents/skills` / `.agents/skills` |
| GitHub Copilot / VS Code | [belgeli](https://code.visualstudio.com/docs/copilot/customization/agent-skills) | hazır | henüz denenmedi | henüz denenmedi | `~/.agents/skills` / `.agents/skills` |
| Gemini CLI | [belgeli](https://geminicli.com/docs/cli/skills) | hazır | henüz denenmedi | henüz denenmedi | `~/.agents/skills` / `.agents/skills` |
| OpenCode | [belgeli](https://opencode.ai/docs/skills) | hazır | henüz denenmedi | henüz denenmedi | `~/.agents/skills` / `.agents/skills` |
| Windsurf / Devin Desktop | [belgeli](https://docs.devin.ai/desktop/cascade/skills) | hazır | henüz denenmedi | henüz denenmedi | `~/.agents/skills` / `.agents/skills` |
| Roo Code | [belgeli](https://roocodeinc.github.io/Roo-Code/features/skills) | hazır | henüz denenmedi | henüz denenmedi | `~/.agents/skills` / `.agents/skills` |
| Cursor | [belgeli](https://cursor.com/docs/context/skills) | yalnız proje | henüz denenmedi | henüz denenmedi | - / `.cursor/skills` |
<!-- matrix:end -->

İşletim sistemi ayrıntısı: [test durumu](docs/en/test-status.md).

## Skill listesi

<!-- catalogue:start -->
### Common (12)

| Skill | Ne yapar (İngilizce özgün açıklama) | Kaynak |
|---|---|---|
| [`debugging`](skills/common/debugging/SKILL.md) | Finds the root cause of a bug by reproducing it, narrowing it down and proving the cause before changing code | özgün |
| [`dependency-management`](skills/common/dependency-management/SKILL.md) | Chooses, updates, audits and removes third-party packages safely - need, maintenance, licence, size, lock files and known vulnerabilities | özgün |
| [`git-workflow`](skills/common/git-workflow/SKILL.md) | Keeps Git history readable and safe - branches, small commits, clear messages, conflicts, undoing mistakes, tags and releases | özgün |
| [`performance-profiling`](skills/common/performance-profiling/SKILL.md) | Makes slow code, pages, queries or builds faster by measuring first, fixing the largest cost and proving the gain | özgün |
| [`playwright-cli`](skills/common/playwright-cli/SKILL.md) | Automate browser interactions, test web pages and work with Playwright tests | Microsoft, Apache-2.0 |
| [`ponytail`](skills/common/ponytail/SKILL.md) | Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read | DietrichGebert, MIT |
| [`reviewing-code`](skills/common/reviewing-code/SKILL.md) | Reviews a change for real defects and for clean, simple code, and reports findings by severity with a concrete failure for each | özgün |
| [`security-hardening`](skills/common/security-hardening/SKILL.md) | Finds and fixes security problems in an application you are allowed to test - secrets in files and Git history, injection, access control, unsafe defaults and dependencies | özgün |
| [`skill-authoring`](skills/common/skill-authoring/SKILL.md) | Creates, improves and validates Agent Skills (SKILL.md) that work across Claude Code, Codex, Antigravity and other agents | özgün |
| [`software-architecture`](skills/common/software-architecture/SKILL.md) | Designs or simplifies the structure of a system - boundaries, dependencies, data ownership, trade-offs and decision records | özgün |
| [`technical-documentation`](skills/common/technical-documentation/SKILL.md) | Writes and repairs README files, guides, API docs, changelogs and decision records that match the real behaviour | özgün |
| [`testing-strategy`](skills/common/testing-strategy/SKILL.md) | Decides what to test, at which level, and writes tests that catch real regressions without being brittle | özgün |

### Video Production (18)

| Skill | Ne yapar (İngilizce özgün açıklama) | Kaynak |
|---|---|---|
| [`character-animation-2d`](skills/video-production/animation/character-animation-2d/SKILL.md) | Animates layered 2D cartoon characters made of transparent PNG parts - joints, lip sync from audio, blinking, breathing and gestures - and checks the rig for errors | özgün |
| [`audio-mixing`](skills/video-production/core/audio-mixing/SKILL.md) | Mixes speech, music and effects so that speech stays clear, with automatic ducking, loudness normalisation and a true-peak limit, and measures existing audio | özgün |
| [`ffmpeg-skill`](skills/video-production/core/ffmpeg-skill/SKILL.md) | Edits video and sound with one command that checks its own result - cut, join, crossfade, resize, vertical 9:16 that follows a face, captions and subtitle files (from a file or from the speech), … | kajisho5, MIT |
| [`shorts-optimization`](skills/video-production/core/shorts-optimization/SKILL.md) | Improves and checks vertical short videos for YouTube Shorts, Reels and TikTok - first two seconds, cutting pace, loop, safe area and text | özgün |
| [`speech-transcription`](skills/video-production/core/speech-transcription/SKILL.md) | Transcribes speech locally with word timestamps and compares a voice-over with its script to find missing, extra or misread words | özgün |
| [`subtitle-sync`](skills/video-production/core/subtitle-sync/SKILL.md) | Creates SRT and ASS subtitles from the measured length of voice-over files and checks subtitles for overflow, reading speed, overlap and drift, in horizontal and vertical layouts | özgün |
| [`turkish-storytelling`](skills/video-production/core/turkish-storytelling/SKILL.md) | Writes and repairs natural Turkish scripts, dialogue and voice-over text for comedy, nostalgia, suspense and science fiction | özgün |
| [`video-localization`](skills/video-production/core/video-localization/SKILL.md) | Prepares a video for other languages - adapted translation, dubbed voice that fits the original timing, subtitles, titles and on-screen text | özgün |
| [`video-production-workflow`](skills/video-production/core/video-production-workflow/SKILL.md) | Plans and runs a video production from idea to checked file, choosing the right path for photoreal image-based video or 2D cartoon animation | özgün |
| [`video-quality-control`](skills/video-production/core/video-quality-control/SKILL.md) | Checks a rendered video for technical defects - resolution, frame rate, length, codec, black or frozen frames, black bars, loudness, clipping, silence, missing scenes and subtitle errors | özgün |
| [`youtube-packaging`](skills/video-production/core/youtube-packaging/SKILL.md) | Writes titles, thumbnail concepts, descriptions, chapters and tags for YouTube videos as one honest package | özgün |
| [`ai-character-sheet-generator`](skills/video-production/photoreal/ai-character-sheet-generator/SKILL.md) | This skill should be used when the user asks to "create a character sheet", "build a character reference", "design a consistent character", "generate character angles", "lock character appearance", … | Aditya Raj, MIT |
| [`ai-cinematic-video-director`](skills/video-production/photoreal/ai-cinematic-video-director/SKILL.md) | This skill should be used when the user asks to "generate an AI video prompt", "create a cinematic video prompt", "plan AI video scenes", "build a character sheet for video", "break down a … | Aditya Raj, MIT |
| [`ai-storyboard-to-video`](skills/video-production/photoreal/ai-storyboard-to-video/SKILL.md) | This skill should be used when the user asks to "convert a storyboard to video prompts", "turn a script into AI video", "plan a video sequence", "create a shot list", "build an AI film timeline", … | Aditya Raj, MIT |
| [`character-consistency`](skills/video-production/photoreal/character-consistency/SKILL.md) | Compares generated photoreal scene images with character reference images and lists the ones where a face or clothing colour differs | özgün |
| [`cinematic-camera-motion`](skills/video-production/photoreal/cinematic-camera-motion/SKILL.md) | Turns a still image into a video shot with smooth camera movement - zoom, pan, tilt, Ken Burns, handheld or layered parallax - without jitter or black edges | özgün |
| [`image-edit`](skills/video-production/photoreal/image-edit/SKILL.md) | Edit images with precision — crop, resize, mirror, rotate, trim, and reframe | Peter Krueck, MIT |
| [`image-grid-splitter`](skills/video-production/photoreal/image-grid-splitter/SKILL.md) | Cuts image grids (2x2, 3x3, 4x4) from image generators into single scene images by finding the real cell borders pixel by pixel, and warns about blurry, duplicate or empty cells | özgün |

### Mobile Development (11)

| Skill | Ne yapar (İngilizce özgün açıklama) | Kaynak |
|---|---|---|
| [`admob-integration`](skills/mobile-development/admob-integration/SKILL.md) | Adds AdMob ads to a mobile app without policy violations or a bad experience - test ids, consent, banner, interstitial, native, rewarded and app-open ads, frequency limits and app-ads.txt | özgün |
| [`android-native-kotlin`](skills/mobile-development/android-native-kotlin/SKILL.md) | Writes and reviews native Android code in Kotlin - lifecycle, coroutines, Compose, permissions, background work, widgets and platform channels - and fixes Gradle problems | özgün |
| [`android-release-readiness`](skills/mobile-development/android-release-readiness/SKILL.md) | Verifies an Android release before Google Play upload - inspects the APK or AAB for debug flag, signature, versions, permissions, 64-bit and 16 KB support, test ad ids and size, and works through the … | özgün |
| [`app-size-performance`](skills/mobile-development/app-size-performance/SKILL.md) | Reduces app size, start time, jank, memory and battery use of Flutter and Android apps with measurements | özgün |
| [`firebase-integration`](skills/mobile-development/firebase-integration/SKILL.md) | Integrates Firebase into mobile apps safely - setup per build type, Analytics and Crashlytics with consent, Remote Config, Messaging, Auth, Firestore security rules and cost control | özgün |
| [`flutter-development`](skills/mobile-development/flutter-development/SKILL.md) | Builds and restructures Flutter apps in Dart - project structure, state management, navigation, async code, theming and widget performance | özgün |
| [`flutter-testing`](skills/mobile-development/flutter-testing/SKILL.md) | Writes reliable unit, widget, golden and integration tests for Flutter apps and fixes flaky ones | özgün |
| [`mobile-localization`](skills/mobile-development/mobile-localization/SKILL.md) | Localizes mobile apps - text extraction, plurals, dates, numbers, right-to-left layouts, store texts - and checks Flutter ARB files for missing keys and wrong placeholders | özgün |
| [`mobile-privacy-data-safety`](skills/mobile-development/mobile-privacy-data-safety/SKILL.md) | Checks what data an app really collects and keeps code, permissions, privacy policy, consent and store data-safety forms consistent | özgün |
| [`mobile-ui-ux`](skills/mobile-development/mobile-ui-ux/SKILL.md) | Designs and reviews mobile screens for clarity, reach, all states, accessibility and different screen sizes | özgün |
| [`offline-first-data`](skills/mobile-development/offline-first-data/SKILL.md) | Designs local databases and offline-first behaviour for mobile apps - schema, migrations, transactions, backup and restore, and optional synchronisation | özgün |

### Web Development (12)

| Skill | Ne yapar (İngilizce özgün açıklama) | Kaynak |
|---|---|---|
| [`frontend-design`](skills/web-development/frontend-design/SKILL.md) | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one | Anthropic, Apache-2.0 |
| [`frontend-engineering`](skills/web-development/frontend-engineering/SKILL.md) | Builds semantic, responsive and maintainable web interfaces with HTML, CSS, JavaScript and TypeScript | özgün |
| [`laravel-development`](skills/web-development/laravel-development/SKILL.md) | Builds and reviews PHP and Laravel applications - routes, validation, Eloquent, authorization, queues, migrations, configuration and tests | özgün |
| [`mysql-database-design`](skills/web-development/mysql-database-design/SKILL.md) | Designs MySQL schemas, writes and optimises SQL, chooses indexes and plans migrations without downtime or data loss | özgün |
| [`react-development`](skills/web-development/react-development/SKILL.md) | Builds and reviews React applications - component boundaries, state, effects, data fetching, forms, performance and tests | özgün |
| [`rest-api-design`](skills/web-development/rest-api-design/SKILL.md) | Designs, documents and reviews REST APIs - resources, status codes, errors, pagination, versioning, idempotency and webhooks | özgün |
| [`technical-seo`](skills/web-development/technical-seo/SKILL.md) | Checks and improves how search engines read a website - titles, descriptions, canonical, indexing, sitemaps, structured data, redirects and multi-language pages - with an HTML audit script | özgün |
| [`web-accessibility`](skills/web-development/web-accessibility/SKILL.md) | Makes websites usable with keyboard, screen reader, zoom and reduced vision according to WCAG 2.2 AA, and reviews existing pages | özgün |
| [`web-authentication`](skills/web-development/web-authentication/SKILL.md) | Implements and reviews login, sessions, tokens, password reset, OAuth/OIDC, passkeys, two-factor login and roles for web applications | özgün |
| [`web-ci-cd`](skills/web-development/web-ci-cd/SKILL.md) | Sets up and repairs CI/CD pipelines, mainly GitHub Actions - checks, caching, secrets, preview, deployment and rollback | özgün |
| [`web-performance`](skills/web-development/web-performance/SKILL.md) | Improves loading speed and responsiveness of websites - Core Web Vitals (LCP, INP, CLS), images, fonts, JavaScript, caching and server time | özgün |
| [`web-security`](skills/web-development/web-security/SKILL.md) | Protects web applications against common attacks - XSS, CSRF, injection, SSRF, unsafe uploads, headers and CORS mistakes - with concrete fixes and tests | özgün |
<!-- catalogue:end -->

## Günlük komutlar

| İş | Windows | Linux, macOS |
|---|---|---|
| Ne kurulu? | `./yas.ps1 status` | `./yas.sh status` |
| Güncelle | `./update.ps1 --pull` | `./update.sh --pull` |
| Son değişikliği geri al | `./yas.ps1 rollback` | `./yas.sh rollback` |
| FFmpeg gibi araçları denetle | `./yas.ps1 deps` | `./yas.sh deps` |
| Birini / hepsini kaldır | `./uninstall.ps1 --skill AD` / `--all` | `./uninstall.sh --skill AD` / `--all` |
| Kurulumumu kaydet | `./yas.ps1 export --out kurulum.json` | `./yas.sh export --out kurulum.json` |
| Format sonrası | `./restore.ps1 --profile kurulum.json` | `./restore.sh --profile kurulum.json` |

Format sonrası adım adım: [geri yükleme rehberi](docs/tr/geri-yukleme.md).

## Sık sorulanlar

**Ücretli mi, ücretli servis kullanıyor mu?** Hayır. Hiçbir skill ücretli API istemez. Kullandığın yapay zekâ aracının kendi ücreti ayrıdır.

**Hepsi sürekli token harcar mı?** Araç önce yalnız adı ve açıklamayı görür, gerisini gerekince okur. Yine de yalnız kullandığın paketi kur.

**Neden birçok araç için tek klasör?** Codex, Antigravity, Copilot, OpenCode ve diğerleri ortak `~/.agents/skills` klasörünü okur; tek kopya yeter. Claude Code yalnız kendi klasörünü belgeler.

**Bir skill iki kez görünüyor.** OpenCode ve Copilot'un bazı kipleri Claude klasörünü de okur. İkisinden yalnız birine kur.

**İnternete ne gönderir?** Kurulum aracı, sen `git pull` veya `pip` istemedikçe hiçbir şey. Model indiren betikler bunu söyler ve dosyayı doğrular.

**Skill'i değiştirebilir miyim?** Evet. Güncelleme senin sürümünü korur ve çakışmayı bildirir.

## Güvenlik, lisans, geliştirici

Güvenlik: [SECURITY.md](SECURITY.md). Özgün skill'ler ve araçlar [MIT](LICENSE) lisanslıdır. Başkalarının yazdıkları kendi lisansını korur: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

**Geliştirici ve bakımcı:** Nuri Aykut, [@nuriaykut-commits](https://github.com/nuriaykut-commits)
**Marka:** Yunvari Labs, [@YunvariLabs](https://github.com/YunvariLabs)

## Katkı

Kod yazmadan da katkı verebilirsin; Türkçe yazman yeterli.

- **Kendi aracında dene** (Codex, Antigravity, Gemini CLI, Copilot, Cursor) ve sonucu [bildir](https://github.com/YunvariLabs/yunvari-agent-skills/issues).
- **Kolay bir iş seç**: [good first issue](https://github.com/YunvariLabs/yunvari-agent-skills/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
- **Skill öner veya yaz**: [CONTRIBUTING.md](CONTRIBUTING.md).
- **Soru sor**: [Discussions](https://github.com/YunvariLabs/yunvari-agent-skills/discussions).

Bir skill işine yaradıysa ⭐ vermen başkalarının kütüphaneyi bulmasını sağlar.

Yol haritası: Codex ve Antigravity'de gerçek denemeler, Cursor için kullanıcı düzeyi, video paketi örnekleri; üç ana araç ve üç işletim sistemi doğrulanınca 1.0.0.
