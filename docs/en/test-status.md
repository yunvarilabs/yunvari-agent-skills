# Test status

Last update: 2026-12-31, version 0.2.0.

| What | Windows 11 | Ubuntu | macOS |
|---|---|---|---|
| Installer: dry run, install, repeat, project level, conflict, update, git pull, tampered files, failure in the middle, rollback, link, uninstall, export, restore | passed | passed in CI | passed in CI |
| PowerShell / shell entry points | passed | passed in CI | passed in CI |
| Standard-library scripts (Android, ARB, HTML, secret scan, validator) | passed | passed in CI | passed in CI |
| Video scripts with generated material | passed | passed in CI | passed in CI |
| Transcription with a real model | passed, Turkish, `small` | not tested | not tested |
| Face comparison with real pictures (12 scenes, correct and wrong plan) | passed | not tested | not tested |

"passed in CI" means: run by the workflow in `.github/workflows/ci.yml` on GitHub (Ubuntu with Python 3.10 and 3.13, Windows and macOS with 3.13) on 2026-12-31. On each: 38 passed, 1 skipped (the face check needs a model file). The badge in the README shows the current result.

**Claude Code 2.1.358 on Windows**: with all 53 skills installed in a project, a question about a Play Store release started `android-release-readiness` by itself. Two other questions were answered without loading a skill, and an unrelated one loaded none. This is a small sample, not a measurement.

**Claude Code plugins on Windows**: all four packages were installed in a clean setup and every skill was recognised.

APK/AAB inspection was also run on three real apps (one AAB, two APKs).

## Not tested
- Skills that contain only instructions: checked against the specification and read by a person; their effect in each agent has not been measured.
- Tools marked "not tested yet" in the README table.
- `deps --install` on Linux and macOS (passed on Windows).
