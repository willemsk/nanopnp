# WP8.27 hand-off, the finish

**Step.** Implement is finished: all 12 items are built and ticked, the records are delivered, and the PR's title and
body are written to `<git common dir>/np-pr-title` and `np-pr.md` for the main session to open after the land. The
next step is `/np-ship wp 8.27`.

**Done.** `ca293eed feat: stand a form's labels above their boxes where one would be cut (WP8.27 item 12)`;
`15ed508e docs: tick WP8.27 item 12`; `da3d9543 docs: WP8.27 delivered, its plans and position page`;
`docs: WP8.27 hand-off, the finish` (this note).

**Measured.**

- `render_workbench.py --kit … --only k1,cut` (in `<git common dir>/wp8.27/render-r2/`) over Physics' `electrolyte`,
  `electrolyte-folded`, `electrolyte-own`, `names`, `equations` and `conditions`, Continuum's `region`,
  `region-places` and `mesh`, and Molecular's `view` and `prepare`: K1 0 of 22 runs failing, `cut` 0 of 44, no page
  error.
- Browser files `tests/gui/frame/`, `test_gui_continuum.py`, `test_gui_physics.py`, `test_gui_molecular.py` and
  `test_gui_views_map.py`: 179 passed in 354 s on four workers (`NANOPNP_CHROMIUM` set to
  `/opt/pw-browsers/chromium_headless_shell-1243/…`).
- The static Tier 1 checks (VER-88, VER-61, VER-45): 38 passed. The `records` tests: 7 passed.

**Decided.**

- The author answered "Long labels" with "Labels above their boxes (Recommended)". `FormView` measures each
  `.np-FieldHead > .np-Label` with the labels beside their boxes, on mount, on a width change (a `ResizeObserver` on
  an empty ruler div, so the move of the labels never re-triggers it) and on a content or fold change (a
  `MutationObserver`). Where one label overflows, it sets `data-labels-above` on `.np-Form`, and every field head
  then stands in one column. Equations, Electrolyte, Region and Molecular's View stack; Variable names stays beside.
- The new browser test `test_a_form_stands_its_labels_above_their_boxes_exactly_where_one_beside_would_be_cut` checks
  every Physics tool. It measures each label's text by a `Range`, a route independent of the code's `scrollWidth`.
  The label's screen-reader text of the changed mark is left out of the measure.
- The rule's chore is REV-8.26-3's, reworded: after the merge it folds the rule into `docs/design/workbench.md`,
  amending WB-79's "labels sit inline beside their controls", and into the GUI reviewer's checklist, and it extends
  `kit.cjs`'s `cut` mark to labels (RUL-p801-5).
- The branch is behind `main` by ten commits (the library round's records and the Phase 8 amendment), so the land
  goes `--onto-main`.

**Open.** None.

**Next.** The main session lands with `just land --onto-main` and opens the PR from `np-pr-title` and `np-pr.md`.
Then start `/np-ship wp 8.27` on Opus 5.5 at high (RUL-p927-6), beginning at `.claude/skills/np-ship/wp.md` §0.
