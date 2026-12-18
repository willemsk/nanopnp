# WP8.25 hand-off

**Step:** implement; items 1 to 7 built and ticked. Item 8 (the measures) is next.

**Done:**

- `ae3cc34` feat: the console's tab in the bottom panel (WP8.25 item 7).
- `c434c00` docs: tick WP8.25 item 7.

**Measured:**

- `tests/gui/frame/test_gui_frame_console.py` under `NANOPNP_REQUIRE_BROWSER=1`: 2 passed, in 8 to 13 s, on each of
  thirteen runs after its waits were fixed.
- `tests/gui/frame/` under `NANOPNP_REQUIRE_BROWSER=1`, `-n 4 --dist load`: 96 passed in 125 s.
- `-k "ver112_k or ver101"` over `test_gui_frame.py`, `test_gui_plugins.py` and `suites/test_gui_analysis.py`:
  20 passed in 44 s.
- The fast static checks (VER-88, VER-61, VER-45) with `test_fixed_waits.py`: 41 passed. `-m records`: 6 passed.

**Decided:**

- The plan's Outcome under item 7 records the box emptied at the send, the read again on a skipped line number, the
  focus held until the palette closes, *Console* after Analysis's tables, and the browser test's name,
  `test_gui_frame_console.py` (VER-79 refuses a second `test_gui_console.py`).
- The tab's DOM, for item 8's states: the view `.np-console` carries `data-prompt` (`ipython`, `python` or empty) and
  `data-running`; lines are `.np-console-line[data-kind=in|out|note][data-n]`; the box is the textbox *Python to
  run*; the buttons *Interrupt* and *Restart*; the state is `.np-console-state` (`IPython, ready`, `Not started`, and
  so on) beside `.np-console-hint`. `console:show` opens the tab and focuses the box.
- The bottom panel's tab lists in VER-112 (k) and VER-101 (i) now end with *Console* (after *Cut values* in Analysis,
  before the example's *Counts*).
- A screenshot of the tab, light, with IPython's output and a traceback, showed no page error; the frame's dark theme
  is its setting, not the browser's scheme, so the kit's dark shots are the check of the dark theme.

**Open:** nothing is with the author.

**Next:** start item 8 of `docs/plans/phase-8/wp8.25-python-beside-the-workbench.md`. Read
`.claude/skills/np-gui/render.md` (*`workbench`*, the `--kit` mode) and add the states `console` (the tab shown,
empty, by `{execute: "console:show"}`) and `console-output` (sources sent through the server's write
`console/run` with `{root, source}`, then waited on) to `.claude/scripts/gui/frame.states.json` on the server
`charged-tube`, and `copy-python` to `.claude/scripts/gui/analysis.states.json`. Then hand back `RUN` with
`uv run python .claude/scripts/gui/render_workbench.py --kit <r> --json --state-ids console,console-output` (and the
analysis file's with `--states .claude/scripts/gui/analysis.states.json --state-ids copy-python`), logged under
`$(git rev-parse --git-common-dir)`, and store the result in `docs/design/audit/wp8.25.json`.
