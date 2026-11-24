# Rust foundation

A small starting point for Jake's Rust projects. Copy this directory into a new
repository, adapt it, and let the project evolve independently. This is a working
baseline, not a generator or an update subscription.

The example `rust-foundation` CLI reads signed integers from stdin and prints
`count=N total=N`. Blank lines are ignored. Invalid integers, unreadable input or
an overflowing total exit 2 without printing partial results. No network, state,
secrets or database. `src/lib.rs` owns behavior; `src/main.rs` owns the CLI boundary.

## Get started

Unix/Linux is the supported baseline environment. Enter `nix-shell` for pinned
Nixpkgs providing Cargo, Rust, rustfmt, Clippy, Python 3.12+, Git, Make and a linker.
Alternatively provide those tools yourself (Rust 1.88+ for edition 2024). Nix pins
the actual compiler/package set; the minimum Rust version is not a separate CI
compatibility claim. There is no rustup toolchain file to compete with Nix.

```sh
nix-shell
make setup
make check
make build
make demo
printf '3\n-1\n' | target/release/rust-foundation
```

The last command prints `count=2 total=2`. `make help` lists all commands.
`make format` formats source; `make lint` checks rustfmt and Clippy;
`make test` runs Rust unit/CLI/doc tests and Python release safeguards.
`make check` is the complete local gate, also used in CI. Cargo uses the committed
lockfile and offline mode: this project has no third-party crates. After adding
dependencies, fetch them intentionally and revise offline behavior if appropriate;
never drop `--locked` to conceal version drift.

## Demo and benchmark

`data/demo.txt` contains four synthetic signed values, not user data. `make demo`
checks its exact result. `make bench` runs 100,000 fixed values through the release
binary, verifies the result and prints JSON with elapsed time, platform and compiler.
Input generation is excluded; process startup and processing are included. This is
a smoke/performance starting point, not a statistically rigorous regression claim.
It writes no state. Replace the workload with one representative of your project.

## Adaptation

Rename the package and update Cargo.lock, Rust crate imports, CLI test binary name,
scripts, docs, changelog and release probes together. Choose an initial date version
and real notes. `publish = false` prevents accidentally publishing the example;
only remove it when a registry release is deliberately configured. Review MIT
licensing and author/repository metadata for the new project; don't copy identities.

Keep Make as the stable interface, with native Cargo underneath. Add clap/serde,
async runtimes or platform libraries only when needed. A library should replace
binary release probes/artifacts with package and API checks. A TUI should add a
repeatable screenshot capture/inspection workflow; a service should add health,
shutdown, configuration and deployment checks. Consult the parent skill's focused
references. This headless CLI needs no Docker, database, screenshots or monitoring
server. Nix shell.nix is sufficient; a flake is not required.

## Releases and troubleshooting

See [RELEASE.md](RELEASE.md): YYYYMMDD.0.PATCH, human-reviewed notes, local archives,
checksums and a separate approved publication step. CI prepares local artifacts
without write permissions or release credentials; it never tags or publishes.

`make clean` removes only recognized Cargo output under target/. It refuses a
symlink, a custom external CARGO_TARGET_DIR or unexpected files; inspect those
manually. dist/ is retained for review. If formatting fails, run `make format`.
For malformed input, inspect the line number in stderr. Release failure details
are printed to stderr; fix the cause and rerun checks instead of suppressing it.

No cross compilation, Windows support, signing, automatic publication, deployment,
credential setup or guaranteed cross-toolchain binary reproducibility is included.
