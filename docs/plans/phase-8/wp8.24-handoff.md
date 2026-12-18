# WP8.24 hand-off, implement

- **Step:** Implement. Items 1 to 15 are built and ticked. Item 16's digest, round 3 of the topic `analysis`, is
  built, checked, committed and published to `https://claude.ai/artifact/8PhPdqGhBwjky4r5cV983r` (updated in
  place from round 2, title "Analysis extended"); the marks are asked for (`MARKS`). Item 16 is done when its marks
  are collected. The package's PR is not open yet.
- **Done:** `e5af5eb` docs: the records of the results extended (WP8.24 item 15); `e92e59a` docs: tick WP8.24 item
  15; `435e7ae` fix: a section plot's departure written with a raised power, its cut labels with the true minus
  (WP8.24 item 16); `c6babd4` fix: a comparison's table names an ion's current with its charge raised (WP8.24 item
  16); `fc81f4e` docs: Analysis's third round, the results extended (WP8.24 item 16); `2ed19a8` docs: WP8.24
  hand-off, item 16 digest built; this note (`docs: WP8.24 hand-off, item 16 marks asked`).
- **Measured:**
  - `render_workbench.py --kit <r> --states .claude/scripts/gui/analysis.states.json --state-ids
    run,cut-values,streamlines,relative,differences,two-point-cut,section,measured,export --only cut --json --shots
    <r>/shots` at `c6babd4`: the cut mark met in 36 of 36 runs, no page error, 88 s.
  - `tests/tier1/gui/test_gui_analysis_side.py`: 94 passed in 30 s under `-n 4`. `uv run just docs`: exit 0.
    The three static checks: 38 passed.
- **Decided:**
  - Item 15 adds two knowledge concepts, `knowledge/06-numerics-fem/the-current-through-a-section.md` and
    `streamlines-of-a-solved-flow-stall-at-a-cell-edge.md`, with `knowledge/log.d/2026-12-18-wp8.24.md`. The
    guides gain Analysis's new parts (`docs/guide/workbench.md`), *The current through a section*, *A project's
    plot groups* and *Measured data* (`docs/guide/outputs.md`), and `running.md` lists `figure` and `data`.
  - `nanopnp.gui.web.analysis.pore_window` left that module's `__all__` at item 8 for `plot.data`. The changelog
    records the break, and `docs/design/generators/tree/extract.py`, which still imported it there, is fixed.
  - The digest showed two small findings, both fixed: the section current's note wrote `8.7e-09`, and the
    comparison's table wrote `Cl- current`. A cut chart's label now writes a negative number with U+2212 too.
    `api/project/exports.py:272` still writes a figure's departure as `{:.1e}`, which a saved figure keeps.
  - The digest: ten detail cards, no feel card; the dark shots and `frame-run-light` unjudged. A set has no state,
    so its icon is not shown; the measured file's and the section group's icons are asked on the two form cards.
    The describer and crop-check sub-agents (`publish.md` steps 2 and 6) were not started: the round has nine
    light shots, each read by eye, and every card's crop and thumbnail was inspected.
  - The page's address is round 2's, `https://claude.ai/artifact/8PhPdqGhBwjky4r5cV983r`
    (`docs/design/reviews/2026-12-16-analysis.md`), written to `<s>/gallery/analysis/url`; round 3 republishes
    to it.
- **Open:** None. REV-8.24-1 stays open.
- **Environment:** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`;
  `uv run just web` and `npm ci` in `.claude/scripts/gui/` before a render.
- **Next:** The main session passes round 3's rows as JSON (the `MARKS` hand-back: `url:
  https://claude.ai/artifact/8PhPdqGhBwjky4r5cV983r`, `topic: analysis`, `round: 3`, `digest:
  docs/design/analysis/round-3/digest.json`). With the rows, follow
  `.claude/skills/np-gui/collect.md` from step 2: record the verdicts in a review file under
  `docs/design/reviews/`, fix or file each `change`, tick item 16, then read `.claude/skills/np-implement/finish.md`
  and finish the package (its PR's title and body to `np-pr-title` and `np-pr.md`).
