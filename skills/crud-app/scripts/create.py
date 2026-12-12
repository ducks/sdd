#!/usr/bin/env python3
"""Compile a bounded app definition into an ordinary Django project. No target execution."""

import argparse
import html
import keyword
from pathlib import Path
import re
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
RESERVED = {
    "id", "pk", "owner", "owner_id", "created_at", "updated_at", "objects", "meta",
    "save", "asave", "save_base", "delete", "adelete", "clean", "clean_fields", "full_clean",
    "validate_unique", "validate_constraints", "refresh_from_db", "arefresh_from_db",
    "serializable_value", "get_deferred_fields", "prepare_database_save", "check", "from_db",
    "get_constraints", "unique_error_message", "date_error_message",
    "get_next_by_created_at", "get_previous_by_created_at",
}


def escape(value):
    # Labels are literal text, including any Django template-looking delimiters.
    return html.escape(value).replace("{", "&#123;").replace("}", "&#125;")


def keys(value, allowed, context):
    if not isinstance(value, dict) or set(value) - set(allowed):
        raise ValueError(f"{context}: expected only {', '.join(allowed)}")


def label(value, context):
    if not isinstance(value, str) or not value.strip() or len(value) > 100:
        raise ValueError(f"{context}: expected nonempty text of at most 100 characters")
    return value


def validate(spec):
    keys(spec, ["version", "app", "fields"], "definition")
    if type(spec.get("version")) is not int or spec["version"] != 1:
        raise ValueError("version must be 1")
    app = spec.get("app")
    keys(app, ["title", "singular", "plural"], "app")
    for name in ("title", "singular", "plural"):
        label(app.get(name), f"app.{name}")
    fields = spec.get("fields")
    if not isinstance(fields, list) or not 1 <= len(fields) <= 20:
        raise ValueError("fields must contain 1–20 field definitions")
    names = set()
    for field in fields:
        keys(field, ["name", "label", "type", "required", "max_length", "min", "max", "choices"], "field")
        name = field.get("name", "")
        if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", name) or "__" in name or name.endswith("_") or keyword.iskeyword(name) or name in RESERVED or name in names:
            raise ValueError(f"invalid, reserved or duplicate field name: {name!r}")
        names.add(name)
        label(field.get("label"), name)
        kind = field.get("type")
        if kind not in ("text", "long_text", "integer", "date", "choice"):
            raise ValueError(f"unsupported field type: {kind!r}")
        if type(field.get("required", True)) is not bool:
            raise ValueError(f"{name}.required must be boolean")
        permitted = {"text": {"max_length"}, "long_text": {"max_length"}, "integer": {"min", "max"}, "date": set(), "choice": {"choices"}}[kind]
        if (set(field) & {"max_length", "min", "max", "choices"}) - permitted:
            raise ValueError(f"{name}: constraints do not match its type")
        if kind in ("text", "long_text"):
            limit = field.get("max_length", 200 if kind == "text" else 4000)
            if type(limit) is not int or not 1 <= limit <= 10000:
                raise ValueError(f"{name}.max_length must be 1–10000")
        if kind == "integer":
            for bound in ("min", "max"):
                if bound in field and (type(field[bound]) is not int or abs(field[bound]) > 2147483647):
                    raise ValueError(f"{name}.{bound} must be a signed 32-bit integer")
            if field.get("min", -2147483647) > field.get("max", 2147483647):
                raise ValueError(f"{name}: min exceeds max")
        if kind == "choice":
            choices = field.get("choices")
            if not isinstance(choices, list) or not 1 <= len(choices) <= 30:
                raise ValueError(f"{name}.choices must contain 1–30 strings")
            for choice in choices:
                label(choice, f"{name}.choices")
            if len(set(choices)) != len(choices):
                raise ValueError(f"{name}.choices contains duplicates")
    if fields[0]["type"] != "text" or not fields[0].get("required", True):
        raise ValueError("the first field must be required text (the record title)")
    return spec


def field_source(field):
    kind = field["type"]
    args = [f"verbose_name={field['label']!r}", f"blank={not field.get('required', True)!r}"]
    if kind in ("integer", "date"):
        args.append(f"null={not field.get('required', True)!r}")
    if kind in ("text", "long_text"):
        args.append(f"max_length={field.get('max_length', 200 if kind == 'text' else 4000)}")
    if kind == "choice":
        args.extend([f"max_length={max(map(len, field['choices']))}", f"choices={[(v, v) for v in field['choices']]!r}"])
    if kind == "integer":
        checks = [f"validators.{validator}({field[key]})" for key, validator in (("min", "MinValueValidator"), ("max", "MaxValueValidator")) if key in field]
        args.append(f"validators=[{', '.join(checks)}]")
    cls = {"text": "CharField", "long_text": "TextField", "integer": "IntegerField", "date": "DateField", "choice": "CharField"}[kind]
    return f"models.{cls}({', '.join(args)})"


def generate(spec_path, output):
    source = Path(spec_path).read_bytes()
    spec = validate(tomllib.loads(source.decode()))
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise ValueError(f"refusing to overwrite {output}; generate into a new directory")
    app, fields = spec["app"], spec["fields"]
    names = [f["name"] for f in fields]
    values = {
        "TITLE": escape(app["title"]),
        "SINGULAR": escape(app["singular"]),
        "PLURAL": escape(app["plural"]),
        "MODEL_FIELDS": "\n".join(f"    {f['name']} = {field_source(f)}" for f in fields),
        "MIGRATION_FIELDS": "\n".join(f"                ({f['name']!r}, {field_source(f)})," for f in fields),
        "FIELD_NAMES": repr(names),
        "TITLE_FIELD": names[0],
        "DETAIL_ROWS": "\n".join(f"<dt>{escape(f['label'])}</dt><dd>{{{{ record.{f['name']}|default_if_none:'—' }}}}</dd>" for f in fields),
    }
    # A private sibling staging directory leaves no partial app on validation/render failure.
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".crud-app-", dir=output.parent) as staging:
        project = Path(staging) / "project"
        project.mkdir()
        for template in sorted((ROOT / "assets").rglob("*")):
            if not template.is_file():
                continue
            relative = template.relative_to(ROOT / "assets")
            path = project / str(relative).removesuffix(".tmpl")
            path.parent.mkdir(parents=True, exist_ok=True)
            content = template.read_text()
            content = re.sub(r"@@([A-Z_]+)@@", lambda m: values[m[1]], content)
            path.write_text(content)
        (project / "app.toml").write_bytes(source)
        # rename refuses a nonempty existing destination; never merge generated source.
        if output.exists() or output.is_symlink():
            raise ValueError(f"destination appeared while generating: {output}")
        project.rename(output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("definition", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(generate(args.definition, args.output))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
