# WP8.12 hand-off, item 11 done

- **Step:** Implement. Item 11, VER-112's browser tests, is built and ticked; next is item 12, the measures. Opus 5.5
  at high.
- **Done:**
  - `93260a2` test: VER-112's browser tests over Analysis in solved (WP8.12 item 11)
  - `15cd089` docs: tick WP8.12 item 11, VER-112's browser tests
  - this note's commit
- **Measured:** All runs used `NANOPNP_REQUIRE_BROWSER=1` and
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  - `test_gui_analysis.py`: 15 passed serially (37 s).
  - `test_gui_analysis_side.py`, `test_gui_plugins.py` and `test_gui_frame.py`: 134 passed (74 s, `-n 4 --dist load`).
  - `test_gui_study.py -k ver112`: 1 passed (19 s).
  - Static checks (`test_error_base.py`, `test_layering.py`, `test_public_api.py`): 38 passed (32 s).
- **Decided:**
  - The plan's Outcome *the browser tests and two faults they found* records the build. (l)'s *Result* and *Show
    result* stay in `test_gui_study.py:test_ver112_l_...`, beside the run they need. The rest of (i) to (m) are in
    `test_gui_analysis.py`.
  - A write of the tree that answers `{select}` with a node it made now also names that node's tool:
    `suites/analysis.py:_selected` gives `analysis:<noun>`, with `group` for `groups`. The plugin's `views` returns
    none for a group its last read lacks, reads the tree, then runs `app:show-tool` if that node is still selected.
    Before this fix, *Turn it in 3D* opened no view.
  - `workspace.refused` no longer throws for a closed view. It drops the refusal (`workbench-api.d.ts` says so, and
    the example plugin's copy matches). Before this fix, a reset of the layout logged `there is no open view` for
    restored views still opening.
  - No board was rendered for the plugin's change, because nothing on screen differs; the browser tests cover it.
- **Open:** None.
- **Next:** Start item 12, the measures. First run `git reset`, `uv sync --all-extras --frozen` and `uv run just web`
  as the prompt directs. Then run `uv run .claude/scripts/gui/render_workbench.py --kit <out> --states
  .claude/scripts/gui/analysis.states.json`, run `exact.py` over a probe, a cut and the three tables, and write the
  marks K1 to K3, K11, C1 to C3 and P3 to `docs/design/audit/wp8.12.json`, after an earlier package's
  `docs/design/audit/wp8.<n>.json`. K4's walk goes to `np-reviewer`, so hand back `WORKER` for it, with its result
  bound for `wp8.12-criteria.md`. `analysis.states.json` still names the removed query `layout` (`b`, `tiles`, `bar`)
  in its `about` text and in its states; read it before shooting.
