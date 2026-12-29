---
name: git-workflow
description: "Keeps Git history readable and safe - branches, small commits, clear messages, conflicts, undoing mistakes, tags and releases. Use when committing, splitting work into commits, resolving a merge conflict, recovering lost work, or preparing a release."
license: MIT
compatibility: "Requires Git."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "git"
---

# Git workflow

## Before a commit
1. `git status` and `git diff` (then `git diff --staged`). Read every line that goes in.
2. Stage by path, not with `git add -A`, when the folder holds unrelated work.
3. No secrets, build output, personal paths or debug code. `.gitignore` does not remove what is already tracked.
4. Tests pass at this commit.

One commit is one idea that could be reverted alone. Separate moving or formatting code from changing it.

## Message
```
Short summary in the imperative, at most about 70 characters

Why the change was needed and what a reader would not see from the diff.
```
Follow the style that the repository already uses (for example Conventional Commits).

## Conflicts
Understand both sides before editing: `git log --merge -p <file>`. Keep the intent of both, then build and test. A conflict-free merge can still be wrong when a function was renamed on one side and called on the other.

## Undo
| Situation | Command |
|---|---|
| unstage | `git restore --staged FILE` |
| last commit, not pushed | `git reset --soft HEAD~1` |
| already pushed | `git revert COMMIT` |
| lost commit or branch | `git reflog`, then `git branch rescue HASH` |
| committed a secret | rotate the secret first; removing it from history comes second |

## Ask before
Force push, rewriting shared history, `reset --hard`, `clean -fd`, deleting branches, pushing, tagging a release. Prefer `--force-with-lease` to `--force`. Set the author only in the repository (`git config user.email ...` without `--global`) unless told otherwise.

## Releases
Semantic Versioning: breaking = major, new feature = minor, fix = patch; below 1.0.0 the interface may still change. Update the changelog, tag `vX.Y.Z` on the tested commit, and never move a published tag.
