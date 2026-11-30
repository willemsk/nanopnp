# WP6.18 hand-off

## Step

Implement, item 3 of [the plan](wp6.18-the-flow-in-3d.md): its code is committed and `[coarse]` passes in the
foreground; `[fine]`, under `slow`, waits on the `RUN` this hand-back asks for. Item 3 is not ticked.

## Done

- `96f7bb0` `test: share VER-14's Stokes builder over mesh, measure and velocity space (WP6.18 item 1)`;
  `2c92949` its tick.
- `6fee488` `test: VER-86, Rice and Whitehead's profile on a 3D tube (WP6.18 item 2)`, with its Outcome;
  `db7bf50` its tick.
- `73faa68` `test: VER-87, a charged pore's flow in 3D against its axisymmetric twin (WP6.18 item 3)`, with the
  `[coarse]` half of its Outcome; this note's commit after it.

## Measured

- `[thick]` 1.1 s, `[thin]` 16.3 s; `[coarse]` 55 s and the twin's fixture 10 s: about 83 s of one worker on
  every push. The numbers themselves are in items 2's and 3's Outcomes.

## Decided

- The `RUN` names the `[fine]` node alone rather than the whole file under `--slow`, and adds
  `-o log_cli=true --log-cli-level=INFO` so that the log holds the test's line of numbers: the plan's command,
  without them, prints nothing of a passing test. The rest of the file is the land's.
- The twin test also asserts that both solves report the ions `Na+` and `Cl-`, so that an empty `currents_A`
  cannot pass the per-ion loop vacuously.
- The tests import `AXISYMMETRIC` from `nanopnp.numerics.measures` for the twin; `test_electroosmosis` keeps its
  own, element order 2, for VER-14's mesh.

## Open

None.

## Next

Read the `RUN`'s log, `/home/user/nanopnp/.git/wp6.18/slow.log`, whose path the prompt gives. Its `INFO` line for
`wall 0.25 nm` holds the unknowns, Newton iterations, routes and the four differences, and `--durations` the time;
the plan's *Grounding* expects +0.11 %, +0.11 %, +0.12 % and −0.14 %, 177 s and 2.6 GiB. If it passed, replace
"`[fine]`: to come from the `RUN`." in item 3's Outcome in `docs/plans/phase-6/wp6.18-the-flow-in-3d.md` with
its numbers, commit as `docs: WP6.18 item 3, the fine twin's numbers`, tick item 3 in its own commit, then items 4
and 5. If it failed, the failure is the item's: read the steward's *Tier 2 failures* and slacken nothing.
