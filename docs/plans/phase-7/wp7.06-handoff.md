# WP7.06 hand-off

## Step

Plan, second helper (Fable 5.2 at high): the plan is finished on the code at `078128e` and self-checked; it
waits for the author's merge of its pull request, `docs: plan WP7.06: The shell's numbers into the library`.

## Done

- `59e46e8` `docs: WP7.06 plan draft`, by the first helper.
- `docs: WP7.06 implementation plan`, this helper's one commit: the plan,
  `wp7.06-the-shells-numbers-into-the-library.md` beside this note; the ruling record
  `specification/history/wp7.06-the-shells-numbers-into-the-library.md` with its `.holds.yaml` (RUL-7.06-1,
  RUL-7.06-2); §8.1's GUI increment for Phase 7 and §5.1's row of `post/`; the Phase 7 plan's WP7.06 entry, its
  verification row and criterion 5, the replaced text in `phase-7-record.md`; `current.md`;
  `docs/project/review/REV-7.06-1.md`.

## Measured

- 5 × 10⁻¹⁵: the largest relative difference between a scene's sampled extremes (`funcmin`, `funcmax` of
  `ngsolve.webgui.Draw(...).GetData()`) and the extremes of the same scalar field's nodal array in
  `post.export.fields_of`, on `tests/tier1/test_field_read.py:_run()`, primitive, logarithmic and at order 3.
- −0.7087 and 1.2954 m/s: the velocity scene's extremes, the least and greatest of its two components.
- 124 and 85: the elements of that mesh and of its fluid, equal to the cell counts of `fields.whole` and
  `fields.fluid`.
- 3,505 words in the plan: 1,217 in Grounding, 472 in Implementation details, 1,816 outside both, against 1,650;
  264 in the In brief.

## Decided

- The author answered question 1 with "The list and the 3D scenes", beyond the recommendation (RUL-7.06-1), and
  question 2 with "One rule (Recommended)" (RUL-7.06-2), and picked Fable 5.2 at high effort for this helper.
- The scenes' design is the plan's (D9): `post/scenes.py` takes a restored solution or a deployed coefficient and
  returns the scene's data; the render child keeps the run's state, the `restore` call, the fixed range and the
  files. `gui/render.py` then imports no backend; `gui` stays in VER-65's set through `gui/web/selftest.py`.
- The words outside Grounding and Implementation details exceed their cap by 166: RUL-7.06-1 added a decision, a
  work item and a verification row. The plan's total is within its cap. Nothing was dropped to fit, and no split
  was proposed, the author having put the scenes in this package.
- No screen sends a charge request without `elements`, so the 3D charge scene is drawn by a test alone:
  REV-7.06-1, deferred to WP7.07's sweep.
- The self-check found three things, fixed in the plan: the draft's D4 lacked "decided by the plan";
  `test_deployed.py` could not take `_volumes_m3` from `test_meso_charge.py`, which imports `gui`, so the helper
  moves; §5.1's row of `post/` did not name what the package adds.
- `current.md` said WP7.18 awaited its merge; `main` holds it, and the page now says merged.

## Open

None.

## Next

The author merges the plan's pull request. Then the build: restart the branch from `origin/main`
(`git checkout -B claude/np-carry-wp-706-yo5l3d origin/main`), read
`docs/plans/phase-7/wp7.06-the-shells-numbers-into-the-library.md`, and start at work item 1 as
`.claude/skills/np-implement/wp.md` says; the first land takes `--lease` with the sha last pushed.
