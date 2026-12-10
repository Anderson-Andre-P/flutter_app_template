## What and why

One or two sentences: what does this change do, and why? Link any issue.

Closes #

## Type of change

- [ ] Feature
- [ ] Bug fix
- [ ] Refactor (no behaviour change)
- [ ] Docs or chore

## Verification

CI enforces all of these; confirm you ran them locally:

- [ ] `bash scripts/analyze.sh` is clean
- [ ] `bash scripts/test.sh` is green
- [ ] `python3 .claude/skills/check-layers/scripts/check_layers.py` reports nothing new
- [ ] `python3 .claude/skills/audit-golden-rules/scripts/audit_rules.py` reports nothing new

## Project checklist

- [ ] New screens and widgets work in both themes (light and dark)
- [ ] No literals in widgets: strings, colours, spacing and assets come from their constants and tokens
- [ ] No new dependency without the maintainer's approval
- [ ] Tests added or updated for this change
- [ ] Commits are small and atomic, with `type(scope): message` in English and no co-author trailer
- [ ] `CHANGELOG.md` is updated only if this PR is a release
