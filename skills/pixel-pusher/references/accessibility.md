# Make the work usable

Test the functional presentation separately from the art direction. Readable labels,
heading order, semantic links/buttons, keyboard focus, skip navigation, and useful alt text
matter even on a visual deck. Mark decorative repeats as decorative. Explain informative
mockups in alt text/captions without narrating every shape. Don't encode status by color alone.

Measure text contrast in the actual used foreground/background pair: WCAG AA targets are
4.5:1 for normal text, 3:1 for large text and essential non-text UI. A token's contrast alone
does not prove the rendered page accessible; opacity, overlays, states, font size/weight,
and hover/focus matter. Log exceptions and fix functional text first. Avoid relying on
wordmark exceptions for navigation or body text. Check zoom, reflow around 320–390 CSS px,
line lengths, keyboard reachability, and reduced-motion preferences.

If themes are requested, distinguish presentation surfaces from physical material colors.
Do not recolor a cream shirt or invert every photograph to make dark mode. Respect the
chosen default, persist a preference when appropriate, and test both states and print.
Don't make all projects dark merely because a reference did so.

Inspect with rendering/browser tools when available; report NOT REVIEWED when unavailable.
Do not resize the user's browser window as a side effect of QA. Use a separate headless
context or temporary frames. Automated checks support but do not replace visual review or
an accessibility audit. Never claim certification from a screenshot or contrast calculator.
