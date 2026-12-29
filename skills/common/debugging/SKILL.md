---
name: debugging
description: "Finds the root cause of a bug by reproducing it, narrowing it down and proving the cause before changing code. Use when something fails, crashes, gives a wrong result, works only sometimes, or when a previous fix did not help."
license: MIT
compatibility: "Requires Git."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "git"
---

# Debugging

1. **Reproduce.** Get the exact input, version, environment and full error text. Reduce it to the smallest command or test that fails. If it does not fail for you, find the difference (data, config, version, time, locale, OS) before touching code.
2. **Read the evidence.** Start at the first error in the log, not the last. In a stack trace, find the first line that belongs to the project.
3. **Narrow it down.** Halve the search space each time:
   - worked before: `git bisect start; git bisect bad; git bisect good <commit>`
   - long pipeline: check the value in the middle, then the half that is wrong
   - big input: remove half of it
4. **State one hypothesis** as "X happens because Y, so if I do Z I will see W". Test it with the cheapest experiment. Change one thing at a time and undo it if it did not help.
5. **Fix the cause, not the place where it shows.** A null check that hides a value which must never be null is not a fix.
6. **Prove it.** The reproduction passes, fails again when the fix is removed, and the rest of the tests still pass. Keep the reproduction as a regression test.
7. **Look for siblings.** Search for the same mistake elsewhere and report what you find.

## Typical causes by symptom
| Symptom | Look first at |
|---|---|
| works on my machine | config, version, case-sensitive paths, locale, missing file in version control |
| only sometimes | race, test order, time or random value, cache, timeout |
| only in release or production | minification, debug-only code, environment values, permissions |
| after an update | changelog of the dependency, lock file, stale build output |
| broken letters | encoding at the boundary: file, database connection, console, HTTP header |

After three failed hypotheses, stop. Write down what is ruled out and question the assumption all three shared.

Remove your debug output at the end. Report: cause, evidence, fix, how it was verified, what is still unknown.
