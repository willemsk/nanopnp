# WP8.20 hand-off

**Step:** implement, item 13 (the measures, D13), in progress. The four states and the width measure are built and
committed; the kit's `RUN` over the seven states files is handed back. Item 13 stays unticked until
`docs/design/audit/wp8.20.json` holds the marks and K4's walk.

**Done:**
- `f97bb13` chore: the frame's states at 1280, 900 and 700 px and the view area's width measured (WP8.20 item 13).
  `frame.states.json` gains the macro `open-boards` (reset, Analysis, `boards:open`) and the states `frame-1280`,
  `focus-1280` (then `app:focus`), `drawer-900` (then `[data-drawer]` clicked) and `stack-700`, each with its
  `viewport`. `kit.cjs`'s `frameLooks` returns `view_area`, each state's `[data-region="views"]` width after its
  steps, and prints it for any state not at 1440 x 900. `render_workbench.py`'s boards skip a state that names a
  `viewport`, because a board is shot at `SIZES` and `drawer-900`'s click would fail at 1440 px.

**Measured:** `render_workbench.py --kit <out> --only k1 --state-ids frame-1280,focus-1280,drawer-900,stack-700`
at `f97bb13`'s tree, 27 s:
- K1: 0 of 8 runs with a violation.
- The view area: 802 px at `frame-1280` (criterion 15 asks at least 760), 1,228 px at `focus-1280` (at least
  1,200), 848 px at `drawer-900` and 700 px at `stack-700`. These match the Phase 8 plan's predictions, 802 and
  1,228.

**Decided:**
- The kit's result key is `view_area`, not `views`, because a states file's `views` already names its view ids.
- The new states open no tree row: at 900 px the tree is drawn hidden until the drawer opens, so a row's click
  would fail there.
- For K4's walk, the shots show two looks to judge: at the default 188 px the tree breaks a model's name inside a
  word ("charge" / "d-tube", `.np-RowLabel`'s `overflow-wrap: anywhere` with the row's icon, mark and menu), and
  the properties' head truncates both parts, "charge… › Prepare st…". Neither loses content, so 1.4.10 may still
  pass; decide whether each is a small fix (RUL-P7.1-8).

**Open:** none.

**Next:** the main session runs this `RUN` and passes its log's path. The next helper reads
`<git common dir>/wp8.20/kit/<file>.json` for each of `frame`, `views`, `continuum`, `physics`, `molecular`,
`meso` and `study` (K1, K2, K3 and K11; `view_area` in `frame.json`) and `<file>.exit`, the shots under
`<git common dir>/wp8.20/kit/<file>/shots`. It fixes any miss (or puts one beyond a small edit to the author,
RUL-P7.1-8), walks K4 over what WP8.20 changed into `docs/design/audit/wp8.20-criteria.md` in the form of
`wp8.10-criteria.md`, writes `docs/design/audit/wp8.20.json` in the form of `wp8.10.json` (the marks K1 to K4 and
K11, and criterion 15's two widths), runs `test_error_base.py`, `test_layering.py` and `test_public_api.py`, commits,
ticks item 13 in its own commit and hands back `land: yes`. A miss fixed in the frame means the affected states file
is measured again, by `--state-ids` where under four minutes, or by another `RUN`. On a fresh worktree run
`uv run just web` and `(cd .claude/scripts/gui && npm ci)` first; run the kit with
`NODE_PATH=/opt/node22/lib/node_modules` and `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
