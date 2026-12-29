---
name: firebase-integration
description: "Integrates Firebase into mobile apps safely - setup per build type, Analytics and Crashlytics with consent, Remote Config, Messaging, Auth, Firestore security rules and cost control. Use when adding or debugging Firebase, or writing Firestore rules."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Firebase integration

Use only the products the app needs. Never invent project ids or keys; the owner creates the project and supplies `google-services.json`. Keep that file out of public repositories.

## Setup
- Separate projects, or at least separate apps, for debug and release.
- The app must start when Firebase is missing, blocked or offline: initialise with error handling and a time limit, and do not hold the first frame.
- Package name and signing fingerprints (upload key **and** the Play signing key) must match, otherwise sign-in fails only in the store version.

## Analytics and Crashlytics
- Collection stays off until the user has agreed, where the law requires consent. Manifest flags switch it off by default; the app enables it after consent.
- Fixed list of event names. A filter rejects names, e-mail, phone, location, file names and free text. Test the filter.
- Store data-safety form, privacy policy and in-app text describe the same data.
- Verify with DebugView. Force one test crash in a release build and check that its stack trace is readable (mapping file and symbols uploaded).

## Remote Config
Built-in defaults that work offline. Validate values. Not for secrets: everyone can read them.

## Messaging
Ask for notification permission after a reason was shown. Tokens change: update them. Handle foreground, background and terminated state separately.

## Firestore and Storage
- Start with closed rules. Never publish `allow read, write: if true`.
```
match /users/{uid}/{doc=**} { allow read, write: if request.auth != null && request.auth.uid == uid; }
```
- Validate type, size and allowed fields in the rules, and test them in the emulator with a foreign user.
- You pay per read: paginate, avoid listeners on large collections, set a budget alert.
- Admin keys belong on a server, never in the app.
