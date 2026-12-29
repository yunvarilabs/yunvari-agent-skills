---
name: flutter-development
description: "Builds and restructures Flutter apps in Dart - project structure, state management, navigation, async code, theming and widget performance. Use when creating or changing a Flutter app, choosing state management, or fixing rebuild, lifecycle or async bugs."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Flutter development

## First
Read `pubspec.yaml`, `analysis_options.yaml` and one existing feature. Use the project's state management, routing and folder style. Do not introduce a second one.

## Structure
```
lib/core/       theme, routing, database, services used by several features
lib/features/<name>/{data,domain,presentation}
```
Rules and calculations are plain Dart without Flutter imports, so they can be tested without widgets. A small app does not need every layer.

## State
| Need | Use |
|---|---|
| one widget | `setState` |
| one screen or a few | `ValueNotifier` / `ChangeNotifier` |
| app-wide, async, many dependencies | the library the project already has (Riverpod, Bloc, Provider) |

- Immutable state objects; loading, error, empty and data are all represented.
- One owner per piece of state. Derive the rest, do not store it twice.

## Traps
- After every `await` in a `State`: `if (!mounted) return;` before using `context` or `setState`.
- Dispose controllers, focus nodes, subscriptions, timers and animations.
- Do not create a `Future` in `build` for `FutureBuilder`; create it in `initState`.
- No I/O or heavy work in `build`. JSON of more than about 1 MB: `compute` or an isolate.
- `const` constructors, `ListView.builder` for long lists, `cacheWidth` for large images.
- Colours and text styles from `Theme`, never hard-coded. Test dark mode.
- Text from localization files, never in widgets.
- Keep the Android back gesture working: `PopScope`.

## Finish
```
dart format .
flutter analyze        # zero issues
flutter test
```
Open the changed screen on a device or emulator in light and dark mode, small screen and 200 % text. If you could not, say so.
