# Test status

Last update: 2026-12-29, version 0.1.0.

| What | Windows 11 | Ubuntu | macOS |
|---|---|---|---|
| Installer: dry run, install, repeat, project level, conflict, update, git pull, tampered files, failure in the middle, rollback, link, uninstall, export, restore | passed | CI | CI |
| PowerShell / shell entry points | passed | CI | CI |
| Standard-library scripts (Android, ARB, HTML, secret scan, validator) | passed | CI | CI |
| Video scripts with generated material | passed | CI | CI |
| Transcription with a real model | passed, Turkish, `small` | not tested | not tested |
| Face comparison with real pictures (12 scenes, correct and wrong plan) | passed | not tested | not tested |

"CI" means: covered by the workflow in `.github/workflows/ci.yml`; its result is shown by the badge in the README and is not claimed here in advance.

**Claude Code 2.1.358 on Windows**: with all 53 skills installed in a project, a question about a Play Store release started `android-release-readiness` by itself. Two other questions were answered without loading a skill, and an unrelated one loaded none. This is a small sample, not a measurement.

APK/AAB inspection was also run on three real apps (one AAB, two APKs).

## Not tested
- Skills that contain only instructions: checked against the specification and read by a person; their effect in each agent has not been measured.
- Tools marked "not tested yet" in the README table.
- `deps --install` on Linux and macOS (passed on Windows).
