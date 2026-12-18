# WP8.24 hand-off, implement

- **Step:** Implement. Items 1 to 13 are built and ticked; the next is item 14. The package's PR is not open yet.
- **Done:** `39493e8` feat: the section plot, sets, measured files with error bars and residuals in Analysis (WP8.24
  item 11); `da09a36` docs: tick WP8.24 item 11; `13d92ba` feat: Export in each plot group's form, saved by the
  page (WP8.24 item 12); `a3afa0b` docs: tick WP8.24 item 12; `13d1be1` docs: tick WP8.24 item 13; this note.
- **Measured:**
  - A section plot with its current over `solved`'s shown run: 0.18 s for its first read (200 sections, nine
    section currents); the section currents' departure 8.7 × 10⁻⁹ of the largest species current.
  - `tests/tier1/gui/test_gui_analysis_side.py` with `test_project_exports.py` and the three static checks: 154
    passed in 46 s under `-n 4`. `tests/gui/suites/test_gui_analysis.py`: 21 passed in 57 s under `-n 3 --dist load`.
    `tests/gui/views/`: 65 passed; the same 10 tests of `test_gui_views_map.py` time out on this host as before
    item 11 (see the last note's *Environment*).
- **Decided:**
  - The outcomes of items 11 and 12 are recorded in the plan under *Items 10 to 12*.
  - A measured file's column mapping is held by the server per project and global group
    (`AnalysisSide.columns`), not in the file; `AnalysisSide.dataset` is the write, also reached through `set` with
    `field="measured.file"` and the form's upload.
  - `plot/data.py:section_words` words a section plot's axis for the screen and the export alike: an integral of a
    current density or a velocity is "sum of the sampled field over the section", any other "integral over the
    section" (D3). The export's labels changed with it.
  - REV-8.24-1 records that restoring a state for the section currents logs the run's mesh warning again, which the
    workbench counts as a problem and a shared test server's reset does not clear; the browser smoke test therefore
    draws the section plot without its current. It is open, for the build or its review.
- **Open:** None.
- **Environment:** Run the browser tests with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Next:** Start item 14. Read `.claude/skills/np-gui/render.md`, `.claude/scripts/gui/analysis.states.json` and
  `docs/design/audit/` (an earlier package's `wp8.*.json` for the form). Add states for the new screens to
  `analysis.states.json`: a map with streamlines, a relative difference, a two-point cut, a section plot with its
  current, a global plot with a measured file (send it with a `{write: "dataset", values: {...}}` step and a path
  under the project, or prepare the file in the state's steps), and a group's *Export* section. Run
  `uv run python .claude/scripts/gui/render_workbench.py --kit <r> --states .claude/scripts/gui/analysis.states.json
  --state-ids <new ids>` one mark or a few states at a time, and time `field_streamlines` on `solved`'s `u_m_s`
  over the map's window as the last note measured; store both in `docs/design/audit/wp8.24.json`.
