---
name: dependency-management
description: "Chooses, updates, audits and removes third-party packages safely - need, maintenance, licence, size, lock files and known vulnerabilities. Use before adding a package, when updating dependencies, after a security advisory, or when a build breaks because of versions."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Dependency management

## Before adding one
1. Does the language, framework or an existing dependency already do it?
2. Could about 30 lines of own code do it, without risk (not cryptography, dates or parsing)?
3. Check the exact name at the official registry (typosquatting), last release, open security issues, number of maintainers, install scripts, transitive packages, size.
4. Licence fits the project. MIT, BSD, Apache-2.0 and ISC are usually simple; GPL/AGPL or "no licence" needs a decision by the owner.

Write down why it was added.

## Lock and install
Applications commit the lock file and install from it: `npm ci`, `pip install -r` with pinned versions, `composer install`, `flutter pub get --enforce-lockfile`. Libraries declare a range and test both ends.

## Audit
`npm audit` · `pip-audit` · `composer audit` · `flutter pub outdated` · `./gradlew dependencies`. For each finding check whether the vulnerable code is reachable before calling it critical, and never run a forced automatic fix without reading its changes.

## Update
1. Clean state and green tests first.
2. Patch and minor versions together; each major version alone, with its migration guide.
3. Update, build, test, open the app once, commit manifest and lock file together.
4. Red: go back, then find the guilty package by halving the list.

## Remove
Search for imports, config, build plugins and generated code. Remove, reinstall from the lock file, build, compare size.

Do not pin a workaround without a comment that says when it can go away.
