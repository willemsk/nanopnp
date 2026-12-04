# WP7.11 hand-off

## Step

Implement, item 9: its test is written and committed; its `RUN` is handed back. Items 1 to 8 are ticked; items 9
and 10 are left.

## Done

- `6873497` test: measure the polar hydrogens' aliasing on a finer grid (WP7.11 item 9).
- This note's commit, `docs: WP7.11 hand-off, item 9`.

## Measured

- None yet: the `RUN`'s log holds item 9's numbers.

## Decided

- The test is `tests/tier2/test_density_2wcd.py::test_ver49_aliased_polar_hydrogens_move_the_2wcd_profile_within_the_simplify_tolerance`,
  `slow` (and `nightly` by the module). Its store is `seeded_protonated_2wcd`, so the protonation and the
  as-loaded 0.05 nm contour come from the session's seeds. It logs, per walk, the vertex count, the density's
  hydrogen count and the stage times, then one line `2WCD profile moved from 0.050 to 0.025 nm: protonated
  <d> nm, as loaded <d> nm, excess <d> nm against 0.020 nm`, and asserts the excess at most 0.02 nm.
- Earlier: the join already wrote item 10's records but REV-182 (six review items `fixed`,
  `changelog.d/wp7.11.md`, `knowledge/log.d/2026-12-04-wp7.11.md`); Appendix A needed no edit.

## Open

None.

## Next

Read the `RUN`'s log (`<git dir>/wp7.11-polar.log`) for the line `2WCD profile moved from`.

- It passed: write its numbers (both distances, the excess, the 0.025 nm walks' stage times) into
  `knowledge/04-clya-geometry-and-charge/14-pdb2pqrs-residue-and-hydrogen-names-and-the-protonated-density.md` as a
  bullet marked `[tested: tests/tier2/test_density_2wcd.py::test_ver49_aliased_polar_hydrogens_move_the_2wcd_profile_within_the_simplify_tolerance]`;
  tick item 9 in `docs/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md` with an Outcome; then item
  10: set `docs/project/review/REV-182.md` `status: fixed` with a **Fixed** paragraph naming the measurement; add
  REV-182 to `changelog.d/wp7.11.md` and the log note where they list the closed items; commit, tick item 10, and
  go on as `np-implement/wp.md` says after the last item.
- It failed D9's mark, or did not run: hand back `ASK` with the numbers (RUL-P7.1-8: a miss goes to the author
  before the merge).
