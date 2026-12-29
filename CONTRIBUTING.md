# Contributing

Thank you for helping. Türkçe konu ve öneri de açabilirsin.

## What we accept
A skill must be useful in real work, explainable in one sentence, testable, and not already covered. Improving an existing skill is better than adding a similar one. Reports from tools and systems we could not test are very welcome.

## Add or change a skill
1. Open a *New skill* issue first, so nobody works for nothing.
2. Create `skills/PACKAGE/skill-name/SKILL.md` following [skill-authoring](skills/common/skill-authoring/SKILL.md). Add `metadata` with `author`, `version` and, if needed, `requires`.
3. No tool names of a single agent, personal paths, secrets, paid services or hidden network access. Scripts: Python 3.9+, `--help`, clear errors, never overwrite input.
4. Add a test for every script in `tests/`.
5. Run:
```
python tools/build_manifest.py
python tests/run.py
python skills/common/security-hardening/scripts/secret_scan.py .
```
6. Raise the skill's version (Semantic Versioning) and add a line to `CHANGELOG.md`.

## Work of others
Only with a licence that allows redistribution, unchanged licence text, and an entry in `manifests/third-party.json` with source and full commit. Describe your changes there. Without a clear licence we link to it instead of copying it.

## Review
A maintainer checks licence, security, specification, overlap, tests and the behaviour in at least one real agent. Scripts are read line by line. By contributing you agree that your work is published under the MIT licence.

## Releases
Small changes are collected; there is no release for each of them. A failing change does not enter a release. Version numbers follow Semantic Versioning.
