# Independent CRUD acceptance checks

Requires Python 3.12+ and Django 5.2. SDD's pinned `nix-shell` includes both.
The verifier uses standard-library HTTP clients against a real Django server,
not the target app's own tests or Django's test client. It reads `app.toml` as a
data contract, submits forms, inspects responses and checks the disposable SQLite
database. The verifier does not import the factory or target code into its process.

```nu
python3 skills/crud-app/verify/run.py --project examples/inventory-app --output runs/crud-inventory.json --allow-exec
```

No execution flag: writes `SKIP` for every check, exits 2, does not execute target
code. Reports inside the evaluated project are rejected. With execution enabled,
copies reviewed source into an owned temporary directory, excludes local secrets,
databases and virtualenvs, creates two throwaway accounts, chooses a loopback port,
runs the checks, stops the child server and deletes the copy. Child processes
receive a limited environment and a generated secret. This is isolation for
repeatability, not a sandbox for untrusted code. Never use production secrets or
data as fixtures. A free-port race can cause an explicit startup failure.

| Check | Observation |
| --- | --- |
| startup | Django checks, model/migration agreement, migration application and live server |
| authentication | Anonymous routes/write attempt and invalid login |
| crud | HTTP create/read/update/delete, escaped text, owner injection ignored, GET deletion is harmless |
| validation | Required, text length, enum, integer and date rejection on create and edit, unchanged database |
| ownership | Another account cannot list/search/read/edit/delete records; edit cannot transfer owner |
| csrf | Missing tokens rejected for mutations and logout; proper logout ends session |
| search | Title search and 25-row pagination |
| restart | Full process restart preserves records and authenticated session |
| migration | Native nullable-field migration preserves every preexisting value and owner |
| cleanup | Owned child server stopped and temporary workspace removed |

Exit 0 requires every check `PASS`; execution failures exit 1. Unreached checks
remain `UNKNOWN`. Read the named checks, not just a process exit code. Negative
controls intentionally remove owner scoping and CSRF middleware; each must fail
its corresponding check while startup and cleanup pass. They run through
`make crud-controls` and are included in `make check`.

This contract targets the generated project's route/model layout. A customized
layout needs a reviewed verifier adapter. The nullable-field probe establishes one
additive upgrade path, not arbitrary schema evolution. Form validation does not
claim to reject invalid direct ORM/SQL writes. HTTP checks do not replace visual,
accessibility, concurrency, load, deployment or account-recovery testing.
