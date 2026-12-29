---
name: admob-integration
description: "Adds AdMob ads to a mobile app without policy violations or a bad experience - test ids, consent, banner, interstitial, native, rewarded and app-open ads, frequency limits and app-ads.txt. Use when adding, changing or debugging ads in an app."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# AdMob integration

## Ids
- During development use **only** Google's public test ids or registered test devices. Real ads tapped by the developer can close the account.
- Real ids come from the owner through build configuration, separate for debug and release. The release build stops if an id is missing or is a test id.
- One switch turns all ads off, and the app then works normally.

## Order at start
1. Request consent information (UMP), show the form if required.
2. Only if `canRequestAds` is true: initialise the SDK, then load ads.
3. Settings contain a way to change the privacy choice.
4. Children: set the child-directed or age-of-consent tags and follow the Families policy.

The first screen never waits for this.

## Formats
| Format | Place | Rule |
|---|---|---|
| banner | fixed area, not over content | reserve the height, adaptive size |
| interstitial | natural break, for example after a finished level | never at start, exit, on every tap or during a task |
| rewarded | the user chooses it | reward only in the earned callback; no ad available must not look like a fault |
| native | inside a list | marked as an ad, distance to buttons |
| app open | return to the app | not on the first starts |

Limit frequency in one place: minimum time, minimum number of actions, maximum per day, a grace period for new users. Test these rules without the SDK.

## Technical
Load ahead, check the age (about one hour, app open four), dispose after use, retry with growing delay. No fill is normal. Do not reload in a loop.

## Before release
Release build shows no test ids (`android-release-readiness` checks it), `app-ads.txt` is reachable on the developer website named in the store, the data-safety form mentions ads and the advertising id, and accidental taps are impossible at large font sizes.
