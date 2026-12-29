---
name: android-native-kotlin
description: "Writes and reviews native Android code in Kotlin - lifecycle, coroutines, Compose, permissions, background work, widgets and platform channels - and fixes Gradle problems. Use for native Android apps, for the Android side of a Flutter app, or when a Gradle build fails."
license: MIT
metadata:
  author: Yunvari Labs
  version: "0.1.0"
---

# Android with Kotlin

## Lifecycle and coroutines
- The process can die at any time in the background. Restore the screen from `SavedStateHandle` and stored data; test with "Don't keep activities".
- UI state is a `StateFlow` in a `ViewModel`, collected with `collectAsStateWithLifecycle()` (Compose) or `repeatOnLifecycle`.
- `viewModelScope`, never `GlobalScope`. Rethrow `CancellationException`. Blocking work on `Dispatchers.IO`.
- No `Activity` or `View` in singletons or view models.

## Compose
State goes down, events go up. `remember` with correct keys, stable `key` in lazy lists, `rememberSaveable` for user input. No side effects in composition: `LaunchedEffect`.

## System rules
| Topic | Rule |
|---|---|
| permissions | ask when needed, explain, work without them, handle "never ask again" |
| background work | deferrable → WorkManager; exact time → alarm with its special permission; ongoing and visible → foreground service with a declared type |
| pending intents | `FLAG_IMMUTABLE` unless it must be mutable |
| components | `exported` explicit; exported ones check their input |
| edge to edge | handle window insets for system bars, cutout and keyboard |
| receivers | after reboot or app update, schedule again |

## Platform channel (Flutter)
Fixed channel name and argument types, answer exactly once, on the main thread; long work in a coroutine; clear error codes. The Dart side handles `MissingPluginException`.

## Gradle
1. Read the first "What went wrong", then `--stacktrace`.
2. Check the compatible set: JDK, Gradle, Android Gradle Plugin, Kotlin, compileSdk. Change them together, following the official table.
3. Dependency conflict: `./gradlew app:dependencies`.
4. Clean caches last, not first.

R8: test the release build. Add narrow keep rules for reflection and serialization, never `-dontobfuscate` or a keep rule for everything.
