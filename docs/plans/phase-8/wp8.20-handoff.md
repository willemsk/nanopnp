# WP8.20 hand-off

**Step:** implement. Items 1 to 5 are built and ticked; item 6 comes next.

**Done:**
- `e277294` feat: the suite bar of icons, one pane head and the sticky footer (WP8.20 item 5)
- `6c57ca0` docs: tick WP8.20 item 5, Wireframe A's bar, head and footer

**Measured:**
- `test_gui_frame.py` with the five suites' browser files: 112 passed in 300 s (`-n 4 --dist load`). The seven new
  (q) tests pass in 12 s.
- At 1280 × 800 with the panes at their defaults: suite bar 52 px, tree 188 px, properties 230 px, views ≥ 760 px;
  under *Focus* the views are ≥ 1,200 px.
- `test_error_base.py`, `test_layering.py`, `test_public_api.py`, `test_project.py`, `test_gui_frame_side.py`: 56
  passed (with `OMP_NUM_THREADS=1`).
- `render_workbench.py --only layouts boards`: 97 of 104 shots were clean, with no page error and no failed
  `contrast`, `nontext` or `targets` check. The 7 failed shots were the last `-2560` ones, cut off by a 290 s
  timeout. `uv run just web` still gives the nine `noDescendingSpecificity` warnings, which item 6 removes.

**Decided:**
- *Focus* is `FrameSizes.focus`, which overrides each pane's own fold, so a second press brings back every fold as
  it was. `store.ts:folds(frame)` gives the folds the frame draws. `setFrame(patch)` applies a fold or size; when it
  runs under *Focus*, it first keeps each fold *Focus* drew and turns *Focus* off, so Ctrl+B there shows the tree
  alone. `FrameSizes` (Python and TS) gains `properties_folded` and `focus`.
- The tree, when folded, is still drawn, `hidden`, so its states read continues. `Rail.tsx:useRowState` shares that
  read with the footer, which makes no read of its own. Pressing the shown suite's icon while the tree is folded
  unfolds the tree.
- React Aria's `Button` drops `aria-keyshortcuts`, so `ActivityBar.tsx:SuiteButton` writes it on the button itself
  (`Control+Alt+<n>`, from `commands.ts:ariaChordOf`).
- The footer (`.np-Footer`, `data-tool` set to its tool) holds every note marked `verdict`, shown by
  `FormNoteView`'s `shown={2}`, and the form's first `primary` action. When the tool has no verdict note, the footer
  shows the row's glyph and word instead. With none of these three, no footer is drawn. Selectors of the form
  `[data-tool='<id>'] …` still find what moved into the footer.
- `h3.np-ToolHead` is kept only where the pane lists more than one tool with no item selected (Analysis), so that
  the tools there stay apart. "Active view" is labelled only under an item's tool.
- The new widths exposed faults in two Meso views, fixed in item 5's commit. `map/furniture.ts:wrapWithin` now
  measures each line's width as it grows. `molecule/view.ts:FRONT_GRID` is now 17. VER-107 (g)'s clause and test
  now read *Build* in the footer. (j) opens the verdict's *Details*, and (k) compares the set of `data-tool` values.
- `render_workbench.py`'s `folded` box is now `.np-ActivityBar`.

**Open:** none.

**Next:** the main session lands these commits. The next helper then starts item 6. First it reads the plan's
*Item 6* details and D4, then `web/src/frame/App.tsx` (`drawnWidths`, the grid's `--np-rsep` and `--np-psep`) and
`frame.css`'s `@media (width < 960px)`. It runs `uv run just web` before any browser test. Item 6 adds (q)'s drawer
and 700 px tests to `tests/tier1/test_gui_frame.py` on the module's `tight` server, using the `_at_defaults` helper.
Run browser tests with `NANOPNP_REQUIRE_BROWSER=1` and `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
