# WP8.12 hand-off, items 6 and 7, the round's answers and rulings recorded

- **Step:** Implement. Items 5, 6 (the checkpoint and the round) and 7 (the rulings) are ticked; item 8 is next.
  Opus 5.5 at high.
- **Done:**
  - `4c65ffc` docs: Analysis's design round, the author's three answers (WP8.12 item 6)
  - `c33e837` docs: tick WP8.12 items 5 and 6
  - `ed8bff4` docs: Analysis's design-round rulings, WB-113 to WB-118 (WP8.12 item 7)
  - `c0abceb` docs: tick WP8.12 item 7
  - this note's commit
- **Measured:** `uv run just docs` passed; `uv run pytest -m records` 3 passed; `decisions.py --check` clean.
- **Decided:** The author's answers, unchanged: "B opens; tiles one command away (Recommended)"; "A run chooser in
  each view's strip (Recommended)"; and, free text, "Choose the most extensible, long-term maintainable option." The
  session chose that *Shown run* follows the project's newest run, whichever study: `RunNode.study` becomes optional,
  its absence following the newest quantified run of every study (RUL-8.12-6; §5.3.5). Item 8 builds, beyond the
  plan's list, these names fixed by the rulings: the command *Lay out as tiles* (palette and View menu, Analysis
  only), and the deviations line's button *Show the N*. Everything else is in WB-113 to WB-118, RUL-8.12-4 to
  RUL-8.12-6 and VER-112 as amended.
- **Open:** None.
- **Next:** Start item 8 (the side as ruled), reading WB-113 to WB-118 in `docs/design/workbench.md` and VER-112 (b),
  (g), (h) with `uv run .claude/scripts/clause.py VER-112`. First action: make `RunNode.study` optional in
  `src/nanopnp/io/results.py` and give `Project.results`' `_newest`, `runs_of`, `defaults` and `problems`
  (`src/nanopnp/api/project/results.py`) the project-wide rule; then in `src/nanopnp/gui/workbench/suites/analysis.py`
  remove the `kind` grouping and `arrange`, group *Data* by study, write `shown` with no study from *Follow newest*,
  and add the strip's run chooser; in `web/plugins/analysis/index.ts` drop the `layout` and `grouping` queries and
  `analysis:pick` (`pick.ts`), keep the tiles arrangement behind the command `analysis:lay-out-tiles`. Done when
  `uv run pytest tests/tier1/test_gui_analysis_side.py tests/tier1/test_gui_study_side.py tests/tier1/test_gui_frame.py tests/tier1/test_project.py tests/tier1/test_project_results.py`
  pass, after `uv run just web`.
