# WP8.27 hand-off, item 12's collect

**Step.** Implement: items 1 to 11 built and ticked. Item 12's round 1 is collected (`/np-gui collect` step 2 done):
the record is `docs/design/reviews/2026-12-21-continuum-physics.md`, with every card disposed of except `label-cut`,
whose way of making room is put to the author (step 3). Item 12 is not ticked.

**Done.** `9e560f7e feat: act on WP8.27's round-1 marks` (the grip's text, *Edges*, the set's text box, Variable names'
units, the review record, the design document's Region and WB-130 rows and the plugins guide's choosers);
`docs: WP8.27 hand-off, item 12's collect` (this note).

**Measured.**

- `render_workbench.py --kit` over copies of the two states files without `measures` (in
  `<git common dir>/wp8.27/render-r1b/`): `mesh-quality`, `region-places`, `electrolyte-own`, `names` and
  `electrolyte-folded`, K1 0 of 10 runs failing, no page error.
- `tests/gui/suites/test_gui_continuum.py`, `test_gui_physics.py` and `tests/gui/views/test_gui_views_map.py`: 60
  passed in 150 s (with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`,
  as Playwright's own build 1255 is absent). `tests/tier1/gui/test_gui_physics_side.py` and
  `test_gui_continuum_side.py`: 70 passed.
- Electrolyte's form at 232 px: the label column is 64 px, and the boxes' column is 134 px; *Concentration* needs
  about 85 px (read off the shot).

**Decided.**

- Round 1's rows came from the main session as JSON: nine `keep`, `worst-zoom` and `set-name-cut` `leave it` (left
  as they stand), and the rest as the record says.
- Variable names' units moved from beside the name box to the row's line (*c_Na, mol/m³*), which mends that half of
  `label-cut` whatever rule the author picks.
- `label-cut`'s note states a rule for every form, so after the merge, a chore folds the chosen rule into
  `docs/design/workbench.md` and the GUI reviewer's checklist (RUL-p801-5). It joins REV-8.26-3, which renames
  labels that are too long and extends the `cut` mark to labels.

**Open.** The question handed back is the `ASK` in this step's hand-back: "How should a form make room for a label
longer than its column?"

**Next.** Build the rule the author picks, in `web/src/frame/Form.tsx` (`FormView`) and `web/src/frame/frame.css`
(`.np-FieldHead`). For *Labels above their boxes*, measure each `.np-FieldHead > .np-Label`'s min-content width
when the form resizes. Where the widest one is wider than the label column, set `data-labels-above` on `.np-Form`,
and stand every `.np-FieldHead` of that form in one column. Run `uv run just web`, shoot `electrolyte-folded`,
`electrolyte-own`, `region-places` and Molecular's `view` again, and run `tests/gui/frame/` and the three browser
files above with `NANOPNP_REQUIRE_BROWSER=1`. Then fill `label-cut`'s *Disposition* and the paragraphs in the
record. Name the RUL-p801-5 chore in the record and in `current.md`, tick item 12, and go on to the finish
(`.claude/skills/np-implement/finish.md`).
