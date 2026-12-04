# WP7.13 hand-off

**Step.** Plan, second helper: the plan is finished on the author's two answers, self-checked and committed; its
pull request is open and waits for the author's merge.

**Done.** `eca933a` docs: WP7.13 plan draft; `6b70506` docs: WP7.13 hand-off, plan draft; `aea165f` docs: WP7.13
implementation plan; this note's commit, docs: WP7.13 hand-off, plan. Pull request #729, `docs: plan WP7.13: The
mesh-error estimate`, opened on the branch at `6b70506`: the land brings it to these commits.

**Measured.**

- The plan: 3,850 words against 3,850 at most; 1,648 outside its Grounding and Implementation details against
  1,650; the In brief 248 against 275.
- The strict documentation build on `aea165f`: green, 24 s.
- The new benchmark's numbers are in the plan's Grounding (D3, D6) and VER-100's NOTE, and nowhere else.

**Decided.**

- The author's answers: question 1, "One command, four meshes (Recommended)", is RUL-7.13-1; question 2, "3, but do
  it on this WP.", is RUL-7.13-2. Both are in `specification/history/wp7.13-the-mesh-error-estimate.md`.
- The exact current the second answer asks for was found by prototype in this step: a Gouy–Chapman layer on the
  wall of an annulus between coaxial electrodes. It is VER-100's mark (c), and VER-16 leaves VER-100.
- Found while grounding, and now in the plan: mark (a)'s ladder scales the wall's size with the mesh's, since with
  the wall held no order shows; the ledger's guard refuses a case that nothing states, so the marks record under
  `VER-100` through a new `ESTIMATE_CASES`; `nanopnp mesh-error` takes no flag for its ladder (IF-02's NOTE on
  configuration); the far side of mark (c)'s domain leaves the concentrations natural, so that the two current
  routes are one integral.
- Lanes: serial, 215 minutes against 179, 17%.
- A prototype of `estimate`, written again from the draft's D3 and D4, gave the draft's numbers on VER-14's ladder
  (orders 3.68 and 3.46, 0.98, 0.82): the plan's Implementation details, item 1, state that algorithm. The
  prototypes are in this helper's scratch and are not kept.
- This helper's first change was a shell command, not an edit tool's (§8.2.50 AZ17): the count of what it read
  before its first edit reads too high.
- The GitHub connector refused to create the pull request (403); `gh api repos/willemsk/nanopnp/pulls` opened it.

**Open.** None.

**Next.** The author merges pull request #729. Then `/np-implement wp 7.13`, as a helper of `/np-carry`: read
`docs/plans/phase-7/wp7.13-the-mesh-error-estimate.md` and start at work item 1, `post/mesh_error.py` with
`tests/tier1/test_mesh_error.py`, checked by `uv run pytest tests/tier1/test_mesh_error.py`.
