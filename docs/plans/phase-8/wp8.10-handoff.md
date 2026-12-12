# WP8.10 hand-off

**Step**: implement, items 1 to 5 done. Item 6 is next.

**Done**

- `dd5a728` feat: Study's side and plugin, with the graph (item 5)
- `d9c59bf` docs: WP8.10 item 5 ticked

**Measured**

- `test_gui_study_side.py`, 8 passed in 11 s; `states.boot("solved")` takes 9 s here.
- `test_gui_study_side.py`, `test_gui_plugins.py`, `test_gui_frame.py`, `test_study_runs.py`, `test_study.py`:
  59 passed in 60 s on 4 workers (`--dist load`, browser required). `test_gui_screens.py -k "study or overview or
  setup or runs or sweep"`: 22 passed in 40 s.
- `render_workbench.py --kit <r> --states .claude/scripts/gui/study.states.json --only k1,k2`: the four tools,
  light and dark, K1 0 of 8 runs failing, K2 0 of 16.

**Decided**

- Field ids that hold no case path: `whole`, `more`, `more-value`, `variable-name`, `variable-value`,
  `variable-unit`, `sweep-mode`, `sweep-add`, `axis:<i>`. Actions: `run`, `sweep`, `cancel`, `open:<kind>`,
  `output:<word>`, `remove-variable:<name>` (asks first), `add-variable` (held until name and value),
  `remove-axis:<i>` (asks first). Any other field with a dot is a case path written by `set_value`.
- *Add axis* is a choice alone: the axis starts at the value the study runs with, one value; its row's text box
  takes the rest. A unit the units library does not know is refused at `variable-unit` (`io.variables.known_unit`),
  nothing held.
- Views' subjects are `{source: study/<read>, item, study, title: "<Title>, <study>"}`; reads `case`, `graph`,
  `points`, `runs`, `convergence`, `rungs`. *Runs* picks through `study/pick` with `{root, study, key}`, keys
  `entry:<n>` or `record:<folder>`; no pick shows the newest. An ended entry picked is its record.
- `study:graph` lives in `web/plugins/study/graph.ts` and `study.css`: boxes `button[data-box=<id>]`, a box with
  a question `data-asks`, asked with `app:ask` (label *Pair the models*), then `study/open`, then `app:show-tool`
  or `app:show-field`. A line over a column between runs level and bends in the last gap. It calls
  `workbench.drawn`.
- *Rungs* drops the *Note* column: each note is said once under the table, with the rungs that share it.
- *Case*'s rows are `(path, value, owner)` from `study.case_rows`; the project's folder is left out of paths.
- `.claude/scripts/gui/study.states.json` holds the four tool states, a minimal `dock` and `keys`; item 7 fills it.
  `kit.cjs` needs `npm ci` in `.claude/scripts/gui/` first (axe-core).

**Open**

None for the author.

For item 7: in the narrow areas of Runs the shared `views:table` wraps cells: *Rungs*' rung names and *Last update*
take three lines, and *Runs*' row is tall with *Threads* and *Recorded* off to the right (WB-84). Judge it at
the measures.

**Next**

The next helper reads `.claude/skills/np-implement/wp.md` and `docs/plans/phase-8/wp8.10-study-and-the-runs.md`,
then starts item 6: `tests/tier1/gui_study.py` (`served` as `tests/tier1/gui_physics.py:served`, on `solved`,
with Study's `select_tool`, `form`, `field`, `view_id` over the subject above) and
`tests/tier1/test_gui_study.py`, VER-108 (a) to (k) (`uv run .claude/scripts/clause.py VER-108`), each assertion
separate, modelled on `tests/tier1/test_gui_physics.py`. Run `uv run just web` (Node on
`PATH=/opt/node22/bin:$PATH`), then `NANOPNP_CHROMIUM=/usr/bin/google-chrome NANOPNP_REQUIRE_BROWSER=1 uv run
pytest tests/tier1/test_gui_study.py`.
