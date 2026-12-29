---
name: reviewing-code
description: "Reviews a change for real defects and for clean, simple code, and reports findings by severity with a concrete failure for each. Use when asked to review code, a diff, a branch or a pull request, to check code quality, or before merging."
license: MIT
compatibility: "Requires Git."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "git"
---

# Reviewing code

## Steps
1. Read the goal of the change (issue, commit message, request). Without a goal, say what you assume.
2. Get the real diff: `git diff <base>...HEAD`. Read the whole function around each hunk and the callers of every changed signature.
3. Look for defects first, in this order:
   - wrong result: boundaries, empty, null, negative, duplicate, time zone, rounding, wrong operator
   - broken contract: callers, stored data, API fields, translations or config that the change forgot
   - failure path: an error swallowed, a resource left open, a half-written state after an exception
   - concurrency: check-then-act, double submit, retry that repeats a side effect
   - security: untrusted input reaching SQL, HTML, shell, file paths or redirects; a missing ownership check
4. Then look at the shape: duplicate of something the project already has, a branch that cannot happen, a name that lies, a function that does two jobs, an abstraction with one user.
5. Prove each finding. Name the input or state and what goes wrong. If you cannot, lower it to a question or drop it. Run the existing tests; write a failing one for a serious bug when that is cheap.

## Report
One line per finding: `severity file:line - what breaks - when - suggested fix`.
- **Blocker**: data loss, security hole, crash or wrong result in normal use.
- **Should fix**: wrong in a realistic edge case, or will clearly cost time later.
- **Optional**: at most three, only if they make the code simpler.

Say what you did not check (not run, no test environment, generated files skipped). "No findings" is a valid result.

## Do not
- Repeat what the formatter or linter reports, or ask for a rewrite in your own style.
- Mix old problems into the review of a new change; list them separately in one line.
- Fix anything unless you were asked to.
