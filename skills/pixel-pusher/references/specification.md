# Brand specification v1

`schema_version = 1` identifies the data contract; `revision` is a positive creative revision,
not the skill's release version. Repository VERSION continues to own SDD releases. Stable IDs
use lowercase letters, digits, and hyphens, beginning with a letter. Unknown keys are rejected
rather than silently ignored. This deliberately bounded contract can be versioned later.

## Source of truth

`brand.toml` owns structured decisions. `project.brief` points to a project-relative Markdown
file with context, rationale, execution instructions, and acceptance criteria. Refer to token,
font, and asset IDs in that prose instead of restating values. The decision log preserves
history; it doesn't override the current TOML. A conflict must be raised and resolved with
the user's latest instruction, then both sources updated. The helper cannot detect semantic
contradictions in prose. Review them explicitly.

Each render produces `brief.md` combining the narrative with ALL structured fields, plus
`tokens.css`, a plain `index.html`, copied declared assets, and `manifest.json`. These are
derivatives; never edit them as the source of truth. A customized rich site is a separate
hand-edited artifact with its own dependency notes, not something the helper overwrites.

Change facts in TOML, increment revision, reset approval to draft unless the user has
approved that exact change, record affected IDs, and regenerate in a NEW output directory.
`check` recomputes the expected output and compares source, narrative, assets, fonts, helper
fingerprints, output bytes and file set. It catches stale inputs and tampered outputs,
including a changed spec without a revision bump. It cannot prove that a revision was
approved or a license statement is true. Fingerprints are not signatures.

## Tables (see the complete template)

- `project`: id, name, descriptor, audience, purpose, brief; optional history, preserve, remove.
- `direction`: name, idea, philosophy, emotion, graphic, illustration, photography (text);
  exclusions (string array). State “not required” explicitly when appropriate.
- `colors`: surface, ink, accent are required #RRGGBB; secondary/muted optional. These are
  brand/presentation roles for this small exporter, not a complete design-token standard.
- `fonts`: array of id, role (display/body/support), family, kind (system/local), license,
  license_ref (human reference), web_embedding and redistribution rights, weight (1..1000),
  style (normal/italic/oblique), tracking (-0.2..1 em), axes and features tables. Exactly one
  display role; local fonts add path (WOFF2 only in helper). Axis tags/features have four
  alphanumeric characters and finite numbers; feature values are nonnegative integers.
  Actual font metadata/coverage/ranges need separate inspection. System fonts copy no files
  and are explicitly platform-dependent, not guaranteed to be installed.
- `language`: tagline and samples array.
- `assets` (optional array): id, path, kind (mark/illustration/photo/mockup/pattern), alt,
  status, provenance, license, public_use, inputs. Inputs reference font/asset IDs or colors,
  language, direction. They describe dependencies, not executable generation commands.
- `applications`: array of id, name, requirements array, assets (existing asset IDs).
- `approval`: status, revision (must equal spec revision), by, note. Statuses: draft, approved,
  rejected, deprecated. Approved requires a named reviewer. No script promotes approval.
- `naming`: status (not-checked/preliminary/potential-conflict), note, sources array. Include
  date, jurisdiction, query, observation, URL in records. No “cleared” enum; documented working
  names may continue with unresolved checks, even in a knowingly approved concept export.
- `unresolved`: string array. Empty is acceptable, but don't erase real unknowns to pass checks.

Rights fields use permitted/prohibited/unknown. Local validate reports structural validity
without claiming export permission. Render always requires permitted web_embedding for any
copied local font. `--public` also requires an approved current revision and every included
asset approved with public_use permitted. Because this portable export includes downloadable
font files, `--public` also requires permitted redistribution for each local font. A permission
to web-embed does NOT grant source redistribution. For embedding-only licenses, prepare a
separate deployment that complies with the license instead of distributing this export.
Keep original fonts outside public source. No absolute paths, parent traversals, external asset URLs, or escaping symlinks
are permitted. PNG/JPEG/WebP and passive SVG geometry are supported; arbitrary SVG text,
scripts, embedded fonts, remote references, or HTML are not. This is a constrained exporter,
not a universal image sanitizer or legal-rights verifier.

## Future Typesetter boundary

Portable relative paths, stable IDs, axes/features, explicit revisions, provenance, status,
and dependency references can be consumed by a future local application. Don't add UI state,
provider tokens, local-machine font paths, daemon protocols, or speculative plugin systems.
Source revision and derivative fingerprints are enough for this initial workflow.
