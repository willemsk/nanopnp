# WP8.05 hand-off

## Step

Implement: item 1 done and ticked; the fan-out of lanes A (items 2, 3) and B (items 4 to 6) is handed back as
`LANES`. The base is the commit of this note, `docs: WP8.05 hand-off, implement (lanes)`.

## Done

- `336bdba` feat: the shared views' seam, their scenes and the gallery (WP8.05 item 1)
- This note's commit: item 1's tick and this note.

## Measured

- The `views` plugin's chunks with the trial's vtk.js imports and Plotly bundled, a trial build not kept: vtk.js
  chunk 0.66 MB, Plotly's 4.64 MB, minified; the entry module 550 bytes. The guard then listed 34 bundled
  packages, vtk.js's eleven as the plan's grounding names them, each with its text now in `web/licences/`.
- The gallery over `--state solved`: the server ready and every view mounted once in 31 s, one thread.
- Item 1's commit gate: 190 s.

## Decided

- `source.ts` holds the shared `Source` (read, refusal, topics, one read in flight); each kind's chunk exports
  `mount(element, context, workbench)`. The plan's Outcome under *Implementation details* states the seam's
  contract: `Marks.topics`, `MarkWrites`, the marks read with the view's own parameters.
- The commit hook's Playwright finds no headless shell on this host, so the browser tests skip there; run a
  lane's browser tests with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, which the
  push gate sets itself.
- `test_gui_plugins.py` now lists `views` among the plugins (item 1's change; lane B's file from the base on).

## Open

None.

## Next

Join the lanes, `.claude/workflow/lanes.md`, *The join*, with the two workers' replies the main session passes:
cherry-pick lane A's commits, then lane B's, onto this branch; then item 7's `tests/tier1/test_gui_views_linked.py`
(VER-103 (d)'s following plot, on `gui_views.py:served`), run the three VER-103 files with the Chromium variable
above, tick items 2 to 7 in one commit, remove the worktrees, and hand back `DONE` with `land: yes`. Where the
replies are missing, run *The fan-out* again from its step 1.
