# WP8.24 hand-off, implement

- **Step:** Implement. Items 1 to 14 are built and ticked; item 14's done-criterion ends with the land's push gate,
  which the main session runs. The next is item 15. The package's PR is not open yet.
- **Done:** `d4f32d1` test: measure the new Analysis screens and time the streamlines (WP8.24 item 14); `565e26a`
  docs: tick WP8.24 item 14; this note.
- **Measured:**
  - `render_workbench.py --kit <out> --states .claude/scripts/gui/analysis.states.json --only k1,k2,cut --json
    --shots <out>/shots` over all 19 states: K1 38 of 38 runs clean, K2 76 of 76, the cut mark 76 of 76 with no box
    listed, no page error, 194 s on four cores.
  - `field_streamlines` on `solved`'s shown run, `u_m_s` over the u_z map's window (0, 12.5, −13, 13) nm: 30
    lines, 1,191 vertices; 0.68, 0.71, 0.95, 1.00, 0.98 s, median 0.95 s.
  - `exact.py analysis`'s *Cut values* check against the workbench's read of four cuts (two along z, one along r,
    one between two points): 60 values compared, largest difference 0.
  - `tests/tier1/gui/test_gui_analysis_side.py` with the three static checks: 132 passed in 53 s under `-n 4`.
    `tests/gui/suites/test_gui_analysis.py`: 21 passed in 59 s under `-n 3 --dist load`, three runs after the
    tabs test's fix; before it, one of three runs failed the bottom tabs test.
- **Decided:**
  - The states that write (`streamlines` to `export`) stand after `probe-form` and before `tiles`. Each write is
    skipped where a first run made it. The measured file is `~/measured.csv`, written into the servers' home by
    `render_workbench.py:make_home`.
  - A two-point cut's held *Line* box reads *Two points*, because *Between two points* overflowed the box.
  - Tree icons: a set is Lucide's `gallery-vertical-end`, a measured file `file-spreadsheet`, and a section group
    `disc`. Earlier, a set, a measured file and a section group drew none. The author has views on icons
    (`docs/design/reviews/2026-12-16-analysis.md`), so the digest puts these three to the author.
  - `exact.py analysis` read the unit from *Cut values*' sixth column, which item 3 made *Section average*, and
    would have sampled a two-point cut as a radial one. It now reads the last column, compares the average by
    `section_values`, and samples a two-point cut by `segment_cutline`. C3 was not run again.
  - `test_ver112_k_the_tables_are_bottom_tabs_...` read the chosen tab before the panel had chosen it, because
    `_tab`'s wait was already satisfied by the Queue's content. It now waits for the count and the chosen tab
    (`_settled`).
  - Looks for the digest are listed in `docs/design/audit/wp8.24.json` under `looks`: the section current's
    ten-figure ticks (the departure is 8.7 × 10⁻⁹), streamlines and arrows that end at the close-up's edge
    (r = 12.5 nm) on a map framed to about 22 nm, and the relative difference of ±50 mV, which is one colour
    (−200 %), as it should be.
  - REV-8.24-1 stays open: on a fresh server the `section` state shows 0 problems.
- **Open:** None.
- **Environment:** Run the browser tests with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  `render_workbench.py --kit` needs `npm ci` in `.claude/scripts/gui/` (axe-core) and `uv run just web` first.
- **Next:** Start item 15 (records). Read the ledger `docs/plans/phase-8/audit-ledger.md` lines 5-3, 5-6, 5-8,
  5-9, 5-11, 5-13 and 5-14, and mark them as WP8.24 resolves them. Write `changelog.d/wp8.24.md` in the form of an
  earlier `changelog.d/wp8.*.md`. Add the new screens to `docs/guide/workbench.md` and the export, datasets and
  section currents to `docs/guide/outputs.md` (read `.claude/rules/user-docs.md` first). Add a note on the section's
  band to `knowledge/06-numerics-fem/` (follow `knowledge/00-orientation/04-provenance-and-how-to-extend-this.md`).
  Update `docs/plans/phase-8/current.md`, then run `uv run just docs`.
