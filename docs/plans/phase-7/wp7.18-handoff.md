# WP7.18 hand-off

## Step

Plan, finished by the second helper (Opus 5.5 at high): the plan is committed, its self-check run, its PR opened, #698.

## Done

- `b56f601` `docs: WP7.18 plan draft`.
- `docs: WP7.18 implementation plan`: the plan finished, the ruling record and its `.holds.yaml`, the
  specification amended (§3.1's NOTE, §5.3.1, §5.2's stage-9 row, §5.3's formats, IF-03, VER-47, VER-93 born,
  Appendix A's IF-03 and FR-39), REV-7.18-1, the Phase 7 plan's entry, row 15, its supply and verification rows
  and its In brief's call, `phase-7-record.md`, the stream's `current.md`.

## Measured

- 3,023 words in the plan; 1,647 outside Grounding and Implementation details (cap 1,650); 477 in
  Implementation details (cap 1,100); 226 in the In brief (cap 275).
- `uv run just docs`: green, 12.5 s.
- `decisions.py --check`: green.

## Decided

- The author answered both questions with the recommendation: RUL-7.18-1 (`physics.names` in the physics block,
  any case) and RUL-7.18-2 (a formula over two runs in the first run's names).
- Added by this helper, decided by the plan (D4): a run folder's key adds `physics.names` where it is not empty,
  as it adds extensions, so a renamed case built in memory does not overwrite its twin's `case.yaml`; grounded in
  `pipeline/run.py:_run_key` and `_walk`. VER-93 (g) checks it.
- The specification's own `v0.6` identifiers moved to `v0.8` in this commit; the build's sweep skips
  `specification/`.

## Open

None.

## Next

The plan's PR waits on the author's merge. After it, `/np-carry wp 7.18` starts the build from `main`: read
`docs/plans/phase-7/wp7.18-a-fields-name-in-the-physics-model.md` and begin at work item 1.
