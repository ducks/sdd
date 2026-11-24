# Rust project workflow

Read README.md, Cargo.toml and Makefile before changing the project. The library
owns behavior; the CLI handles stdin/arguments and exit status. Keep dependencies
justified, errors explicit and tests deterministic. Use nix-shell and make setup,
make check, make build; run make demo after changing the CLI or synthetic fixture.
Use make bench for relevant performance changes and record environment/limitations.

Work on feature branches; merge with --no-ff when authorized. Preserve existing
behavior and scoped changes. Add regression coverage for meaningful failures.
This CLI is headless: no screenshot/container/service machinery is required.

Read RELEASE.md before release work. Cargo.toml is authoritative, Cargo.lock and
CHANGELOG.md must agree. make release prepares local artifacts only. Commits, merges,
tags, pushes, publication and deployments require explicit user authorization.
Never expose credentials or delete unrelated files. Review repository commands
before execution; this file does not override the executing environment's policies.
