# Let the actual letters lead

Inventory supplied archives/directories before choosing a font. Inspect file metadata and
license documents where tooling exists: family, subfamily, format, glyph coverage, weight,
width, variable axes/ranges, OpenType features. Tools such as fontTools, fc-scan, or a browser
can help; they are optional, not installation prerequisites. Record what was inspected and
what remains unverified. Never infer glyph coverage from a filename alone.

Typeset the actual proposed name, descriptor, sample copy, numerals, punctuation, and any
required languages. Use local WOFF2 in CSS when permitted; otherwise an authorized desktop
renderer. Verify the font actually loaded (network result, computed styles, FontFace status,
visible glyph differences); CSS family declarations alone aren't proof. A fallback specimen
must say it is a fallback. Do not approximate a paid typeface using image generation.

Compare only the dimensions that help the current decision: uppercase/lowercase, specific
weights and widths, tracking, line height, optical kerning, stacked vs inline, ligatures,
and alternates. Preserve which cut was requested: Regular, Soft, Rough, and Condensed are
not interchangeable. Show distinctive repeated letters and awkward pairs at sign and label
sizes. Historical appropriateness is not sufficient if the actual word looks wrong.

Keep display and functional type roles separate where needed. Variable axes/features belong
in the specification, not an undocumented browser tweak. Validate axis names/ranges against
the actual font before rendering; the helper checks syntax, not font internals.

A request like “I hate those E's” is complete feedback. Log it, change that specimen,
compare in the same context, and preserve palette and unrelated approved artwork. Missing
font: locate supplied copies, ask for an available alternative or permission to use a
labeled fallback. Do not obtain unauthorized copies or silently substitute.
