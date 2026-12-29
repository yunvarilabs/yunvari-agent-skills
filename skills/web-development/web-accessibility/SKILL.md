---
name: web-accessibility
description: "Makes websites usable with keyboard, screen reader, zoom and reduced vision according to WCAG 2.2 AA, and reviews existing pages. Use when asked about accessibility, a11y, WCAG, contrast, focus, ARIA, or when building menus, dialogs, tabs and forms."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Web accessibility

Automatic tools find only a part of the problems. Do both: scan and manual test.

## Manual test, 10 minutes per page
1. **Keyboard only**: everything reachable, visible focus, logical order, no trap, Escape closes, focus returns.
2. **Zoom 200 % and 400 %** (320 px wide): nothing lost, no two-way scrolling.
3. **Screen reader** (NVDA, VoiceOver): title, headings, landmarks, names of buttons and links, errors are announced.
4. **Contrast**: text 4.5:1, large text 3:1, borders and icons of controls 3:1. Focus is not hidden behind fixed bars.
5. **Forms**: visible label, error in text at the field, no colour-only hints, `autocomplete`, pasting passwords allowed.
6. **Motion and media**: captions, pause button, `prefers-reduced-motion`.
7. Targets at least 24x24 px; every drag has an alternative by click.

First quick scan of a page's HTML: `technical-seo` contains `audit_html.py`; for running pages use axe or Lighthouse.

## Building
- Native element before ARIA. Wrong ARIA is worse than none.
- Name of a control = visible text, or `aria-label` for icon buttons.
- `alt`: what the image tells here; `alt=""` for decoration.
- Dialog: `<dialog>` with `showModal()`, a heading as its name, focus inside.
- Menu button and accordion: `aria-expanded`. Tabs, combobox, tree: follow the ARIA Authoring Practices completely, including arrow keys, or use a tested library.
- Changes without page load: short text in an existing `aria-live="polite"` region. After navigation in a single-page app, move focus to the heading.

## Report
Problem, place, affected people, WCAG criterion, fix, severity (blocks the task / makes it hard / minor). Say which tools and screen reader were really used. Do not write "WCAG compliant" after an automatic scan.
