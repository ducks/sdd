# Using Pixel Pusher

Copy the entire `pixel-pusher/` directory, not just SKILL.md, into your harness's supported
skill directory. Typical user locations are `~/.claude/skills/pixel-pusher/` for Claude Code
and `~/.codex/skills/pixel-pusher/` for Codex; use the harness's current project/user discovery
convention when it differs. Other compatible agents can load SKILL.md directly. No provider
configuration is needed. Install the skill only where requested; never edit global agent
settings merely to demonstrate it.

Invoke by name in ordinary language: “Use pixel-pusher to compare these two typefaces for my
repair studio,” or use the harness's native skill invocation. Choose/infer Explore, Name,
Typeset, Direct, Execute, Critique, Iterate, or Present. Installation doesn't execute scripts.

## Start and continue

For a new identity, supply the purpose, audience, references, applications, and any firm
preferences you already know. Discovery fills gaps conversationally. For an existing identity,
supply its directory, current brief/spec, assets, and the precise change. Preserve accepted
work and log rejections. For comparisons, request a number of independent concepts explicitly;
copy the template once per concept. One brief means one execution by default.

Provide fonts via a local folder or archive plus its license. Inspect locally; copy only the
selected permitted files into private project-relative paths for portability. Keep proprietary
originals out of public Git source. If a font is missing, don't download an unauthorized copy.
The bundled example uses system fonts, copies none, and documents platform variability.

## Optional helper (Python 3.12+, standard library)

From the repository root:

```sh
python3 skills/pixel-pusher/scripts/brand.py validate skills/pixel-pusher/examples/relay/brand.toml
python3 skills/pixel-pusher/scripts/brand.py render skills/pixel-pusher/examples/relay/brand.toml --output /tmp/relay-review
python3 skills/pixel-pusher/scripts/brand.py check skills/pixel-pusher/examples/relay/brand.toml --output /tmp/relay-review
python3 -m http.server 8094 --bind 127.0.0.1 --directory /tmp/relay-review
```

Open http://127.0.0.1:8094/ when you choose to run the server. The helper never starts one.
Output must not exist and must be outside the source project. Reuse of an output path fails
safely; choose another path rather than deleting work automatically. The source remains
untouched. For public-ready export add `--public` after verifying actual rights and recording
human approval. It writes a local folder, not a deployment. Approval cannot be created by a
flag. For an unapproved study, use the ordinary local preview and keep it private.

A review sheet is a useful specimen/summary, not a full design execution. Build richer editable
pages and real contextual assets as required. Serve exports below their intended URL prefix
and check relative assets before publishing. Generated brief and manifest accompany the export;
review whether they should be included in a public artifact. Do not publish private narrative.

## Extending

Add a reference for a demonstrated decision need, template fields when they have consumers,
and schema/tests together for data changes. Preserve existing schema versions or document a
migration; don't silently reinterpret them. Add tools only for repeated deterministic work.
Use whatever local/image/vector/browser capabilities the agent actually has. No provider is
required; unavailable capability remains explicit. Typesetter is a future companion, not an
implemented feature. Subjective evaluation cases live in `references/evaluation.md`.
