# CRUD app factory execution evidence

Local verification on 2026-11-27, branch `feat/crud-app-factory`.
Python 3.12.14 and Django 5.2.17 from the repository's pinned Nix environment.

The recipe takes typed TOML and emits standalone Django source. Reading Room uses
text, optional text, choice, optional date and notes fields. Workshop Stock uses
an item name, bounded integer quantity, location choice and optional reorder
threshold. The same independent verifier exercises both generated applications.
No runtime SDD import, manifest loading, agent service or model provider is needed.

## Recorded results

- `nix-shell --run 'make setup check build'`: successful setup, 33 repository tests,
  worker runtime checks/negative controls, both CRUD apps, CRUD negative controls,
  and portable source build. Factory tests compare both checked-in apps with fresh
  generation, reject unsupported definitions and overwrites, exercise audit-only
  execution, and exclude app secrets/databases from the source bundle.
- Reading-list app: all 10 named acceptance checks PASS. Seven invalid field
  values rejected on both create and edit; existing records unchanged.
- Inventory app: all 10 named acceptance checks PASS. Ten invalid field values
  rejected on both create and edit, including out-of-range integers.
- Both apps retained records and login sessions across server process restart.
  A native nullable-field migration preserved every existing value and owner.
- Broken owner scoping was detected by `ownership`; removing CSRF middleware was
  detected by `csrf`. Startup and cleanup passed in both controls. These expected
  failures demonstrate detection, not application acceptance.
- Skill metadata validation passed. New factory/verifier/control Python passes
  Ruff's configured checks; repository-wide syntax/foundation checks also pass.
- Installed the hashed standalone requirements in a fresh virtual environment;
  all 10 inventory checks passed there as well, independently of the Nix shell.

Reports are generated locally in ignored `runs/crud-baseline.json`,
`runs/crud-inventory.json` and `runs/crud-controls/`. Do not treat the prose above
as a substitute for rerunning the checks against later changes.

## Browser review

Used a separate headless Chromium profile and disposable app/database copies.
Exercised real login, empty list, new-record form, invalid form submission,
successful creation, detail view, populated list and deletion confirmation for
both apps. Screenshots cover desktop (1280 px) and narrow (390 px) layouts, with
no detected horizontal overflow. Reviewed screenshots for readable labels,
visible validation errors and usable actions. Screenshots are local artifacts in
ignored `runs/crud-visual/{reading,inventory}/`; no user data or credentials were
captured. The connected browser tool was unavailable due to a profile conflict;
the isolated browser avoided disturbing that profile.

## Limits

One collection per app, private per-account ownership, local SQLite storage and
Django's development server. No relationships, shared workspaces, dynamic plugin
loading, account recovery, concurrency/load testing or public deployment claim.
Only the additive migration described above was exercised; arbitrary upgrades
need their own existing-data fixtures. Browser review is not an accessibility
audit. Docker monitoring checks were not rerun for this change. Release/tag/push
steps were not performed.
