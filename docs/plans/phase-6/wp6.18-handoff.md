# WP6.18 hand-off

## Step

Implement, at item 5 of [the plan](wp6.18-the-flow-in-3d.md), the records. Items 1 to 4 are ticked; item 4, the
compaction checkpoint, ended the last helper.

## Done

- `96f7bb0` `test: share VER-14's Stokes builder over mesh, measure and velocity space (WP6.18 item 1)`.
- `6fee488` `test: VER-86, Rice and Whitehead's profile on a 3D tube (WP6.18 item 2)`.
- `73faa68` `test: VER-87, a charged pore's flow in 3D against its axisymmetric twin (WP6.18 item 3)`.
- `0d87e21` `docs: WP6.18 item 3, the fine twin's numbers`; `e8fbe40` and `dc47ab8` tick items 3 and 4.

## Measured

- `[fine]` by the `RUN` (log `/home/user/nanopnp/.git/wp6.18/slow.log`): 255,246 unknowns, 6 Newton iterations,
  routes within 2.44 × 10⁻¹⁵; total current +0.115 %, Na⁺ +0.109 %, Cl⁻ +0.119 %, flow rate −0.140 %; the call
  212.85 s, the twin's fixture 10.66 s, the run 223.88 s. No peak memory was taken.
- Per push: `[thick]` 1.1 s, `[thin]` 16.3 s, `[coarse]` 55 s and the fixture 10 s, about 83 s of one worker.
- The plan stage, for the PR's **Measured**: "1 session, 2 sub-agents, 0.8 agent hours, 3 touches;
  claude-fable-5-2 0.14 M out, 14 M cached, claude-opus-5-5 0.01 M out, 2 M cached".

## Decided

- The `RUN` named the `[fine]` node alone, with `-o log_cli=true --log-cli-level=INFO`, so that its log holds
  the test's line of numbers.
- The twin test also asserts that both solves report the ions `Na+` and `Cl-`, so that an empty `currents_A`
  cannot pass the per-ion loop vacuously.
- The tests import `AXISYMMETRIC` from `nanopnp.numerics.measures` for the twin; `test_electroosmosis` keeps its
  own, element order 2, for VER-14's mesh.
- `[fine]` took 213 s against *Grounding*'s 177 s for the solve; the records (D7's row, VER-87's NOTE, the
  knowledge page) state the measured time where they give one.

## Open

None.

## Next

Start item 5 of `docs/plans/phase-6/wp6.18-the-flow-in-3d.md`: set its task `in_progress`, then write the records
its *Implementation details* list, beginning with VER-86's and VER-87's NOTEs in
`specification/07-verification/03-tier-2.md` (`uv run .claude/scripts/clause.py VER-87`), with items 2's and 3's
Outcome numbers. Per `finish.md`, the changelog entry goes to `changelog.d/wp6.18.md` and the knowledge line to
`knowledge/log.d/2026-11-30-wp6.18.md`, neither `CHANGELOG.md` nor `knowledge/log.md`. Then `uv run just docs`,
commit, tick item 5, and open the package's PR by `.claude/workflow/finish.md`, with the plan stage's
**Measured** line above.
