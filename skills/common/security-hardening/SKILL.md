---
name: security-hardening
description: "Finds and fixes security problems in an application you are allowed to test - secrets in files and Git history, injection, access control, unsafe defaults and dependencies. Use when hardening an app, before publishing a repository or release, when a secret may have leaked, or when code handles login, uploads, payments or personal data."
license: MIT
compatibility: "Requires Python 3.9+, Git."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python git"
---

# Security hardening

Work only on systems the user owns or is authorised to test. Do not run tests against production unless told to.

## 1. Secrets
```
python scripts/secret_scan.py PROJECT --history --deny my-words.txt
```
Checks files and all commits; values are masked. The scan finds known patterns, not every secret, so also look at config files yourself. If a real secret was pushed: **revoke it first**, then remove it.

## 2. Follow untrusted input
List every entry point (HTTP, files, deep links, webhooks, messages, URL parameters) and trace it to where it is used.

| Reaches | Need |
|---|---|
| SQL | bound parameters; allow-list for column and sort names |
| HTML | context-aware escaping; sanitiser for rich text; no `innerHTML` with user data |
| shell | no shell: argument list; fixed command |
| file path | resolve, then check it is still inside the allowed folder; own file names |
| URL fetch | allow-list of hosts; block private addresses, also after redirects |
| deserialiser, template | never for user data |

## 3. Access
- Check on the server, for every request, that *this* user may touch *this* record. Hidden buttons are not protection.
- Test it: user A requests user B's id. Test read, write, delete, export and file download.
- Deny by default. Admin and tenant checks live in one place.

## 4. Data and defaults
- Passwords: Argon2id or bcrypt. Tokens: random, short-lived, revocable, stored hashed.
- TLS everywhere; cookies `Secure`, `HttpOnly`, `SameSite`.
- No debug mode, stack trace, default account or open storage bucket in production. Logs hold no secrets or personal data.
- Rate-limit login, reset, sign-up and expensive endpoints.

## 5. Report
For each finding: place, how it can be abused, impact, fix, and the test that proves the fix. Put exploitable ones first. State what was not examined. Never "fix" something by switching off a protection.
