---
name: changelog-and-versioning
description: Use when preparing a release or a build for testers or the stores, when bumping the version in pubspec.yaml, when asked what version comes next, when writing or updating CHANGELOG.md, or when deciding whether a change is a major, minor or patch.
compatibility: Requires python3 >= 3.9 and git. Reads commit subjects in the type(scope) format of git-commit-conventions.
metadata:
  version: "1.0"
  scope: project
---

# changelog-and-versioning

One version, one changelog, one release commit. The version lives only in `pubspec.yaml` (`version: MAJOR.MINOR.PATCH+BUILD`); Flutter copies it to Android (`versionName`, `versionCode`) and iOS (`CFBundleShortVersionString`, `CFBundleVersion`), and the app reads it at runtime through `package_info_plus` (settings screen). Never edit the native files for it.

## Which number

| Part | Bump when | Example |
|---|---|---|
| `MAJOR` | A change users or stored data cannot absorb silently: a removed feature, a redesign, a local-data migration that cannot be undone, a dropped OS version | `1.4.2` → `2.0.0` |
| `MINOR` | A new user-visible feature, backward compatible | `1.4.2` → `1.5.0` |
| `PATCH` | A fix, a performance improvement, a text correction | `1.4.2` → `1.4.3` |
| `+BUILD` | **Every** build sent to a store or a tester; an integer that only grows and is never reused | `1.4.3+27` → `1.4.3+28` |

- `0.y.z` while the app is not public: a breaking change bumps `MINOR`, everything else `PATCH`. **`1.0.0` is the first public store release** and is the owner's call.
- A version resets lower parts (`1.5.0` after `1.4.9`) but **never** resets `+BUILD`: Play Console and App Store Connect reject a build number they already saw.
- Re-submitting the same version after a store rejection raises only `+BUILD`.

## From commits to the bump

Commit types (git-commit-conventions) decide the suggestion:

| Commits since the last release | Bump |
|---|---|
| any with a `BREAKING CHANGE:` line in the body | `MAJOR` (`MINOR` while `0.y.z`) |
| any `feat` | `MINOR` |
| only `fix`, `perf` | `PATCH` |
| only `docs`, `chore`, `test`, `refactor`, `build` | no release |

Run `python3 .claude/skills/changelog-and-versioning/scripts/suggest_release.py` for the suggestion and a draft of the entries. It is a suggestion: the owner confirms the number. Mark a breaking change with a `BREAKING CHANGE: <what and why>` line in the commit body (`check_commit_msg.py` does not accept `!` in the subject).

## CHANGELOG.md

[Keep a Changelog](https://keepachangelog.com) format, newest first, written **for the people who use the app**, not as a copy of commit subjects.

```markdown
## [Unreleased]

## [1.5.0] - 2026-12-09

### Added
- Dark mode follows the system setting.

### Fixed
- Sign in no longer shows the previous error after a retry.
```

- Sections, in this order, only when non-empty: `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`.
- One line per user-visible change, past tense, no scope prefix, no commit hash. Group several commits of one feature into one line. Leave out `docs`, `chore`, `test`, `refactor` and `build` unless they changed behaviour.
- Date is the release date, `YYYY-MM-DD`. English, as every doc (CLAUDE.md rule 8).
- Entries are written **at release time** from `suggest_release.py`, so feature commits stay small and never touch `CHANGELOG.md`. Items that must not be forgotten wait under `## [Unreleased]`.

## Release procedure

1. Confirm the work is committed and `python3 .claude/skills/git-commit-conventions/scripts/verify_before_commit.py` passes.
2. Run `suggest_release.py`; agree the number with the owner.
3. Edit `CHANGELOG.md`: move `[Unreleased]` items under the new `## [x.y.z] - date`, add the drafted entries (rewritten for users), leave an empty `[Unreleased]`.
4. Edit `pubspec.yaml`: `version: x.y.z+BUILD` (BUILD = last sent + 1).
5. One commit with exactly those two files: `chore(release): x.y.z`.
6. **Hand the tag to the owner**: validate with `github-release` (`check_release.py`), which prints the `git tag` and push commands; they are the owner's (localOnly) and the push publishes the Release. Tags are `v` + the version without the build number.
7. Never run `flutter build` yourself; the owner builds and uploads.

## Red flags

| Thought | Reality |
|---|---|
| "I will bump the build number only when it is sent" | Bump it in the release commit; a reused number is rejected by the store. |
| "Put every commit subject in the changelog" | It is for users; summarise per feature. |
| "Edit `versionName` in Gradle" | It comes from `pubspec.yaml`; two sources drift. |
| "A big refactor is a major" | Major is about what users and their data experience. |
| "Tag and push it for them" | Tags and pushes are the owner's. |
| "Add the changelog line inside each feature commit" | One release commit writes the entries; features stay small. |
