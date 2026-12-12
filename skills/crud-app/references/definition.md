# Definition v1

The factory is a compile-time recipe for one private record collection. It uses
existing Django auth, ModelForms, ORM and migrations. Adding future app categories
should introduce tested recipes with their own contracts, rather than making this
one pretend to understand every kind of app.

```toml
version = 1
[app]
title = "Workshop Stock"
singular = "item"
plural = "Inventory"

[[fields]]
name = "name"
label = "Item name"
type = "text"
max_length = 120

[[fields]]
name = "quantity"
label = "Quantity"
type = "integer"
min = 0
```

`app` requires all three display labels. `fields` is an ordered list of 1–20
fields. Its first entry must be required `text`: it supplies the record's title,
link text and search field. Records are ordered newest first and paginated 25
per page. Each field requires a `name`, `label` and `type`; `required` defaults
to true. Names are lowercase Python identifiers, at most 40 characters; reserved
model names, duplicate names, double underscores and trailing underscores fail
validation. Labels are literal text, never template code.

| Type | Additional keys | Behavior |
| --- | --- | --- |
| `text` | `max_length` (default 200) | Single-line text |
| `long_text` | `max_length` (default 4000) | Text area |
| `integer` | `min`, `max` | Whole number, optional inclusive bounds |
| `date` | none | ISO date, e.g. `2026-11-27` |
| `choice` | required `choices` | Select from 1–30 unique nonempty strings |

Text limits are 1–10000; integer bounds must fit signed 32-bit values. Optional
dates and integers use NULL; optional text uses an empty string. Unknown keys,
unsupported types and constraints on the wrong type are errors. This version has
no user-defined code hooks, dynamic imports, driver registry, relationships,
file uploads, uniqueness rules, role definitions or synchronization protocol.

The output includes the original `app.toml` for provenance. It is not loaded by
the application. Edit generated Python/templates to customize behavior; retain
native migration history to evolve existing databases. For example, add a nullable
field in `records/models.py`, add it to the form's field list and display template,
generate a migration, inspect it, then test against an existing database copy.
Renames, destructive changes and non-null additions require separate migration
planning; the factory never guesses how to transform existing user data.

Framework references: [Django ModelForms](https://docs.djangoproject.com/en/5.2/topics/forms/modelforms/)
and [Django migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/).
