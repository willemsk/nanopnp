# WP7.15 hand-off

**Step.** Implement, at item 7: items 1 to 6 are ticked, item 6 `not run` (mark 1 missed, D6). Item 7's miss branch
is committed and waits on the kept test's `RUN`; item 7 stays unticked until that log ends `exit 0`.

**Done.** `c66297e` feat: the trial's path through the continuation ladder (WP7.15 item 1); `dfd85ce` feat: a bound on
a number-stability update (WP7.15 item 2); `5c1f0d7`, `6c3a694`, `3f2f262` (item 3's tests); `7355a18` docs: mark 1
of the continuation trial missed (WP7.15 item 4); `9d1c38b` docs: WP7.15 compaction checkpoint (WP7.15 item 5);
`eaccdca` the last hand-off; this step's commits: feat: NUM-18's ladder stands, the trial's path withdrawn (WP7.15
item 7), and docs: WP7.15 hand-off, implement item 7 kept test.

**Measured.** For the PR's Measured, as the main session gave them: "Measured (plan): 1 session, 2 sub-agents, 0.7
agent hours, 4 touches; claude-fable-5-2 0.08 M out, 10 M cached, claude-opus-5-5 0.06 M out, 11 M cached";
"Measured (implement, items 1 to 5): 1 session, 3 sub-agents, 0.9 agent hours, 0 touches; claude-opus-5-5 0.07 M out,
11 M cached". Reading, first window: items 1–3 helper 5,497 words of project text before the first edit; item 3
rerun helper 6,933; items 3–5 helper 10,534 (over the 10,000-word limit); items 6–7 helper about 6,500. The five item
7 test files: 87 passed in 7.8 s (`-n 4`).

**Decided.**

- Item 7's miss: `continuation.py` and `test_continuation.py` are back at `c66297e^` (the keyword, its path and
  item 1's three tests gone); the fold's bound (item 2) stays. `tests/tier2/test_continuation_trial.py` deleted.
- NUM-18's trial NOTE (`specification/06-numerics.md`) now states the miss in the present tense: the ladder stands,
  the path refused at the tube's 5 M corners at −0.05 C/m², Φ = 1.0006 at r = 2 nm, z = ±5.725 nm, elsewhere within
  2.0 × 10⁻¹² of the ladder; mark 2 not run, no pin moves.
- The kept test, `test_envelope.py::test_fr17_the_four_corners_converge_at_the_hard_wall_charge`, `slow`, over the
  module's new `CORNERS`, wall `min(CORNER_WALL_CAP_NM = 0.035, λ_D/5)`, the ladder's defaults (no `charge_steps` or
  `concentration_steps`, as item 3's `build` leg), asserting the last rung converged and the model is steric.
- The item 6 task is deleted; REV-7.15-1 to -3 hold the protein pore's three failed corners.

**Open.** None.

**Next.** Read the `RUN`'s log the main session names (`<git dir>/trial/kept.log`). If it ends `exit 0`: in
`docs/plans/phase-7/wp7.15-the-continuation-trial.md` tick item 7 with an Outcome line naming the four corners'
pass and the log's time, and go on to item 8 (the plan's work items: the concept in `knowledge/06-numerics-fem/`
with the corner table, `[tested: tests/tier2/test_envelope.py::test_fr17_the_four_corners_converge_at_the_hard_wall_charge]`;
`knowledge/log.d/`; `changelog.d/wp7.15.md`; `docs/project/review/REV-283.md` `fixed`; the phase plan's live line
and `docs/plans/phase-7/current.md`; `uv run just docs`), then commit and hand back with `land: yes`. If a corner
fails: the kept test drops no corner on its own (no test is weakened); hand back `ASK` with the failure, since item
4's records had all four converging.
