---
name: project-architecture
description: Use when starting any task in this template-based project and you need to know where code lives or how a feature is built, when asked "how is this project organized", when about to read or copy from lib/features/examples, or after the example screens were deleted and you need a reference for how a list, detail, form or screen-local bloc is written here.
compatibility: Requires python3 >= 3.9 (standard library only) for the path checker.
metadata:
  version: "1.0"
  scope: project
---

# project-architecture

The map of the project and the reference patterns. It is written to **survive the deletion of `lib/features/examples`**: nothing it teaches depends on a file that is meant to be removed. Layer rules and DI details live in **flutter-clean-architecture**; this skill says where things are and how the pieces are shaped. The golden rules are in `CLAUDE.md`.

## The map

```text
lib/
  main.dart               bootstrap: config, DI, Sentry (optional), router, runApp
  app/                    App widget (theme, pt-BR, blocs) and navigation/ (routes, router, redirect)
  core/                   shared, feature-agnostic code
    bloc/                 event transformers (restartable, debounce, droppable)
    config/ constants/    EnvConfig · strings, assets, storage keys
    di/                   injection_container.dart: GetIt, the composition root
    error/ usecase/       AppException, Failure, Result · UseCase, NoParams
    logging/ monitoring/  AppLogger · optional Sentry
    network/ storage/     ApiClient · prefs/ and secure/ adapters
    session/              SessionBloc and SessionPort (who is signed in)
    theme/                tokens, colours (light/dark), typography, theme mode
    utils/ widgets/       validators, formatters · the design-system widgets
  features/<feature>/
    domain/               entities, repository interface, usecases   (pure Dart)
    data/                 repository implementation, models, fromJson/toJson
    application/          Blocs: events in, states out
    presentation/         pages, widgets, <feature>_strings.dart
    <feature>_feature.dart  register<Feature>Feature(GetIt sl)
test/                     mirrors lib/
assets/                   images/ vectors/ audios/ fonts/
```

Permanent features: `auth` (splash, sign in, sign up), `home` (shell with bottom navigation), `settings`. `examples` is disposable.

```mermaid
flowchart TD
    Page[Page] -->|event| Bloc
    Bloc -->|params| Usecase
    Usecase -->|calls| Repo["Repository (interface)"]
    Repo -.->|implemented by| Data["data/ implementation"]
    Usecase -->|"Result"| Bloc
    Bloc -->|state| Page
```

## The reference slice is `auth`, not `examples`

`lib/features/auth` is permanent and contains every layer. When building a feature, open the matching file and mirror it:

| You are writing | Mirror |
|---|---|
| Entity | `lib/features/auth/domain/entities/user.dart` |
| Repository interface | `lib/features/auth/domain/repositories/auth_repository.dart` |
| Usecase (params, validation, `Result`, never throws) | `lib/features/auth/domain/usecases/sign_in.dart` |
| Fake repository (no backend) | `lib/features/auth/data/fake_auth_repository.dart` |
| Model with hand-written JSON | `lib/features/auth/data/user_model.dart` |
| Bloc, event, state (form) | `lib/features/auth/application/sign_in/` |
| Page that reads a Bloc, shows errors | `lib/features/auth/presentation/pages/sign_in_page.dart` |
| Strings file | `lib/features/auth/presentation/auth_strings.dart` |
| DI registration | `lib/features/auth/auth_feature.dart` |
| Route with `BlocProvider` | the sign-in `GoRoute` in `lib/app/navigation/app_router.dart` |
| Tests per layer | `test/features/auth/` |

Shapes that are not a form (a **list**, a **detail by id**, a **screen-local UI bloc**) are in [references/patterns.md](references/patterns.md), written out in full there so they stay available when `examples` is gone.

## Examples: use and removal

- `lib/features/examples` and `test/features/examples` are demos on fake data. They may exist or be gone; **never depend on them** and never copy a file from there into a real feature without adapting it to the patterns above.
- When they are present, the design-system catalogue pages show how each `core/widgets` component looks; the widget files themselves (`lib/core/widgets/app_*.dart`) are the source of truth either way.
- When they are gone, `lib/core/widgets/`, `lib/core/theme/` and `references/patterns.md` still cover everything. Removal is done by **new-app-bootstrap**; do not restore the folder to "look something up".

## Where to look next

| Need | Skill |
|---|---|
| Layer rules, DI, cross-feature ports | flutter-clean-architecture |
| A whole new feature, generated | new-feature-scaffold |
| Bloc, events, states | flutter-bloc-state |
| Strings, colours, spacing, assets | flutter-ui-constants |
| Usecase, `Result`, models | dart-result-and-models |
| Tests | flutter-testing-conventions |

## Check the map

`python3 .claude/skills/project-architecture/scripts/check_paths.py` fails when a `lib/` or `test/` path named in this skill no longer exists (paths under `lib/features/examples` are exempt). Run it after moving or renaming a file the skill mentions.
