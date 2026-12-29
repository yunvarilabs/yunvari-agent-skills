---
name: flutter-testing
description: "Writes reliable unit, widget, golden and integration tests for Flutter apps and fixes flaky ones. Use when adding tests to a Flutter project, testing a screen, database or migration, or when flutter test fails or hangs."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Flutter testing

| Level | For | Tool |
|---|---|---|
| unit | rules, parsing, calculations, repositories | `flutter_test` |
| widget | one screen with fake services: states, input, navigation | `testWidgets` |
| golden | a few stable components | `matchesGoldenFile` |
| integration | three to six critical flows on a device | `integration_test` |

## Widget tests
- Inject the clock, database and network; never use the real ones. Wrap with the same `MaterialApp` settings: theme, localization, routes.
- `pump()` for one frame, `pump(duration)` for a known animation. `pumpAndSettle()` hangs on endless animations such as progress indicators.
- Find by meaning (`find.text`, `find.bySemanticsLabel`, `find.byKey`), not by position.
- Test loading, empty, error and data, plus one case with long text, small screen and large font:
```dart
tester.view.physicalSize = const Size(320, 568);
tester.view.devicePixelRatio = 1;
addTearDown(tester.view.reset);
```
An overflow is reported as an exception, so this finds broken layouts.
- Check accessibility: `expect(tester, meetsGuideline(androidTapTargetGuideline));` also `labeledTapTargetGuideline` and `textContrastGuideline`.

## Database
Run real SQL with an in-memory database (`sqflite_common_ffi`). For each schema version, create the old database with data, migrate, and check both the structure and the rows.

## Always cover
Money and rounding, dates around midnight and time zone change, duplicate taps, restoring a damaged backup, every language file having the same keys, privacy filters for analytics.

## Flaky
Look for real time, shared static state between tests, a missing `await`, plugins without a fake (`MissingPluginException`), fonts in golden files. Do not add delays.

Report number passed, failed and skipped, and what was only tested without a device.
