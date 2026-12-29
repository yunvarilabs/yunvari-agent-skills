---
name: performance-profiling
description: "Makes slow code, pages, queries or builds faster by measuring first, fixing the largest cost and proving the gain. Use when something is slow, uses too much memory or battery, times out, or when asked to optimise."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Performance profiling

1. **Define slow.** Which action, on what device, with how much data, how long now, how long is good enough. Without a target there is no end.
2. **Measure in realistic conditions.** Release build, real data size, warm and cold. Repeat at least five times; note median and worst, not the best run.
3. **Profile; do not guess.** Find the biggest share of time:

| Area | Tool |
|---|---|
| Python | `python -m cProfile -s cumtime`, `py-spy` |
| Node / browser | `node --cpu-prof`, DevTools Performance |
| PHP / Laravel | query log, Xdebug or Blackfire profile |
| SQL | `EXPLAIN ANALYZE` |
| Flutter | DevTools with `flutter run --profile` on a real phone |
| Android | Android Studio Profiler, Perfetto |

4. **Fix the largest item first.** Usual order of gain: do not do it → do it once (cache, batch, N+1) → do less (pagination, columns, resolution) → do it later or in parallel → do it faster (better algorithm, then micro-optimisation).
5. **Measure again** with the same method. Keep the change only if the gain is larger than the noise. Otherwise undo it.
6. **Check the price.** Same results, memory, first run, stale cache, readability.

A cache needs an answer to: what is the key, when is it wrong, who clears it, how large can it get. Parallel work needs a limit.

Report: before, after, method, number of runs, device and data size. Do not state a speed-up you did not measure.
