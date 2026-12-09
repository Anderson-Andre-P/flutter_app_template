---
name: app-package-name
description: Use when starting a new app from this template, before anything else is changed, or whenever an Android applicationId, iOS bundle identifier or Dart package name must be chosen, proposed or reviewed — including when the owner has no company or domain yet, or an id contains a personal name, a username or `com.example`.
compatibility: Requires python3 >= 3.9 and git. Feeds new-app-bootstrap.
metadata:
  version: "1.0"
  scope: project
---

# app-package-name

**The first action on a new app is choosing its application id.** Do it before
the rename, the examples removal or any feature. The id is permanent once the
app is in a store; a wrong one means publishing a different app.

## Without a company or domain

An id is normally a reversed domain you own (`com.acme.agendapet`). Without
one, do **not** borrow a personal name, a GitHub user or `com.example`. Use
the **brand form**:

```text
app.<appname>        app.agendapet     (default)
```

- It names the product, not a person, so it stays correct after a company is
  registered: keep it, the store never needs it to match the company.
- `<appname>` is the display name, lowercase, letters and digits only
  (`Agenda Pet` → `agendapet`). Short, no hyphens, no underscores.
- A short generic brand collides: ids are first-come in each store, so make
  the brand distinctive (a coined or compound word, not `agenda`, `notes`,
  `fitness`) and offer a differentiated variant (`app.agendapet`,
  `app.agendapetapp`, `app.meuagendapet`) when the plain one is taken.
- Offer 2–3 candidates with the default first, and let the owner pick. If the
  owner later owns a domain *before* the first store release, `com.<domain>.<app>`
  is allowed; after the first release the id never changes.

## Never in an id

| Do not use | Why |
|---|---|
| The owner's name, nickname, GitHub user, e-mail part, machine username | Not professional, public in the store, permanent |
| `com.example.*`, `example`, `test`, `demo`, `template`, `sample`, `app_template` | Play Console rejects `com.example`; the rest looks unfinished |
| Hyphens, underscores, uppercase, a segment starting with a digit, a Java/Kotlin keyword (`new`, `class`, `package`…) | Breaks Android, iOS or Kotlin |
| A domain the owner does not control (`com.google.…`, `com.<competitor>`) | Impersonation; the store may take the app down |
| An environment suffix (`.dev`, `.prod`) | This template has no flavors |

Shape: 2–3 lowercase segments of `[a-z][a-z0-9]*`, ≤ 40 characters in total.

## Procedure

1. Ask the display name; propose the candidate ids (brand form first).
2. Validate the chosen id:
   `python3 .claude/skills/app-package-name/scripts/check_app_id.py app.agendapet`
   Exit 0 = acceptable; exit 1 prints each problem. It also compares the id
   with `git config user.name`, the `user.email` local part and `$USER`.
   It does not check store availability: ids are first-come, so tell the owner
   the id is only secured when the app is created in Play Console and App
   Store Connect, and that a taken id means choosing another then.
3. Hand the validated id and the display name to **new-app-bootstrap**
   (`rename --name … --app-id …`); the Dart package is derived from the name
   there (`agenda_pet`, also free of personal references).
4. Confirm with the owner before `--apply`: it is the one choice that cannot
   be undone after publication.

## Red flags

| Thought | Reality |
|---|---|
| "Use `com.<owner>.<app>` for now, change it later" | Later is after the first release; it cannot change. |
| "Keep `com.example` until there is a company" | The store refuses it; the rename would have to happen anyway. |
| "The owner did not answer, I will pick one" | Propose, then wait: the id is theirs. |
| "`app.<name>` needs a domain" | It does not; no registry checks the id, only first-come in each store. |
