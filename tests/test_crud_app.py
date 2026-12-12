"""Factory boundary and reproducibility checks; live behavior lives in the independent verifier."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import tarfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/crud-app"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


factory = load("crud_factory", SKILL / "scripts/create.py")
checker = load("crud_checker", SKILL / "verify/run.py")


class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.spec = tomllib.loads((SKILL / "references/reading-list.toml").read_text())

    def test_rejects_unsupported_or_ambiguous_definitions(self):
        for field in (
            {"name": "owner"}, {"name": "save"}, {"name": "clean_fields"}, {"name": "class"},
            {"name": "title__contains"}, {"name": "x; import os"},
            {"type": "relationship"}, {"required": "false"},
            {"max_length": 0}, {"max_length": True}, {"min": 0},
        ):
            with self.subTest(field=field):
                spec = copy.deepcopy(self.spec)
                spec["fields"][0].update(field)
                with self.assertRaises(ValueError):
                    factory.validate(spec)
        for mutation in (
            lambda s: s.update(drivers={"unknown": "plugin"}),
            lambda s: s.update(version=True),
            lambda s: s["fields"].append(s["fields"][0]),
            lambda s: s["fields"][2].update(choices=["same", "same"]),
            lambda s: s["fields"].append({"name": "qty", "label": "Quantity", "type": "integer", "min": 10, "max": 1}),
        ):
            spec = copy.deepcopy(self.spec)
            mutation(spec)
            with self.assertRaises(ValueError):
                factory.validate(spec)

    def test_generated_examples_match_factory_and_are_standalone(self):
        for definition, reference in (("reading-list.toml", SKILL / "baseline"), ("inventory.toml", ROOT / "examples/inventory-app")):
            with self.subTest(definition=definition), tempfile.TemporaryDirectory() as directory:
                output = factory.generate(SKILL / "references" / definition, Path(directory) / "app")
                generated = {str(p.relative_to(output)): p.read_bytes() for p in output.rglob("*") if p.is_file()}
                existing = {str(p.relative_to(reference)): p.read_bytes() for p in reference.rglob("*") if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith(".pyc")}
                self.assertEqual(generated, existing)
                for path, content in generated.items():
                    if path.endswith(".py"):
                        compile(content, path, "exec")
                        self.assertNotIn(b"tomllib", content)
                        self.assertNotIn(b"crud-app", content)

    def test_refuses_overwrite_and_invalid_spec_leaves_no_app(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "app"
            output.mkdir()
            marker = output / "handwritten.txt"
            marker.write_text("keep my edits")
            with self.assertRaises(ValueError):
                factory.generate(SKILL / "references/reading-list.toml", output)
            self.assertEqual(marker.read_text(), "keep my edits")
            bad = Path(directory) / "bad.toml"
            bad.write_text('version = 99\n')
            with self.assertRaises(ValueError):
                factory.generate(bad, Path(directory) / "absent")
            self.assertFalse((Path(directory) / "absent").exists())

    def test_labels_are_literal_not_template_instructions(self):
        self.assertEqual(factory.escape("{{ user }}<b>"), "&#123;&#123; user &#125;&#125;&lt;b&gt;")

    def test_source_bundle_excludes_local_app_secrets_and_databases(self):
        release = load("crud_release_check", ROOT / "skills/codebase-foundation/baseline/scripts/release.py")
        with tempfile.TemporaryDirectory() as directory:
            release.ROOT = Path(directory)
            app = release.ROOT / "examples/app"
            app.mkdir(parents=True)
            for name in (".secret-key", ".env", "app.sqlite", "app.sqlite-wal", "models.py"):
                (app / name).write_text("fixture")
            release.source_build()
            with tarfile.open(release.ROOT / "dist/sdd-source.tar.gz") as bundle:
                self.assertEqual(bundle.getnames(), ["examples/app/models.py"])

    def test_audit_never_executes_target_and_reports_no_success(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "app"
            project.mkdir()
            (project / "manage.py").write_text("raise RuntimeError('must not execute')")
            output = Path(directory) / "report.json"
            self.assertEqual(checker.Verification(project, output).run(), 2)
            self.assertEqual({r["status"] for r in json.loads(output.read_text())["checks"].values()}, {"SKIP"})
            with self.assertRaises(ValueError):
                checker.Verification(project, project / "report.json")


if __name__ == "__main__":
    unittest.main()
