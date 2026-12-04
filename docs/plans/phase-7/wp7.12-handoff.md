# WP7.12 hand-off

**Step.** Plan, finished: the plan is committed with its rulings and amendments; its pull request is #726. The
author approves it by merging; the build then starts from `main`.

**Done.** `f2d77e1` docs: WP7.12 plan draft; `1588a7b` docs: WP7.12 hand-off, plan draft; this step's commit,
docs: WP7.12 implementation plan, with this note.

**Measured.** Each fit of `willems2020_nacl` at 1 M on `polynomial()`'s concentrations, wall part saturated, ranges
over at least 3.0 × 10⁻³ of its largest value (`ϱ`), in the plan's Grounding. Plan cost: about 0.8 agent hours over
the two helpers.

**Decided.**

- The author's answers: "Stored, checked each push (Recommended)", "Second order, as measured (Recommended)",
  "Yes, in this package (Recommended)": RUL-7.12-1 to RUL-7.12-3, in
  `specification/history/wp7.12-the-verification-ledger.md`.
- Lanes judged serial: 185 minutes against 159, 14% saved (D8).
- The ledger file's `commit` is the `HEAD` it was recorded on, before the commit that holds it; the page says so.

**Open.** None.

**Next.** After the plan's merge, `/np-carry wp 7.12` implements from `main`: read
`docs/plans/phase-7/wp7.12-the-verification-ledger.md`, then item 1. First command:
`uv run .claude/scripts/clause.py FR-45`.
