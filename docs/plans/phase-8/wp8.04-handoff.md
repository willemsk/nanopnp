# WP8.04 hand-off

**Step.** Implement, item 5, the boards: built, rendered and read; `/np-gui review` handed back as a `WORKER`
(`gui-reviewer`). Item 5 stays unticked until its digest is published.

**Done.**

- `611723e` docs: tick WP8.04 items 2 and 3
- `4ceba7e` feat: the design round's boards: three layouts, the boards plugin, render_workbench.py (WP8.04 item 5)

**Measured.**

- `render_workbench.py --try`: 40 shots (20 light, 20 dark, 1440 × 900) in about 65 s; on `4ceba7e`'s tree 0 page
  errors, 0 contrast, 0 non-text, 0 target findings. The first render had 2 non-text findings a shot (the dock's
  current tab, 1.28 against 3) and the second 8 target findings (a dialog's path field, 18 px high); both fixed.
- The page to try: 1.3 MB, 10 frozen answers; served by `http.server`, each layout loads with no page error and
  opens the boards' views split.
- `test_gui_frame.py` and `test_gui_plugins.py`: 15 passed, 33 s.

**Decided.**

- The layouts are chosen by the page's `?layout=a|b|c`, `b` without one (`store.ts:Layout`, `main.tsx:chosenLayout`);
  item 8 removes the two not chosen and the parameter.
- `render_workbench.py` starts `nanopnp.gui.web.server --next`: item 9 drops `--next` there too.
- The render is `/tmp/claude-0/s/363926503685/scratchpad/gui-render/workbench-4ceba7e/` (with `change.diff`), the
  page to try `/tmp/claude-0/s/363926503685/scratchpad/try/workbench/`. Where the scratchpad is gone, render
  again: `uv run python .claude/scripts/gui/render_workbench.py --try <s>/try/workbench <s>/gui-render/workbench-<sha>`
  with `NANOPNP_CHROMIUM` and Node 22 on `PATH`.
- Seen, not fixed, for item 8: a number field with `step` shows its value rounded to the step (React Aria's
  `NumberField`), so a plugin's `step` coarser than its value's digits hides digits; the boards use 0.001.
- The publish needs the Artifact tool, which a helper lacks: the main session publishes the digest and the page to
  try (`np-gui/publish.md` steps 6 and 7), or the helper hands back `BLOCKED` naming the folder.

**Open.** None.

**Next.** The reviewer's reply comes with the prompt: write it unedited to `<r>/review.md`, decide each finding
(`np-gui/review.md` steps 3 to 5, fixing in this item and rendering again), then `np-gui/publish.md` steps 1 to 5:
`uv run python .claude/scripts/gui/digest.py similar <r>/index.json`, the picks with verdicts `prefer`, `borrow`,
`reject`, each layout's pick with `live` to the page to try (`try/index.html?layout=<a|b|c>`), and
`digest.py build`.
