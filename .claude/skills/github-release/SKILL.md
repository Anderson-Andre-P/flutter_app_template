---
name: github-release
description: Use when a version must be published as a GitHub tag and Release so people can download and install the app without the source code, when asked to create a tag, a release, an APK download or a pre-release, when the Release workflow fails or a tag was cut on the wrong commit, or when setting up Android release signing for the workflow.
compatibility: Requires python3 >= 3.9 and git. Publishing runs in GitHub Actions (.github/workflows/release.yml); the owner pushes the tag.
metadata:
  version: "1.0"
  scope: project
---

# github-release

A pushed tag `vX.Y.Z` makes `.github/workflows/release.yml` build the Android APK and publish it as a GitHub Release, with the `CHANGELOG.md` section as the notes and a `SHA256SUMS.txt`. Anyone opens the Releases page, downloads the `.apk` and installs it. This skill is the step after **changelog-and-versioning**: that one produces the release commit, this one validates it and hands the tag to the owner.

## What is published, and what is not

| Target | Published here | Why |
|---|---|---|
| Android `.apk` | Yes | Installable straight from a download |
| iOS | No | An `.ipa` only installs through TestFlight or the App Store with the owner's Apple account and signing |
| Store upload (Play) | No | The owner uploads a bundle built and signed with their own key |

## Procedure

1. The release commit exists (`chore(release): x.y.z`, `pubspec.yaml` and `CHANGELOG.md`), per changelog-and-versioning.
2. Validate: `python3 .claude/skills/github-release/scripts/check_release.py x.y.z`. Exit 0 means `pubspec.yaml` matches, the `CHANGELOG.md` section is filled, tracked files are clean and the tag is free. Fix every `PROBLEM` before going on.
3. **Hand the commands to the owner**, never run them: the script prints `git tag -a vX.Y.Z -m "X.Y.Z"` and `git push origin <branch> vX.Y.Z`. Tags and pushes are the owner's (localOnly), and the push is what publishes.
4. The owner watches Actions → Release. On success the Release appears under Releases; the README "Download" link points to `releases/latest`.
5. Never run `flutter build` yourself to prepare it; CI builds it.

A pre-release is a tag with a suffix: `v1.3.0-rc.1` (pubspec stays `1.3.0+N`). The workflow marks any tag containing `-` as a pre-release, so it is not the "latest".

## What the workflow checks

- The tag, without the `v`, must equal the `pubspec.yaml` version, or the build stops before publishing. Cause: the tag was cut on the wrong commit. Fix: the owner deletes the tag (`git tag -d vX.Y.Z` and `git push origin :refs/tags/vX.Y.Z`), the release commit is corrected and the tag is created again.
- The APK name is `<package>-vX.Y.Z-android.apk`; the build number is the `+BUILD` of `pubspec.yaml`, so rebuilding a tag gives the same app.
- Missing `CHANGELOG.md` section: the Release is still created, with GitHub's generated notes. `check_release.py` prevents that case beforehand.
- Test without publishing: Actions → Release → Run workflow, with a label such as `v0.0.0-dev`. The APK stays as a run artifact.

## Signing (the owner's, one time)

Without secrets the APK is signed with the debug key: installable for testers, flagged as "testing only" in the notes, and a later build signed differently cannot update over it. For a real distribution the owner creates a key and stores four repository secrets (Settings → Secrets and variables → Actions):

| Secret | Value |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | the keystore file, base64: `base64 -i release.jks \| pbcopy` |
| `ANDROID_KEYSTORE_PASSWORD` | the store password |
| `ANDROID_KEY_ALIAS` | the key alias |
| `ANDROID_KEY_PASSWORD` | the key password |

Create the keystore once with `keytool -genkey -v -keystore release.jks -keyalg RSA -keysize 2048 -validity 10000 -alias release`, outside the repository. **Back it up in a password manager**: losing it means installed users can never be updated. `android/app/build.gradle.kts` reads `android/key.properties` (git-ignored, written by the workflow) and falls back to the debug key when it is absent. Never create, ask for, print or commit the keystore or the passwords; they are the owner's.

## Red flags

| Thought | Reality |
|---|---|
| "I will run `git tag` and push so it is done" | Tag and push publish to the world; the owner runs them. |
| "Tag first, fix the changelog after" | The notes are read from the tagged commit; validate before tagging. |
| "Ship the debug-signed APK as the final release" | It cannot update installs signed later and cannot go to a store. |
| "Build the APK locally and attach it" | The workflow builds from the tag; a local build is not reproducible. |
| "Add the iOS build to the workflow" | Needs the owner's Apple account and signing; out of scope here. |
