# WP7.15 hand-off

**Step.** Implement, at item 6: items 1 to 5 are ticked, item 5 the compaction checkpoint. Mark 1 missed, so item 6
does not run and item 7 takes its miss branch.

**Done.** `c66297e` feat: the trial's path through the continuation ladder (WP7.15 item 1); `dfd85ce` feat: a bound on
a number-stability update (WP7.15 item 2); `5c1f0d7` test: the continuation trial at the envelope's corners (WP7.15
item 3); `6c3a694` test: the protein pore's legs each in their own workspace (WP7.15 item 3); `3f2f262` test: the
continuation trial's records written (WP7.15 item 3); `7355a18` docs: mark 1 of the continuation trial missed
(WP7.15 item 4); `9d1c38b` docs: WP7.15 compaction checkpoint (WP7.15 item 5); this note's commit, docs: WP7.15
hand-off, implement item 5 checkpoint.

**Measured.** For the PR's Measured, as the main session gave it: "Measured (plan): 1 session, 2 sub-agents, 0.7
agent hours, 4 touches; claude-fable-5-2 0.08 M out, 10 M cached, claude-opus-5-5 0.06 M out, 11 M cached". The
trial's two `RUN`s: 860 s (32 records, `-n 4`) and 356 s (the protein pore's 8). The corner table is item 4's
Outcome in the plan.

**Decided.**

- The kept test's corners: NUM-18's ladder (`build`) converged at all four tube corners at −0.05 C/m² (item 4's
  table), so `test_fr17_the_four_corners_converge_at_the_hard_wall_charge` keeps all four `CORNERS`.
- The miss's number for NUM-18's trial NOTE: the trial's path is refused on `7-salt-5M` at the tube's 5 M corners at
  −0.05 C/m², packing fraction Φ = 1.0006 at r = 2 nm, z = ±5.725 nm; elsewhere it ends on the ladder's state within
  2.0 × 10⁻¹² relative.
- The fold's bound (item 2) stays on the miss: D6 deletes only the keyword and its path.
- REV-7.15-1 to -3 hold the three protein-pore corners NUM-18's ladder fails.

**Open.** None.

**Next.** In `docs/plans/phase-7/wp7.15-the-continuation-trial.md`, tick item 6 with the line `> **Outcome — not run:
mark 1 missed (D6).**` and delete its task. Then item 7's miss branch, in the plan's *Implementation details*, item 7:

- `src/nanopnp/solve/continuation.py`: delete `corrections_at` and its path; `tests/tier1/test_continuation.py`:
  delete item 1's tests of it.
- NUM-18's trial NOTE (`specification/06-numerics.md`, about line 393, `uv run .claude/scripts/clause.py NUM-18`)
  states the miss and its number above, in the present tense.
- Delete `tests/tier2/test_continuation_trial.py`. Add the `slow` kept test to `tests/tier2/test_envelope.py`,
  parametrised over the four `CORNERS`, at `HARD_CORNER_SURFACE_CHARGE_C_M2`, the wall `min(0.035,
  debye_length_nm(c) / 5)`, NUM-18's ladder, asserting it returns.
- Run `uv run pytest tests/tier1/test_continuation.py tests/tier1/test_model_interface.py
  tests/tier1/test_stability_golden.py tests/tier1/test_number_stability_file.py tests/tier2/test_ladder.py`; commit
  item 7 unticked; hand back `RUN`: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 uv run pytest --slow
  -n 4 -q -k four_corners tests/tier2/test_envelope.py > "$(git rev-parse --absolute-git-dir)/trial/kept.log" 2>&1;
  echo "exit $?" >> …/kept.log`. Item 7 ticks when that log ends `exit 0`; then item 8.
