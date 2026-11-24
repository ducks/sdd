"""Local release safeguards; no credentials, remote calls or real releases."""

import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("release_helper", ROOT / "scripts/release.py")
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class ReleaseTests(unittest.TestCase):
    def test_version_metadata_matches_lock(self):
        with patch.object(helper, "ROOT", ROOT):
            name, version, kind = helper.metadata()
        self.assertEqual(name, "rust-foundation")
        self.assertEqual(kind, "rust")
        self.assertRegex(version, r"^[0-9]{8}\.0\.[0-9]+$")

    def test_archive_is_repeatable_and_validated(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = Path(directory) / "a.tar.gz", Path(directory) / "b.tar.gz"
            members = [("README.md", b"docs", 0o644), ("tool", b"binary", 0o755)]
            self.assertEqual(helper.archive(a, members), helper.archive(b, list(reversed(members))))

    def test_cleanup_refuses_symlinks_unknown_files_and_external_targets(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            outside = Path(directory) / "outside"
            project.mkdir()
            outside.mkdir()
            (outside / "keep").write_text("valuable")
            (project / "Cargo.toml").write_text("fixture")
            target = project / "target"
            with patch.object(helper, "ROOT", project):
                target.symlink_to(outside, target_is_directory=True)
                with self.assertRaisesRegex(AssertionError, "symlink"):
                    helper.safe_directory("target")
                target.unlink()
                target.mkdir()
                (target / "source.rs").write_text("preserve")
                with patch.object(helper.sys, "argv", ["release.py", "clean"]):
                    with self.assertRaisesRegex(AssertionError, "unknown files"):
                        helper.main()
                    (target / "source.rs").unlink()
                    with patch.dict(os.environ, {"CARGO_TARGET_DIR": str(outside)}):
                        with self.assertRaisesRegex(AssertionError, "custom CARGO_TARGET_DIR"):
                            helper.main()
            self.assertEqual((outside / "keep").read_text(), "valuable")

    def test_missing_source_identity_and_dirty_tree_fail(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(helper, "ROOT", Path(directory)),
        ):
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaisesRegex(AssertionError, "RELEASE_SOURCE_ID"):
                    helper.tree_state()
                (Path(directory) / ".git").mkdir()
                with patch.object(helper, "command", return_value=" M src/lib.rs"):
                    with self.assertRaisesRegex(AssertionError, "dirty"):
                        helper.tree_state()

    def test_failed_release_check_prevents_archive_preparation(self):
        # Exercise the actual Make dependency graph with controlled executables.
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "Makefile").write_text((ROOT / "Makefile").read_text())
            tools = project / "tools"
            tools.mkdir()
            for name in ("cargo", "python3"):
                command = tools / name
                if name == "cargo":
                    body = "exit 0"
                else:
                    body = 'case "$2" in check) exit 19;; prepare) touch published;; esac; exit 0'
                command.write_text("#!/bin/sh\n" + body + "\n")
                command.chmod(0o755)
            env = {
                k: v
                for k, v in os.environ.items()
                if k not in ("MAKEFLAGS", "MFLAGS", "MAKEOVERRIDES")
            }
            env["PATH"] = str(tools) + os.pathsep + env["PATH"]
            result = subprocess.run(
                ["make", "release"], cwd=project, env=env, capture_output=True, timeout=10
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((project / "published").exists())


if __name__ == "__main__":
    unittest.main()
