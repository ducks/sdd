"""Exercise the Rust blueprint as a standalone checkout, never the source tree."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "skills/codebase-foundation/rust"


class RustFoundationTests(unittest.TestCase):
    def test_clean_checkout_workflow_and_negative_controls(self):
        env = {
            k: v
            for k, v in os.environ.items()
            if k
            not in (
                "MAKEFLAGS",
                "MFLAGS",
                "MAKEOVERRIDES",
                "CARGO_TARGET_DIR",
                "RELEASE_ALLOW_DIRTY",
                "RELEASE_SOURCE_ID",
                "GIT_DIR",
                "GIT_WORK_TREE",
            )
        }
        evidence = []
        with tempfile.TemporaryDirectory(prefix="sdd-rust-blueprint-") as directory:
            source = Path(directory) / "source"
            project = Path(directory) / "checkout"
            shutil.copytree(
                BASELINE, source, ignore=shutil.ignore_patterns("target", "dist", "__pycache__")
            )

            def run(cwd, *args, success=True):
                result = subprocess.run(
                    args, cwd=cwd, env=env, capture_output=True, text=True, timeout=180
                )
                evidence.append(
                    {
                        "command": list(args),
                        "exit_code": result.returncode,
                        "expected": "PASS" if success else "FAIL",
                        "output": result.stdout + result.stderr,
                    }
                )
                if success:
                    self.assertEqual(result.returncode, 0, evidence[-1])
                else:
                    self.assertNotEqual(result.returncode, 0, evidence[-1])
                return result

            run(source, "git", "init", "-b", "main")
            run(source, "git", "config", "user.name", "SDD fixture")
            run(source, "git", "config", "user.email", "fixture@example.invalid")
            run(source, "git", "add", ".")
            run(
                source,
                "git",
                "-c",
                "core.hooksPath=/dev/null",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-m",
                "Test snapshot",
            )
            run(source, "git", "clone", "--no-hardlinks", str(source), str(project))
            run(project, "make", "help", "setup", "check", "build", "demo", "bench", "release")
            self.assertEqual(run(project, "git", "status", "--porcelain").stdout, "")
            archive = project / "dist/rust-foundation-20261122.0.0.tar.gz"
            with tarfile.open(archive) as bundle:
                self.assertEqual(
                    set(bundle.getnames()),
                    {"rust-foundation", "README.md", "LICENSE", "CHANGELOG.md", "manifest.json"},
                )
                manifest = json.load(bundle.extractfile("manifest.json"))
            self.assertFalse(manifest["dirty_preview"])
            self.assertEqual(
                manifest["source"], run(project, "git", "rev-parse", "HEAD").stdout.strip()
            )
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            self.assertEqual((project / "dist/SHA256SUMS").read_text().split()[0], digest)
            run(project, "python3", "scripts/release.py", "prepare")
            self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), digest)
            run(project, "git", "tag", "v20261122.0.0")
            run(project, "python3", "scripts/release.py", "check", success=False)
            run(project, "git", "tag", "-d", "v20261122.0.0")
            suggestion = (
                run(project, "make", "--no-print-directory", "version-next")
                .stdout.strip()
                .splitlines()[-1]
            )
            self.assertRegex(suggestion, r"^[0-9]{8}\.0\.0$")
            prefix = suggestion.rsplit(".", 1)[0]
            run(project, "git", "tag", "v" + prefix + ".3")
            next_version = (
                run(project, "make", "--no-print-directory", "version-next")
                .stdout.strip()
                .splitlines()[-1]
            )
            self.assertEqual(next_version, prefix + ".4")
            run(project, "git", "tag", "-d", "v" + prefix + ".3")
            # A deliberately failing test must fail both public gates.
            bad = project / "tests/regression.rs"
            bad.write_text('#[test]\nfn regression() { panic!("negative control"); }\n')
            run(project, "make", "test", success=False)
            run(project, "make", "check", success=False)
            bad.unlink()
            # A clean working tree cannot hide manifest/lock drift.
            lock = project / "Cargo.lock"
            original = lock.read_text()
            lock.write_text(
                original.replace('version = "20261122.0.0"', 'version = "20261122.0.1"')
            )
            run(project, "python3", "scripts/release.py", "check", success=False)
            lock.write_text(original)
            changelog = project / "CHANGELOG.md"
            original = changelog.read_text()
            changelog.write_text(original.replace("## 20261122.0.0", "## 20261122.0.1"))
            run(project, "python3", "scripts/release.py", "check", success=False)
            changelog.write_text(original)
            run(project, "make", "release-check")
            run(project, "make", "clean")
            self.assertFalse((project / "target").exists())
            self.assertTrue((project / "data/demo.txt").exists())
            (ROOT / "runs").mkdir(exist_ok=True)
            (ROOT / "runs/rust-foundation.json").write_text(json.dumps(evidence, indent=2) + "\n")


if __name__ == "__main__":
    unittest.main()
