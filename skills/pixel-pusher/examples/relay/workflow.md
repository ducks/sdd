# Relay: exploration to final digital review

A fictional repair studio demonstrates the full workflow without coffeehouse defaults,
commercial font binaries, image services, or a deployed application. Approvals below are
illustrative. A review presentation is the agreed final output, not a business launch.

1. **Explore:** “Make household repair feel capable, not intimidating.” Ask which everyday
   objects and first applications matter. Establish an intake card, sign, and digital review.
   Don't demand a business plan or invent a service guarantee.
2. **Name:** Discuss continuity and second use. Keep Relay provisional. No search is claimed;
   a real client would need relevant-industry/jurisdiction preliminary screening.
3. **Typeset:** Compare the actual name in locally available type. The hypothetical reviewer
   dislikes the heavier R. Preserve the palette and concept while changing the specimen.
   System Georgia is an honest demo constraint, not guaranteed identical cross-platform type.
4. **Direct:** Read direction.md plus brand.toml revision 2. One brief, one execution.
   Record the rejection and approved motif in decision-log.md. No unnecessary mascot.
5. **Execute/Present:** From the repository root:

   ```sh
   python3 skills/pixel-pusher/scripts/brand.py render skills/pixel-pusher/examples/relay/brand.toml --output /tmp/relay-review
   python3 skills/pixel-pusher/scripts/brand.py check skills/pixel-pusher/examples/relay/brand.toml --output /tmp/relay-review
   python3 -m http.server 8094 --bind 127.0.0.1 --directory /tmp/relay-review
   ```

   The output contains real type specimens, tokens, original SVG, application requirements,
   generated brief and fingerprints. Open http://127.0.0.1:8094/ when serving it. A maintained
   generated example lives at the repository root in examples/relay-review/.
6. **Critique/Iterate:** Check actual fonts, keyboard use, contrast, small/wide layouts and
   motif reproduction. If the R still feels wrong, change only `display` and dependents,
   increment revision, revise approval/log, and render to a fresh directory. `check` rejects
   the old export after source changes. Don't overwrite a customized presentation.

Final outcome: a self-contained digital review with scoped approval. Naming availability,
platform font availability, and physical proofs remain documented open decisions. The
source and generated artifacts are complete for this example's agreed review scope.
