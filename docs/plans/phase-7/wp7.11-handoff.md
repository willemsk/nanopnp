# WP7.11 hand-off

## Step

Plan, finished: the rulings are recorded, the specification amended, the self-check run and the plan's pull
request opened. The plan awaits the author's merge; the build follows it.

## Done

- `03cf7c7 docs: WP7.11 plan draft`.
- `docs: WP7.11 implementation plan`: RUL-7.11-1 to RUL-7.11-3 in
  `specification/history/wp7.11-the-tolerances-argued-and-the-exports.md` with its `.holds.yaml`; IF-07 and its
  NOTE, §3.1's NOTE, §5.3.3's NOTE, §5.2's stage 12 row, VER-96 (Tier 1), VER-97 (Tier 2, with its NOTE), the
  FR-28 and IF-07 rows of Appendix A; the phase plan's status line, WP7.11 entry, supplies and verification rows,
  the old text in `phase-7-record.md`; `current.md`; the plan's status, decisions D3, D5, D8, verification rows
  and item 10.

## Measured

- The plan: 3,342 words of 3,850; 1,037 in Grounding, 665 of 1,100 in Implementation details, 1,640 of 1,650
  outside; 257 of 275 in the In brief.

## Decided

- The author took each recommendation: a ten-node set exports as `.vtu` with a `.json` (RUL-7.11-1); each run
  records `wall_current_A` and states its share, gating nothing (RUL-7.11-2); the author opens three files in
  ParaView after the build, REV-285 staying `accepted` until then (RUL-7.11-3).
- Opus 5.5 at high effort finished the plan, chosen by the author.
- VER-96 (e) asserts the closed form alone; a mesh with no `wall` recording none is stated in §3.1's NOTE and not
  tested.
- `test_run_export.py` takes its run as `tests/tier1/test_results.py:walked` does; `test_wall_current.py` loads
  example 02's `epnpns.case.yaml` as `tests/tier2/test_guard_numbers.py` does.

## Open

None.

## Next

After the author merges the plan's pull request: `/np-implement wp 7.11` from `main`, reading
`docs/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md`, its item 1 first, in lanes A and B as D10
says (`.claude/workflow/lanes.md`, *The fan-out*).
