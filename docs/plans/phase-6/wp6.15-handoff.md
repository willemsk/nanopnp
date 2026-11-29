# WP6.15 hand-off

**Step.** Plan, second helper of two: the plan is final and committed, its pull request is open, and the
manager's summary is handed back as `DONE`. The author's approval is pending.

**Done.**

- `718b402` docs: WP6.15 implementation plan ([the plan](wp6.15-the-iterative-solver.md); NUM-22 amended in
  `specification/06-numerics.md`; the ruling record `specification/history/65-*.md`, BO1; the Phase 6 plan, its
  record, `docs/plans/current.md`, the decisions page).
- [PR #423](https://github.com/willemsk/nanopnp/pull/423), `feat: WP6.15 — NUM-22's iterative solver, measured on
  the pore's 3D mesh`, opened at `5964f97`; the land brings it to this head.

**Measured.** The plan's *Grounding* holds every number. Words: 3,845 in all, 1,641 outside *Grounding* and
*Implementation details*, 779 in the latter, 273 in the In brief. No iterative solve ran at a rung.

**Decided.**

- The author answered D1 "Both parts now", against the recommendation (§8.2.65 BO1).
- The self-check ran on the plan before its commit and found nothing left open; a work package's plan has no
  review run.
- The draft's true-residual gate of 10⁻⁸ moved to 10⁻⁶: the second helper measured it at every Newton step, and
  it reaches 5.0 × 10⁻⁹ near convergence. The draft's `TwoLevelGmres` is `SplitGmres`.
- The draft's D7 and D8 are folded into D1 and the Execution brief, to hold the caps; nothing they said is lost.
- The planning scripts were in the session's scratchpad and are gone. The prototype they held is the plan's
  *Implementation details*, item 1, step for step.
- The branch is 10 commits behind `main` (chores under `.github/` and `docs/`; none touches `src/`). It was not
  rebased: the first helper that needs `main` rebases as the core's *Gate and push*, step 7, says, and hands
  back `land: lease <the sha last pushed>`.

**Open.** None. The plan waits for the author's approval.

**Next.** After the approval, the first helper of `/np-implement wp 6.15`:

1. Read `docs/plans/phase-6/wp6.15-the-iterative-solver.md`, then
   `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md` and `.claude/rules/python.md`.
2. Start at work item 1: write `src/nanopnp/numerics/iterative.py` with an edit tool, then the seam in
   `src/nanopnp/numerics/linear.py`, `src/nanopnp/numerics/newton.py` and
   `src/nanopnp/physics/coupled_model.py`, and `tests/tier1/test_iterative_solver.py` from the plan's
   *Verification* rows 1 and 2.
3. Run, in the foreground:
   `uv run pytest tests/tier1/test_iterative_solver.py tests/tier1/test_linear_solver.py tests/tier1/test_newton.py tests/tier1/test_backend_registries.py -q`.
   Commit the item, tick it with its sha, and go on to item 2 or hand back with `land: yes`.
4. Item 3 is a `RUN`: its script, its command and its log are in the plan's *Implementation details*.
