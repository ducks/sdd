---
name: pixel-pusher
description: Develop and iterate visual identities with human-led discovery, naming, real typography studies, creative briefs, brand systems, and static presentations. Use for brand exploration, font comparisons, art direction, visual execution, critique, or a localized design revision.
license: MIT
---

# Pixel Pusher

For people who know where they want the pixels to go, but don't know how to move them.
Pixel Pusher moves the pixels. You decide where they go.

Human taste directs the work. A disliked letterform is sufficient reason to change it;
do not argue the user into accepting it. Capture preferences without inventing rationale.
A brand is a system, not a logo. Typography, language, materials, and applications
can each start a concept. Exploration and execution are different activities.

## Enter at the right point

Infer the mode from the request; do not run discovery for a simple font comparison.
Read only the references relevant to the work:

| Mode | Start here | Concrete outcome |
| --- | --- | --- |
| Explore | [Discovery](references/discovery.md) | Context, preserved equity, open territories |
| Name | [Naming](references/naming.md) | Candidates and documented preliminary conflicts |
| Typeset | [Typography](references/typography.md) | Actual-font specimens of the actual name |
| Direct | [Art direction](references/art-direction.md) | One implementation-ready brief per selected direction |
| Execute | [Visual execution](references/visual-execution.md), [brand systems](references/brand-systems.md) | Real assets and contextual applications |
| Critique | [Critique](references/critique.md), [accessibility](references/accessibility.md) | Findings separated from taste and unknowns |
| Iterate | [Critique](references/critique.md) | Bounded revision preserving approved decisions |
| Present | [Presentation](references/presentation.md) | Navigable, responsive concept presentation |

Switch modes as the conversation requires. A font may inspire a name; a character
may suggest a secondary identity. Capture possibilities without treating them as approvals.
Default to **one cohesive execution per approved brief**. Keep separately requested
concepts in independent directories with comparable deliverables. Do not silently add
palettes, mascots, brand extensions, or new directions.

## Work with the person

1. Inspect the existing project, instructions, assets, fonts, and any supplied references.
   Learn what must stay and what must change. Ask only the next consequential question;
   continue useful independent work while waiting. Existing briefs can answer discovery.
2. State the current direction, deliverables, exclusions, and unresolved decisions.
   Use [templates/project-brief.md](templates/project-brief.md) and
   [templates/creative-direction.md](templates/creative-direction.md) selectively.
   A clear user instruction can approve a choice; do not demand a second ceremony.
3. Execute within that scope. Use editable type/layout/vector assets when suitable and
   illustration or photography tools when they improve the result. Never claim an image,
   font, browser review, or name check exists when the capability is unavailable.
4. Show the work at meaningful scale and in context. Apply localized feedback locally.
   Record selections, rejections, and approved asset IDs in the
   [decision log](templates/decision-log.md); keep replaced assets identifiable.
5. Review rendered output where possible, small sizes, color/monochrome behavior, and
   agreed acceptance criteria. Use [templates/concept-review.md](templates/concept-review.md).
   Report actual checks, known limitations, and the location of the usable artifact.

## Keep decisions portable and inspectable

Use [templates/brand.toml](templates/brand.toml) with the
[specification contract](references/specification.md). TOML owns names, tokens,
font/asset references, application requirements, approval, and unresolved decisions.
Markdown owns context and reasoning, referring to those IDs rather than duplicating facts.
Update the specification first when a structured decision changes. Increment its revision,
log the affected IDs, invalidate superseded approvals, and rebuild dependent outputs.
Conflicts with older prose are surfaced and resolved, never silently chosen away.

The optional Python 3.12+ standard-library helper validates a specification and exports
an intentionally plain, editable review sheet, CSS tokens, a generated Markdown brief,
and a fingerprint manifest. It is a starting point, not a brand designer or a production
mockup engine. It does not call models, fetch fonts, run project hooks, or publish anything.

```sh
python3 scripts/brand.py validate path/to/brand.toml
python3 scripts/brand.py render path/to/brand.toml --output path/to/new-review
python3 scripts/brand.py check path/to/brand.toml --output path/to/new-review
```

Render into a new directory; never overwrite hand-edited exports. See
[usage and installation](references/usage.md) and the complete
[Relay repair-studio example](examples/relay/workflow.md). The contract leaves stable IDs,
relative assets, font axes/features, and dependency fingerprints for a future Typesetter;
no font manager, hosted service, or interactive design application is implemented.

## Boundaries

Read [licensing](references/licensing.md) before distributing supplied assets or fonts.
Possession or purchase is not proof of redistribution rights. Generated lettering in a
mockup is illustrative; authoritative wordmarks use actual type. Preliminary naming
searches are not legal clearance. Unresolved working names may proceed when documented.
References inform original work, not default identities to copy. Do not assume publishing,
committing, installing tools, or opening remote services is authorized by a design brief.
Read [reference-project lessons](references/reference-project.md) for the observed workflow,
and [evaluation scenarios](references/evaluation.md) when evaluating this skill.
