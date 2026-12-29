---
name: frontend-engineering
description: "Builds semantic, responsive and maintainable web interfaces with HTML, CSS, JavaScript and TypeScript. Use when writing or fixing page markup, layout, responsive behaviour, forms, browser JavaScript or TypeScript types."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Frontend engineering

Visual direction: `frontend-design`. This skill is about correct and robust construction.

## HTML
Use the element that already does the job: `button`, `a`, `form`, `label`, `dialog`, `details`, `table`. One `h1`, headings in order, `main`, `nav`. A page is readable and forms can be sent before JavaScript has loaded, where that is realistic.

## CSS
- Small screen first; add space with `min-width` queries, or container queries for components.
- Layout with grid and flex, distance with `gap`. `minmax(0, 1fr)` and `min-width: 0` stop content from breaking out.
- Fluid sizes with `clamp()`, `rem` for text, `100dvh` for full height on phones.
- Design values as custom properties. Low specificity; no `!important` to win against your own code.
- Images: `width`, `height`, `srcset`, `sizes`; `object-fit`.
- Respect `prefers-reduced-motion` and `prefers-color-scheme`.

## JavaScript
- Every `fetch`: check `response.ok`, handle offline and timeout (`AbortSignal.timeout`), ignore outdated answers when the user types quickly.
- Prevent double submits; show what is happening; keep the input after an error.
- User data with `textContent`. Event delegation for lists. Remove listeners and timers.
- State that should survive reload or be shared belongs in the URL.

## TypeScript
`strict: true`. `unknown` instead of `any`; check data from outside at runtime, a type does not do that. Union types with a `kind` field for states, so impossible combinations cannot be written. Do not silence errors with `as` or `!`.

## Check in a browser
Width 320, 768, 1280 px and 200 % zoom, no horizontal scrolling, keyboard only, long words, empty and full lists, slow network, console without errors. Use `playwright-cli` for screenshots. If you did not open it, say so.
