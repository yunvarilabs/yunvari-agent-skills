# Security

## Report a problem
Please do not open a public issue. Use **Security → Report a vulnerability** in this repository. Describe the file, how it can be abused, and how to reproduce it. We aim to answer within 7 days. Supported is the latest release.

If you find a real secret in this repository, report it the same way.

## What we do
- Scripts are readable source, without hidden network access or telemetry.
- The installer never asks for administrator rights and changes no security settings.
- `skills-lock.json` contains a checksum for each skill; the installer refuses changed files.
- Third-party skills are fixed to a reviewed commit.
- CI scans files and Git history for secrets. GitHub Actions are pinned to a commit and have read-only access.

## What you should know
- A skill is a set of instructions for a program that can run commands. Read a skill before you install it, and keep the permission questions of your agent switched on.
- Checksums protect against damaged or changed files, not against a compromised repository.
- `ffmpeg-skill` and `playwright-cli` use npm packages of their authors, which are not part of this repository.
- A secret scan finds known patterns. It is no guarantee.
