---
name: app-launcher-icon
description: Use when starting development of a new app from this template, right after the application id is chosen, or when the launcher icon, app icon, home-screen icon, adaptive icon or store icon must be replaced, generated or reviewed — the template still ships the default Flutter icon until this is done.
compatibility: Requires python3 >= 3.9 (standard library only) and the flutter_launcher_icons dev dependency already in pubspec.yaml.
metadata:
  version: "1.0"
  scope: project
---

# app-launcher-icon

A new app does not start feature work while it still shows the default Flutter
icon. This is the second decision of a new app, right after
**app-package-name** and the rename in **new-app-bootstrap**. The artwork is
the owner's: never draw, download or invent an icon.

## 1. Ask for the artwork (one message)

| Ask | Needed | Notes |
|---|---|---|
| **Icon** | Yes | One square PNG, **1024 × 1024**, artwork filling the square, no rounded corners, no shadow (the OS applies the mask). |
| **iOS transparency** | — | App Store rejects an alpha channel; the config sets `remove_alpha_ios`, but the owner should still send it opaque. |
| **Android adaptive** | No | A foreground PNG 1024 × 1024 with the logo inside the central 66 % (the OS crops the rest) plus a background colour. Without it, Android uses the same PNG. |

No artwork yet: stop and hand it back as the owner's to-do; do not continue
with a placeholder and do not commit one as final.

## 2. Install the files

1. Put the PNGs in `assets/icon/` (`icon.png`, and `icon_foreground.png` for
   adaptive). It is not listed under `flutter: assets:`: the icon is not
   bundled in Dart, only read by the generator.
2. Add the config at the end of `pubspec.yaml` (no new dependency;
   `flutter_launcher_icons` is already a dev dependency):

```yaml
flutter_launcher_icons:
  android: true
  ios: true
  image_path: assets/icon/icon.png
  remove_alpha_ios: true
  adaptive_icon_background: "#FFFFFF"        # the owner's brand colour
  adaptive_icon_foreground: assets/icon/icon_foreground.png   # omit with no adaptive art
```

3. Generate: `dart run flutter_launcher_icons`. It rewrites the Android
   `mipmap-*` and iOS `AppIcon.appiconset` files.
4. Validate: `python3 .claude/skills/app-launcher-icon/scripts/check_icon.py`
   (exit 0 = size, alpha and config are right; exit 1 lists each problem).

Do not run `flutter run`, emulators or builds to look at it: the owner
checks the icon on a device.

## 3. Commit (follow `atomic-commits`)

Separate commits, each with few files:

1. `chore(assets): add the app launcher icon artwork`
2. `build(icon): configure flutter_launcher_icons`
3. `chore(android): generate the launcher icons` (the `mipmap-*` files)
4. `chore(ios): generate the launcher icons` (the `AppIcon.appiconset` files)

## Common mistakes

| Mistake | Effect |
|---|---|
| Icon not square or not 1024 × 1024 | Blurry or rejected by the store |
| iOS icon with transparency | App Store Connect rejects the upload |
| Logo on the edge of the adaptive foreground | Android crops it |
| Rounded corners baked into the PNG | Double mask: the icon looks shrunk |
| Starting features with the default icon | The template's icon reaches a device or a tester |
