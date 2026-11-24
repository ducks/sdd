# Rust foundation: choices and observed sources

Read [the working baseline](../rust/README.md) for bootstrap. This is a snapshot
that a project owns after copying; no synchronization or generator layer is needed.
The older baseline/ directory remains a small fixture for the independent generic
foundation checker. Its arithmetic probes are not an acceptance contract for every
Rust project; the new Rust blueprint has its own CLI and release regression checks.

## Evidence from Jake's projects

Inspected local checkouts, not an assumption that every repository is identical.
No commands in the projects' Makefiles or publishing workflows were executed.
The hashes identify HEAD at inspection; checkout files can include local work.
Earlier detailed observations remain in docs/codebase-foundation-research.md.

| Project / observed HEAD | Relevant convention | Reuse or deliberate difference |
|---|---|---|
| token-manager / 4e1e9a6 | Pinned shell.nix, edition 2024 / minimum Rust 1.88, Cargo.lock, Make quality gate, demo fixture, Python release guard tests; date-version release and checked archives | Closest current starting point. Reuse toolchain/environment/interface and release safety checks; do not copy HTTP, keyring, provider or libsecret dependencies. |
| claux / b40f452 | Make over Cargo, YYYYMMDD.0.PATCH, release branches with --no-ff, annotated v-tags and crates.io; tuishot.toml for TUI snapshots | Preserve date/tag and branch conventions. TUI capture is conditional, not needed by this headless baseline. Do not copy error-suppressed lock updates or automatic publication. |
| llm-mux / f56698b | Cargo, Make, shell.nix plus Rust 1.94.1 toolchain file; same date-version workflow; structured config, tracing and async dependencies | Reuse native tooling. Baseline uses Nix's compiler consistently in CI and local shells rather than adding a second rustup selection. Add config/async libraries only for an actual requirement. |
| replaybook / 20a2810 | Make integrates Rust and specialized host/pages/Harbor checks; date-versioned releases and platform artifacts | Keep project-specific gates under Make. Do not copy VM, website or multi-platform infrastructure into a generic CLI. |
| murmur / d9b682d | Dependency-free Rust core, shell.nix, research-oriented examples/toolkit; no root Makefile in inspected checkout | Evidence that a small dependency-free starting point is useful. No release standard inferred from its experiments. |
| beanledger / 9ba869d | Svelte/pnpm/PostgreSQL, Make check includes E2E, dotted date versions YYYY.MM.DD.X | Not a Rust project. Reuse the principle of one meaningful gate; its database/Compose setup and version spelling are not universal defaults. |
| diffuse-labs-test | Python/uv/Harbor and pinned Nix, deterministic controls and retained validation evidence | Existing research documents the observed revision. Reuse real positive/negative validation and reproducible examples, not its task infrastructure. |

## Application decisions

The baseline has no crates beyond std: a small streaming CLI is enough to exercise
library/CLI boundaries, error propagation, unit/integration/doc tests, synthetic
seed data and a benchmark. Jake's larger tools commonly use clap for commands,
serde/serde_json for structured data, anyhow/thiserror for application/typed errors,
tokio for actual async work, and tracing for diagnostics. These are useful defaults
when the application needs them, not dependencies to install before it does.
Keep a synchronous utility synchronous. Keep Cargo.lock for this executable.

Use shell.nix with pinned Nixpkgs as in token-manager and SDD. It declares the
linker, Python release-check tooling, Make, Git and native Rust tools. A working
flake or different pinned environment in an existing project should be preserved.
The baseline CI intentionally enters the same Nix shell; no independently floating
compiler, unnecessary service or cross-platform matrix is added.

The version is YYYYMMDD.0.PATCH, stored in Cargo.toml with Cargo.lock checked for
agreement. This retains the Rust projects' established date spelling; SemVer is
not imposed. Date versions are syntactically Cargo-compatible but do not promise
SemVer-compatible API evolution. Human-reviewed changelog entries make readiness
locally checkable; some existing projects instead generate GitHub release notes.

Unlike some older Make release recipes, no suppressed Cargo failure and no
publication side effect is copied. make release checks/builds/packages and prepares
a verified local archive. The established release branch/no-ff/tag/push flow is
explicitly documented as a separately authorized publication operation. There is
no registry identity or remote to safely configure in a reusable example, so
publish=false is intentional. Configure real publication for the resulting project.

A library needs package/API checks and probably no host executable archive; a
service needs configuration, health, graceful shutdown and deployment/rollback
checks. A TUI needs a repeatable screenshot/visual review workflow. Reuse the parent
skill's references and specialized monitoring/worker skills when applicable.
Do not introduce these capabilities into an application merely because the blueprint
mentions them. Customize release probes along with application behavior.
