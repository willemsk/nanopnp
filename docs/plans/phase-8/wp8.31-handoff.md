# WP8.31 hand-off, plan draft

- **Step:** Plan, the draft: it ends at *Putting the decisions to the author* (`np-plan/wp.md`). The plan file holds
  its status line, the Execution brief's head, `### Decisions` (D1 to D11), `### Grounding`, a drafted
  `### Implementation details`, a sketch under `### Work items`, VER-119's points under `### Verification` and
  `### Out of scope`. It holds no In brief, no checklist and no executors yet.
- **Done:** `45ed11a` docs: WP8.31 plan draft.
- **Measured:** 23 ms, one run's staleness read with its case resolved again (the charged tube walked to its mesh).
  3,474 words, the draft; 1,644 of them outside `### Grounding` and `### Implementation details`, before the In
  brief and the checklist are written.
- **Decided:** Lanes where they pay, by the author. Fable 5.2 at high wrote the draft, for the package's signals.
  Close calls the plan decided, for the report: a run is stale by the case its models give now, not by its files'
  bytes; a parameter set's text counts and no other input's contents; the project file gains `renamed`; a fork keeps
  the key `variant_of`, one level deep, and AO3's two limits on a molecular variant go; the user's library and the
  presets are project folders; the command is `nanopnp model`. The draft has eleven decisions against about six,
  since the entry holds six capabilities and open decision 14 adds three.
- **Open:** Put to the author with this hand-back:
  1. "Where should your own library of models live on your computer?"
  2. "Which ready-made models should ship with nanopnp?"
  3. "When a model you took from your library or a preset has changed at its source, and you have also edited your
     copy, what should the offered update list?"
- **Next:** Read this note, then `docs/plans/phase-8/wp8.31-the-library-of-models.md`, then
  `.claude/skills/np-plan/rulings.md` and `write.md`. First action: create
  `specification/history/wp8.31-the-library-of-models.md` with RUL-8.31-1 to RUL-8.31-3 (D7, D8, D9, in the order
  asked) and its `.holds.yaml`, and rewrite those three rows to the answers, each ending `ruled by the author`. Then:
  1. Where the answer to question 3 is *Every difference from the source*: `origin` holds `sha256`, the digest of the
     source's values, in place of `values`; `Update.rows` are `(path, here, there)`; `take_update` records the new
     digest; change D9, the header's layout, the `Origin` and `Update` records and VER-119 (h).
  2. Where the answer to question 2 adds a starter pore: add `data/library/models/molecular/` and `continuum/` files
     to D8 and the presets' paragraph, the continuum one the pore of `examples/01-quickstart/quickstart.case.yaml`.
  3. Write the In brief, the checklist from the sketch (each amendment with its item), and D11 by
     `.claude/workflow/lanes.md`: the sketch's items 5 and 6 are the candidate lanes, item 1 their shared seam.
  4. Define VER-119 in `specification/07-verification/02-tier-1.md` and Appendix A's FR-50 row, moving the claims of
     the plan's *Verification* table into it, so that the plan's table shrinks to one row per test file. This, and
     the sketch becoming the checklist, must bring the words outside `### Grounding` and `### Implementation
     details` to 1,650 at most; if they cannot, put the cap to the author as WP8.27's plan did (RUL-8.27-1).
  5. Settle the Phase 8 plan's open decision 14 and its *What the author supplies* row, update
     `docs/plans/phase-8/current.md`, run `self-check.md`, and commit `docs: WP8.31 implementation plan`.
