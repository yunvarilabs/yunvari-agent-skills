---
name: mobile-ui-ux
description: "Designs and reviews mobile screens for clarity, reach, all states, accessibility and different screen sizes. Use when designing an app screen, improving usability, checking accessibility with TalkBack or VoiceOver, or adapting to tablets and dark mode."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Mobile UI and UX

1. **One screen, one main task.** Name it. The main action is visible without scrolling and reachable with the thumb.
2. **Follow the platform**: back gesture, system bars, share sheet, date picker. Material 3 on Android, Human Interface Guidelines on iOS.
3. **Design every state**: first use, loading, empty (says what to do), error (says what happened and how to go on), offline, partial, success, very long and very many.
4. **Forgive.** Undo is better than "Are you sure?". Confirm only what cannot be undone. Input survives rotation and a phone call.
5. **Ask late.** Permissions, sign-up and ratings come when their benefit is clear.

## Accessibility
- Touch targets at least 48x48 dp with 8 dp distance.
- Contrast 4.5:1 for text, 3:1 for large text and icons. Never colour alone.
- Works at 200 % font size without cut or overlapping text.
- Every icon button and informative image has a label; decoration is hidden from the screen reader; order follows the meaning.
- State is spoken ("selected", "3 of 10"), changes are announced, reduced motion is respected.
- Go through the main task once with TalkBack or VoiceOver. An automatic scan does not replace that.

## Layout
Spacing in steps of 4 or 8. Width classes instead of device names: below 600 dp one column, from 600 dp two panes or a limited width. Test 320 dp, a tablet, landscape, split screen, gesture and button navigation, dark mode, and the longest language.

## Feel
React within 100 ms. Above 1 s show progress, above 10 s let the user leave. Movements of 150-300 ms that explain something.

Review output: screen, problem, who is affected, fix, severity. Include a screenshot of the running app when possible.
