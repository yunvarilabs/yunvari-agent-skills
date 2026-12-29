---
name: android-release-readiness
description: "Verifies an Android release before Google Play upload - inspects the APK or AAB for debug flag, signature, versions, permissions, 64-bit and 16 KB support, test ad ids and size, and works through the store checklist. Use when building a release, checking an APK or AAB, or preparing a Play Store submission."
license: MIT
compatibility: "Requires Python 3.9+."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python"
---

# Android release readiness

## 1. Build from a clean, tested state
Analysis without issues, tests green, version code higher than every uploaded one, changelog written. Signing passwords come from the owner's local configuration; never ask for them in chat, print them or commit them.

## 2. Inspect the file itself
```
python scripts/inspect_android.py APP.aab --package com.example.app --min-target 35
```
No Android SDK needed. Look up the target API level that Google Play requires **today** and pass it as `--min-target`.

- `FAIL`: do not upload. `CHECK`: needs a decision, for example a sensitive permission.
- "Signature present" is not "right key". Compare the fingerprint with Play Console: `apksigner verify --print-certs APP.apk` or `keytool -printcert -jarfile APP.aab`.

## 3. Try the release build on a device
Fresh install, **update over the published version with existing data**, offline start, denied permissions, notifications, purchase, ads, links, back gesture, rotation, dark mode, one old and one new Android version. Minified builds fail in places where debug builds do not.

## 4. Store
| Item | Limit |
|---|---|
| title / short / full description | 30 / 80 / 4000 characters |
| icon | 512x512 PNG |
| feature graphic | 1024x500 |
| phone screenshots | 2-8, real screens of this version |
| release notes | 500 characters per language |

Also: privacy policy reachable, data-safety form (`mobile-privacy-data-safety`), content rating, target audience, ads declaration, permission declarations, access data for the reviewer, countries, `app-ads.txt`. No unverifiable claims such as "best" in texts.

## 5. Roll out
Internal test → closed test (new personal accounts have extra testing requirements; check the current rule) → staged production at 5-20 %. Watch crash and ANR rates before raising it. Keep the exact AAB, mapping file, symbols and commit of every release.

The owner uploads and publishes. Report: passed, failed, not tested, and what only the owner can do in the console.
