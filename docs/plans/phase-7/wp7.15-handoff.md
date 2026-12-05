# WP7.15 hand-off

**Step.** Plan, finished: the rulings recorded, the plan written and self-checked; its PR waits on the author's merge.

**Done.** `bf33b37` docs: WP7.15 plan draft; `846494c` docs: WP7.15 hand-off, plan draft; `7129f1d` docs: WP7.15
implementation plan; this note's commit, docs: WP7.15 hand-off, plan finished.

**Measured.** Nothing was run. The plan holds about 3,320 words, 1,560 outside `### Grounding` and
`### Implementation details` (counted without table pipes), 606 in the details; its In brief 266.

**Decided.**

- The author took both recommendations: RUL-7.15-1 (the tube at two charges, eight corners; example 07's pore, four
  corners, where NUM-18's ladder converges) and RUL-7.15-2 (all seven ladder walks within 10⁻⁶, re-pinned together),
  in `specification/history/wp7.15-the-continuation-trial.md`.
- The trial's rungs carry their adopted names from item 1 on: `7-salt-<c>M`, `8-corrections`, `9-steric`, the two
  corrections' rungs at the last salt rung's salt.
- Found while finishing, not in the draft's Grounding: example 07's case reads `2wcd-prepared.pdb`, which its
  README's first command, example 06's `prepare.py`, writes. The plan's item 3 runs it with `run_tagged(…, only=…)`;
  `only` matches a whole argument.
- `current.md` now records WP7.14 as merged (`main` is at `a79bc43`), and its older bullets were shortened to keep
  the page under 500 words.

**Open.** None.

**Next.** After the author merges the plan's PR, `/np-carry wp 7.15` starts the build: the implement helper reads
`docs/plans/phase-7/wp7.15-the-continuation-trial.md` from `main` and begins at item 1, in
`src/nanopnp/solve/continuation.py:default_ladder`, then `uv run pytest tests/tier1/test_continuation.py`.
