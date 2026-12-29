---
name: web-ci-cd
description: "Sets up and repairs CI/CD pipelines, mainly GitHub Actions - checks, caching, secrets, preview, deployment and rollback. Use when creating or fixing a workflow, when CI is slow or flaky, or when automating the deployment of a web application."
license: MIT
compatibility: "Requires Git."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "git"
---

# CI/CD

## Pipeline
Every change: install from the lock file → format and lint → type check → tests → build → audit. The main branch: deploy to a test environment → smoke test → production after approval.

Everything the pipeline does can be started locally with the same command. Quick checks first; stop early.

## GitHub Actions
```yaml
permissions:
  contents: read
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
```
- Least permissions, a time limit for each job, third-party actions pinned to a full commit SHA.
- Never insert `${{ github.event.* }}` text directly into `run:`; pass it through `env:`. Otherwise a pull request title can run commands.
- `pull_request_target` together with checking out foreign code gives strangers your secrets. Do not combine them.
- Secrets in environments with approval; for cloud providers OIDC instead of stored keys. Never print them.
- Cache downloads with the lock file's hash as the key, not build results you cannot trust.

## Deployment
Build once and move the same artefact through all environments. Migrations are compatible with the old **and** the new code. Atomic switch (new folder plus symlink, container or slot). Health check after it, automatic return to the previous version on failure. Backup before risky migrations.

## Repair
Read the first error, not the last. Reproduce it locally with the same versions. Difference to local: case-sensitive file names, missing file, environment value, time zone, order. A test that fails only sometimes is repaired, not repeated until green.

Report what the pipeline does **not** check. Ask before the first real deployment, new secrets, or protection rules.
