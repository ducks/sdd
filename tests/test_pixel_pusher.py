"""Observable data/export guarantees; creative behavior is evaluated separately."""

import copy
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/pixel-pusher"
SPEC = SKILL / "examples/relay/brand.toml"
spec = importlib.util.spec_from_file_location("pixel_brand", SKILL / "scripts/brand.py")
brand = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brand)


class PixelPusherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / "project"
        shutil.copytree(SPEC.parent, self.project)
        self.source = self.project / "brand.toml"
        self.output = self.root / "review"

    def replace(self, before, after):
        source = self.source.read_text()
        self.assertIn(before, source)
        self.source.write_text(source.replace(before, after))

    def mutate(self, change):
        data = copy.deepcopy(brand.load(self.source)[0])
        change(data)
        with patch.object(brand.tomllib, "loads", return_value=data):
            with self.assertRaises((ValueError, TypeError)):
                brand.load(self.source)

    def test_structure_and_resource_links(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertTrue(text.startswith("---\nname: pixel-pusher\n"))
        self.assertLess(len(text.splitlines()), 160)
        self.assertLess(len(re.search(r"description: (.*)", text)[1]), 1025)
        for match in re.findall(r"\]\(([^)]+)\)", text):
            self.assertTrue((SKILL / match).is_file(), match)
        for file in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text()):
                if not link.startswith(("http:", "https:", "#")):
                    self.assertTrue((file.parent / link.split("#")[0]).is_file(), str(file))

    def test_template_and_example_valid(self):
        self.assertEqual(
            brand.load(SKILL / "templates/brand.toml")[0]["approval"]["status"], "draft"
        )
        self.assertEqual(brand.load(self.source)[0]["project"]["name"], "Relay")
        brand.check(SPEC, ROOT / "examples/relay-review")

    def test_render_is_deterministic_and_source_preserved(self):
        before = {str(p): p.read_bytes() for p in self.project.rglob("*") if p.is_file()}
        brand.render(self.source, self.output)
        second = self.root / "second"
        brand.render(self.source, second)
        self.assertEqual(
            brand.outputs(self.source),
            {str(p.relative_to(second)): p.read_bytes() for p in second.rglob("*") if p.is_file()},
        )
        self.assertEqual(
            before, {str(p): p.read_bytes() for p in self.project.rglob("*") if p.is_file()}
        )
        brand.check(self.source, self.output)
        self.assertFalse(list(self.output.rglob("*.woff2")))
        self.assertNotIn(str(self.root), (self.output / "manifest.json").read_text())

    def test_existing_destination_is_not_overwritten(self):
        self.output.mkdir()
        keep = self.output / "hand-edited.html"
        keep.write_text("keep me")
        with self.assertRaises(ValueError):
            brand.render(self.source, self.output)
        self.assertEqual(keep.read_text(), "keep me")
        with self.assertRaises(ValueError):
            brand.render(self.source, self.project / "nested-export")

    def test_stale_inputs_and_modified_outputs_are_detected(self):
        brand.render(self.source, self.output)
        self.replace("Worth keeping.", "Keep it going.")
        with self.assertRaises(ValueError):
            brand.check(self.source, self.output)
        self.replace("Keep it going.", "Worth keeping.")
        (self.output / "tokens.css").write_text("hand edited")
        with self.assertRaises(ValueError):
            brand.check(self.source, self.output)

    def test_narrative_asset_and_extra_file_changes_detected(self):
        brand.render(self.source, self.output)
        f = self.project / "direction.md"
        original = f.read_text()
        f.write_text(original + "\nChanged scope")
        with self.assertRaises(ValueError):
            brand.check(self.source, self.output)
        f.write_text(original)
        art = self.project / "assets/continuation.svg"
        art.write_text(art.read_text().replace("#C7B9EC", "#FFFFFF"))
        with self.assertRaises(ValueError):
            brand.check(self.source, self.output)

    def test_unknown_schema_fields_types_and_stale_approval_rejected(self):
        for update in [
            lambda d: d.update(schema_version=2),
            lambda d: d.update(schema_version=True),
            lambda d: d.update(revision=0),
            lambda d: d.update(typo="silent"),
            lambda d: d["approval"].update(revision=1),
            lambda d: d["approval"].update(by=""),
            lambda d: d["colors"].update(ink="red; background:url(x)"),
            lambda d: d["fonts"][0].update(tracking=float("nan")),
            lambda d: d["fonts"][0].update(weight=True),
            lambda d: d["fonts"][0].update(features={"liga": -1}),
        ]:
            with self.subTest(update=update):
                self.mutate(update)

    def test_duplicate_and_broken_references_rejected(self):
        for update in [
            lambda d: d["fonts"].append(copy.deepcopy(d["fonts"][0])),
            lambda d: d["assets"].append(copy.deepcopy(d["assets"][0])),
            lambda d: d["applications"][0].update(assets=["missing"]),
            lambda d: d["assets"][0].update(inputs=["unknown-font"]),
        ]:
            self.mutate(update)

    def test_paths_missing_and_symlink_escape(self):
        for path in [
            "/tmp/private",
            "../private",
            "C:\\fonts\\paid.woff2",
            "https://host/image.png",
        ]:
            self.mutate(lambda d: d["assets"][0].update(path=path))
        self.replace("assets/continuation.svg", "assets/missing.svg")
        with self.assertRaises(ValueError):
            brand.load(self.source)
        self.replace("assets/missing.svg", "assets/continuation.svg")
        asset = self.project / "assets/continuation.svg"
        asset.unlink()
        (self.root / "outside.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        asset.symlink_to(self.root / "outside.svg")
        with self.assertRaises(ValueError):
            brand.load(self.source)

    def test_active_svg_rejected(self):
        asset = self.project / "assets/continuation.svg"
        for value in [
            "<svg><script>alert(1)</script></svg>",
            '<svg onload="alert(1)"/>',
            '<svg><image href="https://tracker.invalid/x"/></svg>',
            "<svg><style>@font-face{}</style></svg>",
            "<svg><foreignObject/></svg>",
        ]:
            asset.write_text(value)
            with self.assertRaises(ValueError):
                brand.render(self.source, self.output)
            self.assertFalse(self.output.exists())

    def test_html_input_is_literal_not_executable(self):
        self.replace('name = "Relay"', """name = '<script>alert(1)</script>' """)
        (self.project / "direction.md").write_text('<img src=x onerror="alert(1)">')
        page = brand.outputs(self.source)["index.html"].decode()
        self.assertNotIn("<script>", page)
        self.assertNotIn("<img src=x", page)
        self.assertIn("&lt;script&gt;", page)

    def test_public_rights_and_scope_checks(self):
        brand.outputs(self.source, public=True)
        self.replace('public_use = "permitted"', 'public_use = "unknown"')
        brand.outputs(self.source)  # Private review is still an honest working study.
        with self.assertRaises(ValueError):
            brand.outputs(self.source, public=True)
        self.replace('public_use = "unknown"', 'public_use = "permitted"')
        self.replace('status = "approved"', 'status = "draft"')
        with self.assertRaises(ValueError):
            brand.outputs(self.source, public=True)

    def test_missing_and_unlicensed_font_no_silent_fallback(self):
        self.replace('kind = "system"', 'kind = "local"\npath = "assets/display.woff2"')
        with self.assertRaises(ValueError):
            brand.load(self.source)
        # Header-only synthetic fixture tests copying policy, not actual font decoding.
        (self.project / "assets/display.woff2").write_bytes(b"wOF2synthetic-fixture")
        with self.assertRaises(ValueError):
            brand.outputs(self.source)
        self.replace('web_embedding = "unknown"', 'web_embedding = "permitted"')
        result = brand.outputs(self.source)
        self.assertEqual(result["assets/font-0.woff2"], b"wOF2synthetic-fixture")
        self.assertNotIn("Georgia", result["tokens.css"].decode())
        self.assertIn("pp-font-0", result["tokens.css"].decode())

    def test_independent_concepts_and_localized_revision(self):
        other = self.root / "other"
        shutil.copytree(self.project, other)
        snapshot = {str(p): p.read_bytes() for p in other.rglob("*") if p.is_file()}
        previous = brand.outputs(self.source)
        self.replace('family = "Georgia"', 'family = "Arial"')
        self.replace("revision = 2", "revision = 3")
        revised = brand.outputs(self.source)
        self.assertEqual(previous["assets/image-0.svg"], revised["assets/image-0.svg"])
        self.assertEqual(
            snapshot, {str(p): p.read_bytes() for p in other.rglob("*") if p.is_file()}
        )
        self.assertNotEqual(previous["tokens.css"], revised["tokens.css"])

    def test_generic_font_families_are_not_quoted(self):
        self.replace('family = "Georgia"', 'family = "serif"')
        css = brand.outputs(self.source)["tokens.css"].decode()
        self.assertIn("font-family:serif,sans-serif", css)
        self.assertNotIn('font-family:"serif"', css)

    def test_public_font_export_requires_redistribution_permission(self):
        self.replace('kind = "system"', 'kind = "local"\npath = "assets/display.woff2"')
        (self.project / "assets/display.woff2").write_bytes(b"wOF2synthetic-fixture")
        self.replace('web_embedding = "unknown"', 'web_embedding = "permitted"')
        brand.outputs(self.source)
        for permission in ("unknown", "prohibited"):
            with self.subTest(permission=permission):
                original = self.source.read_text()
                self.replace('redistribution = "unknown"', f'redistribution = "{permission}"')
                with self.assertRaisesRegex(ValueError, "redistribution"):
                    brand.load(self.source, public=True)
                with self.assertRaisesRegex(ValueError, "redistribution"):
                    brand.outputs(self.source, public=True)
                self.source.write_text(original)
        self.replace('redistribution = "unknown"', 'redistribution = "permitted"')
        self.assertIn("assets/font-0.woff2", brand.outputs(self.source, public=True))

    def test_name_conflict_can_remain_provisional_not_cleared(self):
        self.replace('status = "not-checked"', 'status = "potential-conflict"')
        brand.outputs(self.source, public=True)
        self.replace('status = "potential-conflict"', 'status = "cleared"')
        with self.assertRaises(ValueError):
            brand.load(self.source)

    def test_helper_never_calls_models_network_or_hooks(self):
        with patch.object(subprocess, "run", side_effect=AssertionError("no subprocess")):
            brand.render(self.source, self.output)
            brand.check(self.source, self.output)

    def test_cli_failure_is_nonzero_and_no_partial_export(self):
        self.replace("schema_version = 1", "schema_version = 42")
        result = subprocess.run(
            [
                sys.executable,
                str(SKILL / "scripts/brand.py"),
                "render",
                str(self.source),
                "--output",
                str(self.output),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("schema_version", result.stderr)
        self.assertFalse(self.output.exists())

    def test_manifest_includes_all_dependencies_and_outputs(self):
        brand.render(self.source, self.output)
        manifest = json.loads((self.output / "manifest.json").read_text())
        self.assertEqual(
            set(manifest["inputs"]),
            {"brand.toml", "renderer", "direction.md", "assets/continuation.svg"},
        )
        self.assertEqual(
            set(manifest["outputs"]), {"index.html", "tokens.css", "brief.md", "assets/image-0.svg"}
        )


if __name__ == "__main__":
    unittest.main()
