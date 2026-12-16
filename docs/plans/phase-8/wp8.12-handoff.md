# WP8.12 hand-off, items 13 to 16 built

- **Step:** Implement. Items 1 to 16 are done and ticked; item 17, the compaction checkpoint, is next, then item 18
  (the records) and item 19 (the verdicts). Opus 5.5 at high.
- **Done:**
  - `39531f4` feat: a table's number cell is edited in place; Probes edits r and z (WP8.12 item 13); `dac6306` tick.
  - `fb9c8e3` fix: a moved or exported project's run reads the inputs copied into it (WP8.12 item 14); `758a868`
    tick.
  - `a27dfe8` feat: choosing how two runs are drawn redraws the open view (WP8.12 item 15); `c432f2b` tick.
  - `66a23c3` feat: a picked point says the run it shows (WP8.12 item 16); `ce62f41` tick.
  - this note's commit.
- **Measured:** Test runs on the 4-core host with `NANOPNP_REQUIRE_BROWSER=1`, none skipped: items 13's files
  (`test_gui_views_others.py`, `test_gui_analysis.py`, `test_gui_scenes.py`, `test_gui_analysis_side.py`), 128
  passed in 69 s; item 14's (`test_project_results.py`, `test_project.py`, `test_run_export.py` and five others
  reaching export or the run reader), 143 passed in 39 s; item 15's (`test_gui_analysis.py`, `test_gui_frame.py`,
  `test_gui_plugins.py`), 102 passed in 98 s; item 16's (`test_gui_analysis.py`, `test_gui_views_others.py`,
  `test_gui_analysis_side.py`), 118 passed in 74 s. VER-88, VER-61 and VER-45's static checks, 38 passed; `uv run
  just docs` passed.
- **Decided:**
  - Item 13: `scenes.table` also refuses an edited cell in a row with no key. A number cell's box sends on Enter
    always and on leaving only where its text differs from both the text read and the text last sent; a box keeps
    any text typed and not yet sent through a read. Rows pick by pointer only where the scene names `pick`
    (`data-picks` on the body), since *Probes* has keys but no pick. A refused write logs the browser's own
    "Failed to load resource ... 422" console line, as every refused write does; VER-112 (i)'s no-error check does
    not reach it. `bottom_rows` in `tests/tier1/gui_analysis.py` reads a box's value as its cell's text.
  - Item 14: the reader's map is `pipeline/run.py:_moved_case`, which reads the moved mapping through
    `check_document(read_mapping(...))` rather than dumping it to text again. `moved_inputs` tests that the place
    `exists()`, not only that a file is there. The moved-project test passes without the reader's fix when another
    test of the module ran first in the same process (a cache holds the mesh); alone it fails as REV-8.12-1 says,
    and with the fix it passes either way.
  - Item 15: a node whose tool names no views closes nothing (only an `openViews` that opened something closes the
    others). `forget` now calls `workspace.close(item, new Set())` for the dock.
  - Item 16: the plot holds the answered sentence through the read that the pick brings, and a point named by
    hover or keys clears it. No separate render was taken for items 15 and 16 (no new control; readout text and a
    hidden description only); item 13's Probes tab was rendered light and with a refusal, no page error.
- **Open:** None.
- **Next:** The main session lands these commits, then the next helper runs item 17, the compaction checkpoint, as
  `.claude/skills/np-implement/finish.md` describes, starting from `grep -n "\[ \] 17" docs/plans/phase-8/wp8.12-the-tree-of-results.md`,
  then item 18, the records (`changelog.d/wp8.12.md`, `docs/guide/workbench.md`, the ledger, Appendix A and the
  digest over items 13 to 16 too; the position page `docs/plans/phase-8/current.md` still says the plan awaits
  its merge).
