---
name: mobile-privacy-data-safety
description: "Checks what data an app really collects and keeps code, permissions, privacy policy, consent and store data-safety forms consistent. Use before a release, when adding an SDK, permission or analytics, or when filling in the Google Play Data safety form."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Mobile privacy and data safety

This is technical help, not legal advice. Say so when a legal decision is needed.

## 1. Inventory from the code, not from memory
| Source | Look for |
|---|---|
| merged manifest | permissions, also those added by libraries |
| dependencies | analytics, ads, crash, login, maps: read each SDK's data disclosure |
| network | every host the release build contacts (proxy or DNS log) |
| storage | database, preferences, files, backups, logs |
| sharing | exports, intents, clipboard, notifications on the lock screen |

For each data type write: collected or only on the device, sent to whom, purpose, required or optional, encrypted in transit, how it is deleted. For Google Play, "collected" means it leaves the device; an SDK counts.

## 2. Minimise
Remove what no feature needs. Photo picker instead of media permission, coarse instead of exact location, no unique identifiers in analytics. Remove unwanted library permissions with `tools:node="remove"`, then test.

## 3. Consent
Optional collection is off until the user agrees, where required. Refusing is as easy as agreeing, the app keeps working, and the choice can be changed later.

## 4. Three places, one truth
In-app information, privacy policy and store form must say the same. Compare them line by line and correct all three in the same change. The policy is public, names the developer and a contact, and exists in the app's languages.

## 5. Protect
- Secrets in the Android Keystore or iOS Keychain. No personal data in logs or crash reports.
- Decide about cloud backup: exclude sensitive files (`dataExtractionRules`).
- Account creation needs account deletion, inside the app and on the web.
- Apps for children: stricter rules for ads, identifiers and SDKs.

Output: the inventory table, contradictions, open questions for the owner. Do not submit the store form yourself.
