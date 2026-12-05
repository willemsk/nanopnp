# WP7.15 hand-off

**Step.** Implement, at item 3: the trial file is committed; its `RUN` is handed back. Item 3 stays unticked until
the `RUN` has written every climb's record.

**Done.** `c66297e` feat: the trial's path through the continuation ladder (WP7.15 item 1); `dfd85ce` feat: a bound on
a number-stability update (WP7.15 item 2); `5c1f0d7` test: the continuation trial at the envelope's corners (WP7.15
item 3); this note's commit, docs: WP7.15 hand-off, implement item 3 run.

**Measured.** `tests/tier1/test_continuation.py`: 29 passed in 1.1 s (6 new). `tests/tier1/test_stability_golden.py`
with `test_number_stability_file.py`: 21 passed in 0.2 s (1 new). The trial file collects 12 tests: 8 tube corners
(3 legs each), 4 protein-pore corners (2 legs each).

**Decided.**

- The branch restarted from `origin/main` at `c5ad054`; the first land takes `--lease fc195486a3829483ee6f35653674c515eeb229cd`.
- The trial's records are named `tube-0.02-…`, `tube-0.05-…` and `2wcd-…`, as `<pore>-<c:g>M-<mV:+.0f>mV-<leg>.json`.
  The protein pore's record has `unknowns: null` and an added `elements` (the solve summary's mesh report holds no
  degree-of-freedom count). `quantities` holds `current_A`, `currents_A`, `transport_number`, `conductance_S`,
  `eof_m3_s`.
- The first change of this window was a shell edit, not an edit tool (AZ17): the window's reading count runs high.

**Open.** None.

**Next.** The `RUN` handed back writes `$G/records/*.json` and `$G/trial.log`, `G=/home/user/nanopnp/.git/trial`.
Read every record there (expect 32: 24 tube, 8 `2wcd`); then item 4 in
`docs/plans/phase-7/wp7.15-the-continuation-trial.md`: tick item 3, write the corner table (rungs, iterations,
smallest damping, seconds, the five quantities, route agreement, per pore, corner and leg) as the plan's
`> **Outcome — …**` under *Work items*, and a `docs/project/review/REV-7.15-<k>.md` for each corner the `build` leg
failed; judge mark 1 (every `target` tube leg converged; every `2wcd` `target` leg where `build` converged). Commit it
as item 4, then item 5's checkpoint (`.claude/skills/np-implement/finish.md`), then item 6 on a pass.
