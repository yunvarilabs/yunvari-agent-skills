---
name: testing-strategy
description: "Decides what to test, at which level, and writes tests that catch real regressions without being brittle. Use when adding tests, choosing between unit, integration and end-to-end tests, fixing flaky tests, or when coverage is high but bugs still slip through."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Testing strategy

## What to test
Rank by *chance of breaking × cost when it breaks*. Money, permissions, data migration, parsing and date logic come first. Getters, framework code and constants need no tests.

| Level | Use for | Share |
|---|---|---|
| unit | rules, calculations, parsing, state changes | most |
| integration | database queries, HTTP handlers, file formats, anything whose bug lives between two parts | some |
| end-to-end | the three to ten flows the product cannot live without | few |

Choose the lowest level at which the bug could really happen. A query tested against a mocked database proves nothing about the query.

## Writing one
- Name it after behaviour: `refund_is_rejected_after_30_days`.
- Arrange, act, assert; one reason to fail.
- Assert the result, not how it was reached. If a refactoring without behaviour change breaks a test, the test is wrong.
- Cover: normal case, both sides of each boundary, empty, invalid, and the failure of each outside call.
- Mock only what you do not own or cannot control: network, clock, random, payment.
- A bug fix starts with a test that fails. Watch it fail for the right reason.

## Checking the tests
Break the code on purpose (flip a condition, return early). If nothing turns red, the test does not protect that line. Do this for critical rules instead of chasing a coverage number.

## Flaky tests
Never fix one with a retry or a longer sleep. Find the cause: shared state, test order, real clock, unordered result, animation, network. Wait for a condition, not for a time. If it cannot be fixed now, quarantine it with an owner and an issue, visibly.

Report what ran, what failed, what was skipped and why.
