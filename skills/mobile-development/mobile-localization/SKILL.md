---
name: mobile-localization
description: "Localizes mobile apps - text extraction, plurals, dates, numbers, right-to-left layouts, store texts - and checks Flutter ARB files for missing keys and wrong placeholders. Use when adding a language, when text is untranslated or cut off, or when ARB files must be checked."
license: MIT
compatibility: "Requires Python 3.9+."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python"
---

# Mobile localization

```
python scripts/check_arb.py lib/l10n --template app_en.arb
```
Finds missing, extra, duplicate and empty keys and different placeholders. "Identical" is only a note: some words are the same in both languages.

## Text
- No visible text in code, including errors, notifications, widgets, sharing texts and accessibility labels.
- Whole sentences with placeholders, never pieces joined in code: word order differs.
- Plurals with ICU: `{count, plural, =0{No items} one{1 item} other{{count} items}}`. Each language needs its own categories (Turkish: one, other; Russian and Arabic more).
- Describe the context for the translator in the `@key` entry.

## Format
- Dates, numbers, currency and first day of the week through the locale library (`intl`, `java.time`, `NumberFormat`).
- Turkish: `I/ı` and `İ/i`. Use locale-aware case conversion for display and locale-free conversion for keys and comparison. Sorting needs a locale-aware collator.
- Store data without locale: ISO dates, numbers with a point.

## Layout
Allow 30-40 % more length. `start/end` instead of `left/right`. Test a right-to-left language, the longest language, and 200 % text.

## System
Android: per-app language with `localeConfig`, resources limited to the supported languages. iOS: `CFBundleLocalizations`. Changing the language must also update notifications and widgets.

## Store
Title, descriptions, screenshots and release notes per language, within the length limits of the store. Search words are researched, not translated.

A machine translation that nobody has reviewed is marked as such in the report.
