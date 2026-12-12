# Relay — implementation brief

Generated from brand.toml revision 2; do not edit this derivative.

# Relay — execution brief

A fictional new household-repair studio. Begin with useful things passing onward,
not industrial bravado or fake heritage. Customers should understand the service
before interpreting a graphic motif.

The exact type, palette, name, copy, application requirements, and approval scope
live in brand.toml. Use `display` for the name; use functional system sans for labels.
`continuation` supports the name rather than replacing it. No mascot or photography
is needed for this selected study. New directions get separate briefs/specifications.

Deliver actual typeset specimens, palette, original editable motif, and a digital
review presentation. The sign and card requirements are captured, but their physical
supplier-scale proofs remain pending. System typography varies across machines;
inspect actual glyph loading before describing it as a final font selection.

Acceptance: one coherent direction; readable name/descriptor at narrow screen sizes;
readable foreground/background; relative assets; inspectable provenance and decisions.
The motif must support a single-ink drawing. A grayscale preview is not a print proof.

The working name remains unscreened. Do not imply a launched business, legal clearance,
or production-ready signage. The digital review is the complete deliverable of this
example, with those physical applications explicitly outside its completed scope.


## Authoritative structured decisions

```json
{
  "schema_version": 1,
  "revision": 2,
  "unresolved": [
    "Working name has not been screened.",
    "System font availability varies; check actual rendered glyphs.",
    "Physical sign and card proofs remain pending."
  ],
  "project": {
    "id": "relay",
    "name": "Relay",
    "descriptor": "Household repair studio",
    "audience": "Neighbors who want to keep useful things in service",
    "purpose": "Make skilled repair approachable",
    "brief": "direction.md",
    "history": "Fictional new studio; no invented founding date",
    "preserve": "Useful things passing onward",
    "remove": "Heroic workshop clichés"
  },
  "direction": {
    "name": "Worth keeping",
    "idea": "Useful things deserve another chapter.",
    "philosophy": "Skill without intimidation; care without preciousness.",
    "emotion": "Capable, calm, approachable",
    "graphic": "Open arcs suggest continuation; clear labels carry practical information",
    "illustration": "Not required for this selected study",
    "photography": "Not required for this selected study",
    "exclusions": [
      "Mascots",
      "Crossed tools",
      "Fake founding dates",
      "Promises every item is repairable"
    ]
  },
  "colors": {
    "surface": "#242637",
    "ink": "#F3EEE5",
    "accent": "#C7B9EC"
  },
  "fonts": [
    {
      "id": "display",
      "role": "display",
      "family": "Georgia",
      "kind": "system",
      "license": "Platform-provided; no files copied",
      "license_ref": "Confirm the actual selected font for final use",
      "web_embedding": "unknown",
      "redistribution": "unknown",
      "weight": 400,
      "style": "normal",
      "tracking": -0.03,
      "axes": {},
      "features": {}
    }
  ],
  "language": {
    "tagline": "Worth keeping.",
    "samples": [
      "Bring it by."
    ]
  },
  "applications": [
    {
      "id": "review",
      "name": "Review specimen",
      "requirements": [
        "Typeset the actual working name",
        "Establish real application constraints"
      ],
      "assets": []
    },
    {
      "id": "intake-card",
      "name": "Repair intake card",
      "requirements": [
        "Clear item/problem/contact labels",
        "Room for handwriting",
        "No unconfirmed prices or repair guarantees"
      ],
      "assets": [
        "continuation"
      ]
    },
    {
      "id": "door-sign",
      "name": "Door sign",
      "requirements": [
        "Readable name and descriptor independently of motif",
        "Proof at actual sign distance",
        "Single-ink production study pending"
      ],
      "assets": []
    }
  ],
  "approval": {
    "status": "approved",
    "revision": 2,
    "by": "Fictional example reviewer",
    "note": "Illustrative approval for a fictional study, not a real client approval or name clearance."
  },
  "naming": {
    "status": "not-checked",
    "note": "Working name only; no preliminary or legal clearance.",
    "sources": []
  },
  "assets": [
    {
      "id": "continuation",
      "path": "assets/continuation.svg",
      "kind": "pattern",
      "alt": "Two open arcs passing around a shared center",
      "status": "approved",
      "provenance": "Original deterministic geometry for this fictional example",
      "license": "MIT; same as this skill repository",
      "public_use": "permitted",
      "inputs": [
        "colors",
        "direction"
      ]
    }
  ]
}
```
