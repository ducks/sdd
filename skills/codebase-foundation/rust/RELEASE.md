# Releases

Cargo.toml owns the version; Cargo.lock must agree. Use Jake's date version
YYYYMMDD.0.PATCH (Cargo-compatible CalVer). `make version-next` suggests the next
same-day patch from local v-tags without modifying files. Fetch tags intentionally
before selecting a real release; a local suggestion does not know remote history.
Write actual changes under Unreleased; when preparing a release, select the version,
update manifest and root lock entry, and move the relevant notes into a matching
CHANGELOG.md section. Never fabricate notes or bump dependency versions by regex.
Tags are annotated vVERSION on the exact reviewed source commit.

```sh
make check
make release-check
make release
```

release-check repeats the quality gate, builds the optimized binary, checks version,
calendar date, lockfile, changelog, required docs, source identity, existing tag and
actual binary behavior, then runs cargo package --locked --offline (including Cargo's
package build verification). A clean committed tree is required. A matching tag
already present blocks preparation; inspect it instead of moving it. The example
is private (`publish = false`), so registry credentials are NOT APPLICABLE.

make release prepares a local dist/rust-foundation-VERSION.tar.gz and SHA256SUMS,
verifies archive contents/modes and records source commit, dirty state and compiler
in manifest.json. The archive contains the host executable, README, license and
changelog. It is host-specific, not a portable static binary; record target/platform
when distributing it. Identical member bytes produce deterministic archives, but
cross-build reproducibility is not claimed.

For a deliberately reviewed uncommitted preview, RELEASE_ALLOW_DIRTY=1 allows the
metadata helper's dirty-tree check, but Cargo packaging still rejects dirty files;
use a clean disposable committed copy for the complete workflow. An exported copy
without its own .git needs an explicit RELEASE_SOURCE_ID for the reviewed snapshot.
Neither override proves provenance or authorizes publication.

## Publication boundary

No target commits, merges, tags, pushes, creates GitHub Releases or publishes crates.
Those require separate explicit approval. After approval, use the established
release/vVERSION branch and --no-ff main merge convention if appropriate, re-run
release checks on the reviewed commit, create the annotated vVERSION tag, then push
and attach verified artifacts/checksums to a GitHub Release. Inspect remote tag and
release state first. Do not attach a dirty preview. Add crates.io only when relevant:
configure package identity and contents, review cargo publish --dry-run, check
credentials safely, and publish from that exact tagged source. No credentials belong
in Make, logs, source or command arguments.

## Failure and recovery

Tests, formatting, metadata or package failures stop Make before archive preparation.
Fix and rerun; never ignore the exit status. Archive replacement is atomic; a failed
checksum write requires rerunning and verifying both files before distribution.
Existing tags must be investigated and never automatically overwritten. If a remote
release partially succeeds, compare source and checksums and complete only missing
assets after approval; do not replace a release with different bytes. A published
crate cannot be overwritten or simply withdrawn: yanking and publishing a fixed
version have different effects. Restore this CLI with a previously verified binary;
a Git tag change is not a deployment rollback. Services need their own data/migration
compatibility and deployment recovery plan.
