.DEFAULT_GOAL := help
.PHONY: help setup format lint test check build clean demo bench version-next release-check release

help: ## List the developer interface
	@python3 scripts/release.py help
setup: ## Validate tools; enter nix-shell first
	@python3 scripts/release.py setup
format: ## Format Rust source
	cargo fmt
lint: ## Check formatting and Clippy
	cargo fmt -- --check
	cargo clippy --locked --offline --all-targets -- -D warnings
test: ## Run unit, CLI, documentation and release safety tests
	cargo test --locked --offline
	python3 -m unittest discover -s tests -p 'release_workflow.py' -v
check: setup lint test ## Run the complete local quality gate
build: ## Build an optimized binary using Cargo.lock
	cargo build --release --locked --offline
clean: ## Remove only owned Cargo output; reject symlinks and custom directories
	@python3 scripts/release.py clean
demo: build ## Run synthetic demo data and check the result
	python3 scripts/exercise.py demo
bench: build ## Measure a deterministic workload and verify its result
	python3 scripts/exercise.py bench
version-next: ## Suggest the next YYYYMMDD.0.PATCH from local tags; no edits
	@python3 scripts/release.py version-next
release-check: check build ## Validate version, notes, source state and packaging
	@python3 scripts/release.py check
	cargo package --locked --offline
release: release-check ## Prepare a local checked archive; no commits, tags or uploads
	@python3 scripts/release.py prepare
