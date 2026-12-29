---
name: react-development
description: "Builds and reviews React applications - component boundaries, state, effects, data fetching, forms, performance and tests. Use when writing or fixing React or Next.js components, when there are too many re-renders, stale state, hydration errors or effect loops."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# React development

Check the versions of React and the framework first; follow the project's router, data library and style.

## State
- Compute instead of storing: what follows from props or state is not state.
- Keep state next to its use; lift it only when two places need it. Filters and tabs belong in the URL. Server data belongs in the framework loader or a query library, not in a global store.
- Update with the previous value: `setCount(c => c + 1)`. Never change objects in place.
- Reset a component with `key`, not with an effect.

## Effects
Only for synchronising with something outside React. Not for computing values, not for reacting to a click (use the handler). Every effect cleans up. Do not silence the dependency rule: fix the cause.
Data fetching in an effect needs protection against outdated answers; better use the loader or library.

## Server components
Server by default, `"use client"` at the smallest leaf that needs interaction. Props across the border must be serialisable. Secrets stay on the server. A server action is a public endpoint: validate and authorise in it.
Hydration error: server and browser rendered differently (time, random, locale, `window`, invalid nesting).

## Performance
Profile first. Then: move state down, pass `children`, stable `key` (not the index for changing lists), virtualise long lists, split by route. `memo`, `useMemo`, `useCallback` only where the profiler shows a gain, and not when the React Compiler is active.

## Forms and errors
Native form plus `label`; errors connected with `aria-describedby`; validation again on the server. Error boundary per area, `Suspense` with a placeholder of the same size.

## Tests
Testing Library: find by role and name, use the component like a person does. No tests of internal state. Mock at the network, not at your own hooks.

Finish: type check, lint, test, production build.
