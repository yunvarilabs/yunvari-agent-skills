---
name: web-security
description: "Protects web applications against common attacks - XSS, CSRF, injection, SSRF, unsafe uploads, headers and CORS mistakes - with concrete fixes and tests. Use when reviewing a website or web app for vulnerabilities, setting security headers, or handling uploads."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Web security

Only for applications the user owns or may test. General method and secret scan: `security-hardening`. Login: `web-authentication`.

| Risk | Fix | Test |
|---|---|---|
| XSS | template escaping; `textContent`; sanitiser for rich text; no user data in `<script>` or `href="javascript:"` | `"><img src=x onerror=alert(1)>` in every field, also in names, files, and admin pages |
| CSRF | `SameSite` cookie plus token on every changing request; `GET` changes nothing | send the form from another origin |
| SQL injection | bound parameters, allow-list for names | `'` and `1 OR 1=1` |
| foreign records | ownership in the query | second account, other id |
| SSRF | allow-list, block private and metadata addresses after DNS and redirects | `http://127.0.0.1`, `http://169.254.169.254` |
| open redirect | relative paths or allow-list | `next=//evil.example` |
| uploads | see below | renamed file, SVG with a script, very large file |

## Uploads
Limit size and number, check the real content and not only the extension, re-encode images, own random name, store outside the web root, serve with `Content-Disposition: attachment` and `nosniff`, ideally from another domain. Archives: limit the unpacked size and check paths.

## Headers
```
Content-Security-Policy: default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
```
Start a new CSP with `Content-Security-Policy-Report-Only`, use nonces instead of `unsafe-inline`. HSTS only when all subdomains use HTTPS.

**CORS**: name the allowed origins. Never reflect any origin together with credentials. CORS does not protect the server; it only relaxes the browser's rule.

## Operation
Debug off, directory listing off, `.env`, `.git` and backups not reachable (request them), admin area protected, updates installed, database user with minimal rights.

For each finding give the request that proves it, the impact, the fix and the test after the fix.
