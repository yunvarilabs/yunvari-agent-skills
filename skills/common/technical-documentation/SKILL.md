---
name: technical-documentation
description: "Writes and repairs README files, guides, API docs, changelogs and decision records that match the real behaviour. Use when asked to document something, when the docs are outdated, or when a change makes an existing document wrong."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Technical documentation

1. **Reader and task.** Who reads this, and what do they want to have done afterwards? Pick one kind of page: tutorial (learn), how-to (do), reference (look up), explanation (understand). Do not mix them.
2. **Truth.** Read the code and run every command you write, on a clean copy if possible. Mark what you could not run. Never invent an option, version, number or screenshot.
3. **Order.** What it is → smallest working example → common tasks → options → problems. The first screen must answer "is this for me?".
4. **Write.** Short sentences, the reader does the action ("Run", "Open"). One name per concept. Explain a term once or avoid it. Commands can be copied: no prompt signs, no mixed output, placeholders in CAPITALS with an explanation.
5. **Cut.** Delete what the reader can see from the code, marketing words, and history that belongs in the changelog.

## README minimum
Purpose in one sentence, requirements with versions, install, first use, where to go next, licence.

## Changelog
For users, newest first, grouped as Added / Changed / Fixed / Removed / Security. Say what changes for them, and how to migrate when something breaks.

## Comments in code
Say why: a constraint, a trap, a link to the source of a rule. Not what the next line does.

## Keep it true
Change docs in the same commit as the behaviour. Search the docs for every renamed command, option or file. One fact lives in one place; elsewhere, link to it.
