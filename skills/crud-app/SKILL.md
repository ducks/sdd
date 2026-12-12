---
name: crud-app
description: Build a small standalone list or CRUD app from a typed TOML definition using the Django/SQLite app factory, then verify auth, ownership, validation, persistence and schema evolution. Use for a new app or an explicitly requested adaptation of this baseline.
---

# CRUD app factory

Turn a small app definition into an ordinary application that the user owns.
The first supported recipe is Django 5.2 + SQLite with server-rendered forms and
private per-user records. The generated app has no SDD, model-provider or
manifest-interpreter dependency at runtime.

## Define the app

Identify the record type, fields, required values and constraints. Read
[the definition contract](references/definition.md); start with
[reading-list.toml](references/reading-list.toml) or
[inventory.toml](references/inventory.toml). This recipe supports one record type,
not relations, shared teams, arbitrary actions, uploads or plugins. Do not quietly
drop unsupported requirements. Choose a different implementation or explicitly
extend the recipe and acceptance checks when the requested app needs more.

Preserve an existing application's stack and behavior unless replacement was
requested. This factory is a useful starting point for new apps, not a reason to
rewrite an established application.

## Generate and adapt

From this skill directory, using Python 3.12+:

```nu
python3 scripts/create.py references/reading-list.toml --output /tmp/my-reading-app
```

The generator validates the definition before writing and refuses an existing
destination. It emits real models, forms, views, templates and an initial
migration. Follow the output's README to provision the local secret, migrate,
create an account interactively and start the app. The checked-in `baseline/`
is the same generated reading-list app.

Adapt generated source directly for behavior beyond the recipe. TOML is the
creation input, not a live control plane. Do not regenerate over handwritten
code. For existing data, use reviewed Django migrations; test an upgrade on a
copy of the old database. Keep explicit form field allowlists and scope every
record read/write to the authenticated owner. Ownership is assigned server-side.

## Verify the result

Read [the verifier contract](verify/README.md). After reviewing the target code,
run its independent checks in a disposable copy:

```nu
python3 verify/run.py --project /tmp/my-reading-app --output /tmp/reading-report.json --allow-exec
```

Without `--allow-exec`, no target code executes and checks are `SKIP`, not success.
The execution flag does not sandbox hostile code or authorize external effects.
Keep reports outside the evaluated project. Extend verification alongside domain
behavior; do not weaken checks to make a broken app pass.

Inspect the app visually at desktop and narrow widths, including empty, populated,
validation-error and deletion-confirmation states. Report what actually ran,
including any skipped review. This local baseline does not establish production
deployment readiness, arbitrary migration safety or database-level enforcement
of form validators. Public deployment and multi-user team policies need their own
explicit implementation and verification.
