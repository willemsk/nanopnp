# WP7.12 hand-off

**Step.** Plan, first helper: the draft holds its `### Decisions` and `### Grounding`; three decisions are with
the author.

**Done.** `f2d77e1` docs: WP7.12 plan draft; this note's commit, docs: WP7.12 hand-off, plan draft.

**Measured.** In the draft's Grounding, and nowhere else.

**Decided.**

- The author chose Fable 5.2 at high effort, and "Lanes where they pay (Recommended)": judge D8 once the items
  are drafted (`.claude/workflow/lanes.md`). A likely split: the manufactured solutions (`validation/mms.py`,
  `tests/tier2/test_mms.py`) against the ledger's renderer and the other files' measurements, after a serial
  item for the `ledger` fixture; `tests/data/ledger.json` is written at the join.
- VER-97 is the highest identifier. The rulings are RUL-7.12-1 to RUL-7.12-3, in
  `specification/history/wp7.12-the-verification-ledger.md` with its `.holds.yaml`.
- Drafted, not in the plan yet: a test that takes the `ledger` fixture is marked `ledger` at collection;
  `uv run just ledger` runs `-m ledger` under `NANOPNP_RECORD_LEDGER`, refused under `CI`, and
  `pytest_terminal_summary` writes the file only when every measuring test passed. No measurement comes from a
  `slow` test. The guard extends `test_fr45_every_shipped_term_states_its_analytic_case`: each case a shipped
  term or `CORRECTION_CASES` states has a measurement, and no measurement names a case none states. The
  renderer is reviewed, not tested (N1).
- Out of scope: a measurement for an installed package's term. VER-22's force is in no model's list: no row.
- The plan's commit amends: VER-98 and VER-99 in Tier 2's table and Appendix A; FR-45's and VER-18's rows;
  PHY-23's NOTE (D5). D6 widens the phase entry: rewrite it and append to `phase-7-record.md`. The build sets
  REV-6.17-2 to `fixed` and writes a knowledge note on the decrement's order.
- Against a recommendation. Question 1, at each site build: `docs/scripts/generate.py` runs the measuring
  tests, the `docs` group gains pytest, no file is stored; refreshed at a close: D1 without the comparison.
  Question 2, rebuild first: stop, `/np-plan amend 7`; unverified: criterion 8 is missed and a review item
  carries it. Question 3, no or later: `Corrections` keeps VER-03, no VER-99; later opens REV-7.12-1.
- `docs/plans/phase-7/current.md` still reads WP7.11 as awaiting its merge; it merged as #724.

**Open.**

1. "The verification page will show, beside each term of the model, the test that proves it and the error that
   test measured. Today the page names the tests and shows no measured error, and the requirement says the page
   is generated from the tests without saying where its numbers are kept (FR-45). Where should the page's
   numbers come from?"
2. "Two optional terms, the dielectric decrement and the dielectric force (off by default; PHY-23), have no
   proof today. In the proof prototyped for this plan the potential and the flow converge at third order, like
   the rest of the model, but the ion concentrations at second order: halving the mesh divides their error by
   four, not eight. The phase plan proposed third order. The cause is how the term is built: it takes second
   derivatives of the potential. What should the proof require?"
3. "The model's corrections, how diffusion, mobility, viscosity, permittivity and density change with salt and
   near the wall, are proved today by their published values alone; no problem with a known answer is solved
   with them on. A review item left to this plan whether they need one (REV-6.17-2), and the phase plan names
   two new proofs, not this third. A prototype converges at third order in ten seconds and fails when any one
   correction is left out. Should the corrections get a solved proof?"

**Next.** Read `docs/plans/phase-7/wp7.12-the-verification-ledger.md`, then `.claude/skills/np-plan/rulings.md`.
Record the rulings, mark D1, D5 and D6 ruled, and write the rest from `.claude/skills/np-plan/wp.md`, *What to
write*. First command: `uv run .claude/scripts/clause.py FR-45`.
