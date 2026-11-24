# Rust blueprint implementation and validation

Implemented on feature/rust-foundation-baseline. The standalone starting point is
skills/codebase-foundation/rust/. See its README, RELEASE.md and the parent skill's
references/rust.md for adaptation and source decisions. Existing skill baselines
and verifiers were preserved.

## Implemented

- Working dependency-free Rust 2024 CLI/library with checked streaming arithmetic,
  explicit error exits, unit/CLI/documentation tests and deterministic synthetic data.
- Root Make interface: help, setup, format, lint, test, check, build, clean,
  release-check and release; plus demo, bench and version-next.
- Hash-pinned shell.nix with the compiler, Cargo, formatting/static analysis,
  Python release tooling, Git, Make and a linker. The copied CI uses that same shell
  and Make targets, with read-only GitHub permissions and no release credentials.
- Cargo/lockfile date versions YYYYMMDD.0.PATCH, reviewed changelog, release readiness,
  package build verification, host archive, source/platform manifest and checksums.
  Local preparation never commits, tags, pushes or publishes. Registry publishing
  is disabled until the adapted project deliberately configures it.
- README, architecture/configuration/troubleshooting guidance, AGENTS.md, release
  recovery instructions and conditional guidance for libraries, TUIs and services.
- Skill/index routing, root formatting/lint integration, and a new standalone
  checkout test in make check / existing CI. No extra dependency or container stack.

The baseline is a starting snapshot. Projects can diverge; no synchronization,
blueprint upgrade mechanism or scaffolding runtime is introduced. The older small
baseline/ remains the independent generic verifier's fixture.

## Commands actually executed

From the SDD root:

```sh
nix-shell --run 'make check && make build'
nix-shell skills/codebase-foundation/rust/shell.nix --pure --run 'make verify-rust-foundation'
```

Formatting and Ruff checks also ran in SDD's Nix environment. The disposable
checkout test initializes and commits only a temporary fixture, clones it, and runs:

```sh
make help setup check build demo bench release
make release-check
make clean
```

It also checks version-next against same-day local tags, exact archive membership,
manifest source identity, SHA256SUMS and repeatable archive bytes. Command/exit-code
and output evidence is written locally to runs/rust-foundation.json. Temporary
fixture commits/tags are not changes to SDD or any user project.

## Observed outcomes

PASS: SDD's 27 discovered Python tests; existing worker baseline and adapted worker
runtime checks; worker negative controls; source distribution build. Deliberately
broken fixtures print FAIL inside negative controls, which passed by detecting them.
Monitoring Docker runtime checks were not rerun: this change does not modify them.

PASS: the copied Rust baseline's three unit tests, three CLI integration tests and
one doc test; five Python release safeguards; rustfmt; all-target Clippy with
warnings denied; optimized build; exact demo and benchmark results; Cargo package
build verification; local archive preparation; checksum and reproducibility checks.
The clean-checkout workflow passed both in SDD's environment and in the blueprint's
own pure Nix environment.

Expected failure controls passed: an inserted failing test fails make test and
make check; manifest/lock mismatch, changelog version mismatch and an existing
version tag reject release readiness. Separate release safeguards cover dirty or
unidentified source, unsafe cleanup, and failed release checks preventing the
prepare step. A nested-Make output parsing issue in the new test was found and
fixed before the final passing run; no production behavior was weakened.

## Limits

Local Linux host validation only; GitHub Actions has not run for this branch.
No publication, signing, cross-platform artifacts or deployment was attempted.
The benchmark measures one correct deterministic workload, not a statistical
performance guarantee. The actual application/release probes must be adapted with
project behavior. Date versions do not imply API compatibility. Nix pins the tested
toolchain; the manifest's minimum Rust version was not separately tested.
