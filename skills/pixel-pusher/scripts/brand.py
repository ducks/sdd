#!/usr/bin/env python3
"""Validate portable brand data and export a deterministic, deliberately plain review sheet."""

import argparse
import hashlib
import html
import json
import math
from pathlib import Path, PurePosixPath
import re
import tempfile
import tomllib
import xml.etree.ElementTree as ET

VERSION = "1"
RIGHTS = {"permitted", "prohibited", "unknown"}
STATES = {"draft", "approved", "rejected", "deprecated"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def shape(value, required, optional=(), context="table"):
    require(isinstance(value, dict), f"{context}: expected a table")
    require(set(required) <= value.keys(), f"{context}: missing {set(required) - value.keys()}")
    require(not value.keys() - set(required) - set(optional), f"{context}: unknown fields")


def text(value, context):
    require(isinstance(value, str) and bool(value.strip()), f"{context}: expected nonempty text")
    return value


def strings(value, context):
    require(
        isinstance(value, list) and all(isinstance(x, str) for x in value),
        f"{context}: expected a list of strings",
    )


def identifier(value):
    require(
        isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,63}", value),
        f"invalid identifier: {value!r}",
    )


def relative(root, value):
    text(value, "path")
    pure = PurePosixPath(value)
    require(
        not pure.is_absolute()
        and ".." not in pure.parts
        and "\\" not in value
        and ":" not in value
        and value not in {".", ""},
        "paths must be project-relative",
    )
    path = root / value
    require(path.resolve().is_relative_to(root.resolve()), "path escapes project via symlink")
    require(path.is_file(), f"missing file: {value}")
    return path


def safe_asset(path):
    require(
        path.suffix.lower() in {".svg", ".png", ".jpg", ".jpeg", ".webp"},
        f"unsupported image format: {path.name}",
    )
    if path.suffix.lower() != ".svg":
        return
    raw = path.read_text()
    require(
        "<!DOCTYPE" not in raw.upper() and "<!ENTITY" not in raw.upper(), "active SVG declaration"
    )
    try:
        tree = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ValueError("invalid SVG") from exc
    allowed = {
        "svg",
        "g",
        "path",
        "rect",
        "circle",
        "ellipse",
        "line",
        "polyline",
        "polygon",
        "title",
        "desc",
        "defs",
        "clipPath",
    }
    require(tree.tag.split("}")[-1] == "svg", "expected SVG root")
    for node in tree.iter():
        require(
            node.tag.split("}")[-1] in allowed,
            "SVG must be passive geometry; outline text separately",
        )
        for key, value in node.attrib.items():
            key = key.split("}")[-1].lower()
            require(
                not key.startswith("on") and key not in {"href", "style"}, "active SVG attribute"
            )
            require(
                "url(" not in value.lower() or re.fullmatch(r"url\(#[a-zA-Z0-9_-]+\)", value),
                "SVG external reference",
            )


def load(source, public=False):
    source = Path(source).resolve()
    root = source.parent
    spec = tomllib.loads(source.read_text())
    shape(
        spec,
        {
            "schema_version",
            "revision",
            "project",
            "direction",
            "colors",
            "fonts",
            "language",
            "applications",
            "approval",
            "naming",
            "unresolved",
        },
        {"assets"},
        "brand",
    )
    require(
        type(spec["schema_version"]) is int and spec["schema_version"] == 1,
        "unsupported schema_version",
    )
    require(
        type(spec["revision"]) is int and spec["revision"] > 0,
        "revision must be a positive integer",
    )
    shape(
        spec["project"],
        {"id", "name", "descriptor", "audience", "purpose", "brief"},
        {"history", "preserve", "remove"},
        "project",
    )
    identifier(spec["project"]["id"])
    for key, value in spec["project"].items():
        text(value, "project." + key)
    shape(
        spec["direction"],
        {
            "name",
            "idea",
            "philosophy",
            "emotion",
            "graphic",
            "illustration",
            "photography",
            "exclusions",
        },
        context="direction",
    )
    for key, value in spec["direction"].items():
        if key == "exclusions":
            strings(value, key)
        else:
            text(value, key)
    shape(spec["colors"], {"surface", "ink", "accent"}, {"secondary", "muted"}, "colors")
    for value in spec["colors"].values():
        require(
            isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value),
            "colors need #RRGGBB",
        )
    shape(spec["language"], {"tagline", "samples"}, context="language")
    text(spec["language"]["tagline"], "tagline")
    strings(spec["language"]["samples"], "samples")
    strings(spec["unresolved"], "unresolved")
    shape(spec["approval"], {"status", "revision", "by", "note"}, context="approval")
    approval = spec["approval"]
    require(approval["status"] in STATES, "invalid approval status")
    require(
        type(approval["revision"]) is int and approval["revision"] == spec["revision"],
        "approval revision is stale; record the new decision or reset to draft",
    )
    require(
        isinstance(approval["by"], str) and isinstance(approval["note"], str),
        "approval text required",
    )
    if approval["status"] == "approved":
        text(approval["by"], "approval.by")
    if public:
        require(approval["status"] == "approved", "public export requires approved revision")
    shape(spec["naming"], {"status", "note", "sources"}, context="naming")
    require(
        spec["naming"]["status"] in {"not-checked", "preliminary", "potential-conflict"},
        "naming status is preliminary, never legal clearance",
    )
    text(spec["naming"]["note"], "naming.note")
    strings(spec["naming"]["sources"], "naming.sources")
    resources = {spec["project"]["brief"]: relative(root, spec["project"]["brief"])}
    require(isinstance(spec["fonts"], list) and spec["fonts"], "at least one font required")
    ids = set()
    for font in spec["fonts"]:
        shape(
            font,
            {
                "id",
                "role",
                "family",
                "kind",
                "license",
                "license_ref",
                "web_embedding",
                "redistribution",
                "weight",
                "style",
                "tracking",
                "axes",
                "features",
            },
            {"path"},
            "font",
        )
        identifier(font["id"])
        require(font["id"] not in ids, "duplicate font id")
        ids.add(font["id"])
        require(font["role"] in {"display", "body", "support"}, "invalid font role")
        require(font["kind"] in {"system", "local"}, "invalid font kind")
        for key in ("family", "license", "license_ref"):
            text(font[key], "font." + key)
        require(re.fullmatch(r"[A-Za-z0-9 _-]+", font["family"]), "unsafe font family")
        require(
            font["web_embedding"] in RIGHTS and font["redistribution"] in RIGHTS,
            "invalid font rights",
        )
        require(type(font["weight"]) is int and 1 <= font["weight"] <= 1000, "invalid font weight")
        require(font["style"] in {"normal", "italic", "oblique"}, "invalid font style")
        require(
            type(font["tracking"]) in {int, float}
            and math.isfinite(font["tracking"])
            and -0.2 <= font["tracking"] <= 1,
            "tracking must be -0.2..1 em",
        )
        for table in ("axes", "features"):
            require(isinstance(font[table], dict), f"font.{table} must be a table")
            for key, value in font[table].items():
                require(
                    re.fullmatch(r"[a-zA-Z0-9]{4}", key)
                    and type(value) in {int, float}
                    and math.isfinite(value),
                    f"invalid {table} setting",
                )
                if table == "features":
                    require(type(value) is int and value >= 0, "features need nonnegative integers")
        if font["kind"] == "local":
            path = relative(root, font.get("path"))
            require(
                path.suffix.lower() == ".woff2" and path.read_bytes()[:4] == b"wOF2",
                "helper supports WOFF2 font files only",
            )
            resources[font["path"]] = path
            if public:
                require(
                    font["web_embedding"] == "permitted" and font["redistribution"] == "permitted",
                    "public export copies font files; embedding and redistribution permission required",
                )
        else:
            require("path" not in font, "system fonts must not carry file paths")
    require(sum(f["role"] == "display" for f in spec["fonts"]) == 1, "one display font required")
    assets = spec.get("assets", [])
    require(isinstance(assets, list), "assets must be a list")
    asset_ids = set()
    for asset in assets:
        shape(
            asset,
            {
                "id",
                "path",
                "kind",
                "alt",
                "status",
                "provenance",
                "license",
                "public_use",
                "inputs",
            },
            context="asset",
        )
        identifier(asset["id"])
        require(asset["id"] not in ids | asset_ids, "duplicate asset id")
        asset_ids.add(asset["id"])
        for key in ("alt", "provenance", "license"):
            text(asset[key], "asset." + key)
        require(
            asset["kind"] in {"mark", "illustration", "photo", "mockup", "pattern"},
            "invalid asset kind",
        )
        require(
            asset["status"] in STATES and asset["public_use"] in RIGHTS,
            "invalid asset status/rights",
        )
        strings(asset["inputs"], "asset.inputs")
        path = relative(root, asset["path"])
        safe_asset(path)
        resources[asset["path"]] = path
        if public:
            require(
                asset["status"] == "approved" and asset["public_use"] == "permitted",
                f"asset {asset['id']} is not approved for public use",
            )
    for asset in assets:
        require(
            set(asset["inputs"]) <= ids | asset_ids | {"colors", "language", "direction"},
            "unknown asset input reference",
        )
    require(
        isinstance(spec["applications"], list) and spec["applications"], "applications required"
    )
    app_ids = set()
    for app in spec["applications"]:
        shape(app, {"id", "name", "requirements", "assets"}, context="application")
        identifier(app["id"])
        require(app["id"] not in app_ids, "duplicate application id")
        app_ids.add(app["id"])
        text(app["name"], "application.name")
        strings(app["requirements"], "requirements")
        strings(app["assets"], "application.assets")
        require(set(app["assets"]) <= asset_ids, "unknown application asset")
    return spec, resources


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(source, resources):
    result = {
        "brand.toml": digest(Path(source).read_bytes()),
        "renderer": digest(Path(__file__).read_bytes()),
    }
    result.update({name: digest(path.read_bytes()) for name, path in sorted(resources.items())})
    return result


def outputs(source, public=False):
    spec, resources = load(source, public)
    esc = lambda value: html.escape(str(value), quote=True)
    files = {}
    css = [":root{" + "".join(f"--{key}:{value};" for key, value in spec["colors"].items()) + "}"]
    fonts = []
    for index, font in enumerate(spec["fonts"]):
        family = font["family"]
        if font["kind"] == "local":
            require(
                font["web_embedding"] == "permitted",
                "font embedding permission unresolved/prohibited",
            )
            family = f"pp-font-{index}"
            target = f"assets/font-{index}.woff2"
            files[target] = resources[font["path"]].read_bytes()
            css.append(
                f'@font-face{{font-family:{family};src:url("{target}");font-weight:{font["weight"]};font-style:{font["style"]};font-display:swap}}'
            )
        settings = ";".join(
            f"font-{prop}-settings:"
            + (", ".join(f'"{k}" {v}' for k, v in font[key].items()) or "normal")
            for key, prop in (("axes", "variation"), ("features", "feature"))
        )
        generic = {
            "serif",
            "sans-serif",
            "monospace",
            "cursive",
            "fantasy",
            "system-ui",
            "ui-serif",
            "ui-sans-serif",
            "ui-monospace",
            "ui-rounded",
            "math",
            "fangsong",
        }
        css_family = family if family.lower() in generic else f'"{family}"'
        rule = (
            f"font-family:{css_family},sans-serif;font-weight:{font['weight']};"
            f"font-style:{font['style']};letter-spacing:{font['tracking']}em;{settings}"
        )
        css.append(f".font-{index}{{{rule}}}")
        if font["role"] == "display":
            css.append(f"h1,h2{{{rule}}}")
        if font["role"] == "body":
            css.append(f"body{{{rule}}}")
        fonts.append(
            f"<article><h3>Requested: {esc(font['family'])} / {esc(font['role'])}</h3>"
            f'<p class="specimen font-{index}">{esc(spec["project"]["name"])}</p>'
            f'<p class="font-{index}">Aa Bb Ee Rr — 0123456789 &amp; ,.</p>'
            f"<small>{esc(font['kind'])} font; may display a fallback. Verify actual loading and glyphs before selecting type.</small></article>"
        )
    art = []
    for index, asset in enumerate(spec.get("assets", [])):
        target = f"assets/image-{index}{resources[asset['path']].suffix.lower()}"
        files[target] = resources[asset["path"]].read_bytes()
        art.append(
            f'<figure><img src="{target}" alt="{esc(asset["alt"])}">'
            f"<figcaption>{esc(asset['id'])} · {esc(asset['kind'])} · {esc(asset['status'])}</figcaption></figure>"
        )
    # This stylesheet owns only its generated export. It never modifies project assets.
    css.insert(
        1,
        """*{box-sizing:border-box}body{margin:0;background:var(--surface);color:var(--ink);font:18px/1.6 sans-serif}main,header,footer{max-width:1100px;margin:auto;padding:40px 6%}h1{font-size:clamp(42px,8vw,90px);line-height:1.05;overflow-wrap:anywhere}h2{font-size:34px;line-height:1.2}a{color:inherit;text-underline-offset:5px}a:focus-visible{outline:3px solid var(--accent);outline-offset:5px}nav{display:flex;gap:22px;flex-wrap:wrap}section{margin:60px 0}article{min-width:0}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:30px}.specimen{font-size:clamp(28px,4vw,48px);overflow-wrap:anywhere}.swatch{height:100px;border:1px solid var(--ink)}figure{margin:0}img{max-width:100%;height:auto;max-height:500px;object-fit:contain}.brief{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}.skip{position:absolute;top:-100px}.skip:focus{top:0}small,figcaption{font-size:13px}code{overflow-wrap:anywhere}@media(max-width:650px){.grid{grid-template-columns:1fr}}@media print{nav,.skip{display:none}section,figure{break-inside:avoid}}""",
    )
    palette = "".join(
        f'<article><div class="swatch" style="background:{value}"></div><p>{esc(key)} <code>{value}</code></p></article>'
        for key, value in spec["colors"].items()
    )
    applications = "".join(
        f"<article><h3>{esc(app['name'])}</h3><ul>"
        + "".join(f"<li>{esc(r)}</li>" for r in app["requirements"])
        + "</ul></article>"
        for app in spec["applications"]
    )
    narrative = resources[spec["project"]["brief"]].read_text()
    summary = json.dumps(spec, indent=2, ensure_ascii=False)
    brief = (
        f"# {spec['project']['name']} — implementation brief\n\n"
        f"Generated from brand.toml revision {spec['revision']}; do not edit this derivative.\n\n"
        + narrative
        + "\n\n## Authoritative structured decisions\n\n```json\n"
        + summary
        + "\n```\n"
    )
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(spec["project"]["name"])} — review</title><link rel="stylesheet" href="tokens.css"></head><body><a class="skip" href="#main">Skip to content</a><header><nav aria-label="Sections"><a href="#type">Typography</a><a href="#color">Color</a><a href="#assets">Assets</a><a href="#brief">Brief</a></nav></header><main id="main"><h1>{esc(spec["project"]["name"])}</h1><p>{esc(spec["project"]["descriptor"])}</p><p>{esc(spec["language"]["tagline"])}</p><small>Revision {spec["revision"]} · {esc(spec["approval"]["status"])} · review sheet, not a complete application mockup</small><section><h2>{esc(spec["direction"]["name"])}</h2><p>{esc(spec["direction"]["idea"])}</p></section><section id="type"><h2>Typography</h2><div class="grid">{"".join(fonts)}</div></section><section id="color"><h2>Color</h2><div class="grid">{palette}</div></section><section id="assets"><h2>Graphic assets</h2><div class="grid">{"".join(art) or "<p>No graphic assets specified.</p>"}</div></section><section><h2>Application requirements</h2><div class="grid">{applications}</div></section><section id="brief"><h2>Implementation brief</h2><div class="brief">{esc(narrative)}</div><p><a href="brief.md">Read the full generated brief</a></p></section><section><h2>Open decisions</h2><ul>{"".join(f"<li>{esc(x)}</li>" for x in spec["unresolved"])}</ul><p>Naming: {esc(spec["naming"]["status"])}. {esc(spec["naming"]["note"])}</p></section></main><footer>Human review determines creative acceptance. Font loading, contrast, production suitability, and naming rights require their own checks.</footer></body></html>"""
    files.update(
        {
            "index.html": page.encode(),
            "tokens.css": "\n".join(css).encode(),
            "brief.md": brief.encode(),
        }
    )
    manifest = {
        "schema_version": 1,
        "renderer_version": VERSION,
        "public": public,
        "inputs": fingerprint(source, resources),
        "outputs": {k: digest(v) for k, v in sorted(files.items())},
    }
    files["manifest.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    return files


def render(source, output, public=False):
    files = outputs(source, public)
    output = Path(output).absolute()
    require(
        not output.exists() and not output.is_symlink(),
        "refusing existing output; choose a new directory",
    )
    root = Path(source).resolve().parent
    require(
        not output.resolve().is_relative_to(root), "keep derived exports outside the source project"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".pixel-pusher-", dir=output.parent) as temp:
        staging = Path(temp) / "export"
        staging.mkdir()
        for name, data in files.items():
            target = staging / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        require(
            not output.exists() and not output.is_symlink(), "destination appeared during export"
        )
        staging.rename(output)


def check(source, output, public=False):
    output = Path(output)
    manifest = json.loads((output / "manifest.json").read_text())
    require(type(manifest.get("public")) is bool, "invalid manifest")
    require(not public or manifest["public"], "export was not built with --public")
    expected = outputs(source, manifest["public"])
    actual = {str(p.relative_to(output)): p for p in output.rglob("*") if p.is_file()}
    require(
        set(actual) == set(expected), "export file set changed; keep customized exports separate"
    )
    for name, data in expected.items():
        require(
            not actual[name].is_symlink() and actual[name].read_bytes() == data,
            f"stale or edited export: {name}; regenerate to a new directory",
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["validate", "render", "check"])
    parser.add_argument("spec", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--public", action="store_true", help="enforce declared publication approval/rights"
    )
    args = parser.parse_args()
    try:
        if args.action == "validate":
            spec, _ = load(args.spec, args.public)
            print(
                f"Valid revision {spec['revision']}; naming: {spec['naming']['status']}. Not a legal or visual review."
            )
        else:
            require(args.output is not None, "--output is required")
            if args.action == "render":
                render(args.spec, args.output, args.public)
            else:
                check(args.spec, args.output, args.public)
            print(f"{args.action}: {args.output}")
    except (ValueError, OSError, TypeError, KeyError) as exc:
        parser.exit(2, f"pixel-pusher: {exc}\n")


if __name__ == "__main__":
    main()
