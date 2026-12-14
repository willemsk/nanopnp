# WP8.21 hand-off

**Step:** implement, item 12 (the measures, D11), in progress. The states, the key actions, the hover's C3 and one
fix are committed; the kit's `RUN` over the seven states files is handed back. Item 12 stays unticked until
`docs/design/audit/wp8.21.json` holds the marks and K4's walk.

**Done:**
- `5b7dcf2d` fix: a colour bar's end buttons are 24 px tall (WP8.21 item 12).
- `c3ff9ed2` chore: the shared views' second pass measured: states, keys and the pointer's value (WP8.21 item 12).

**Measured** (fixture-free copy of `views.states.json`, `measures` and the `fixture` server dropped, in the
scratchpad):
- K3 over the shared views: 29 of 29 actions good in each theme, the regions' walk met.
- K1 over the seven new states: 0 of 14 runs with a violation.
- K2 over them: 12 of 28 runs missed first, each end of a bar (a button since item 6) 16.2 px tall; after
  `5b7dcf2d`, K2 over `map`, `map-hover` and `scales-log`: 0 of 12.
- `test_gui_views_map.py` and `test_gui_views_linked.py` with the browser required, `-n 4 --dist load`: 28 passed in
  69 s. The fast static Tier 1 checks: 38 passed in 40 s.

**Decided:**
- A view's strip is a toolbar with one tab stop (item 3), so Tab never reaches a tool past the first. The old
  `table` action of `views.states.json` and meso's `subunit` (the switches joined the main strip in item 9) would
  have missed K3; kit.cjs's new key step `{strip, tool, back?}` tabs to the stop and presses ArrowRight to the tool.
- The hover's C3 runs before any probe is placed, since a probe within 8 px takes the readout. A point outside the
  plot is moved 2 px inside it and counted `moved_into_plot`; the value is compared at the point the map sent.

**Open:** none.

**Next:** the main session runs this `RUN` and passes its log's path:
`cd /home/user/nanopnp && bash .git/wp8.21/run.sh > /home/user/nanopnp/.git/wp8.21/run.log 2>&1`. The script (in the
git common dir, untracked) syncs, builds the web, runs `fixture.sh` and `exact.py points`, then
`render_workbench.py` over `views` (`--kit`, with `--points`, `--c3` and `--shots`), `exact.py check`, `frames`
(`--frames` over `views.states.json`: C1, C2, K7, P2), `frame`, `continuum`, `physics`, `molecular`, `meso` and
`study`, each writing `<git common dir>/wp8.21/kit/<name>.json`, `.err` and `.exit`.

The next helper reads each `<name>.json` and `exact.json` (C3: probes, cuts and `hovers`, each `met`), fixes any miss
or puts one beyond a small edit to the author (RUL-P7.1-8), and walks K4 over what WP8.21 changed (the map's
readout, ruler, Move and Clear marks, the bars' sections and end buttons, the plot's zoom, pan and legend, the
table's sort and folds, the molecule's strip and empty sentence, Link, the copies and pictures) into
`docs/design/audit/wp8.21-criteria.md` in the form of `wp8.20-criteria.md`, using the shots under
`kit/views/shots`. It writes `docs/design/audit/wp8.21.json` in the form of `wp8.20.json` (K1 to K4, K11, C1 to C3,
K7, P1 to P3), runs `test_gui_views_linked.py` under `NANOPNP_REQUIRE_BROWSER=1` and the fast static checks, commits,
ticks item 12 in its own commit and hands back `land: yes`. A miss fixed means the affected file is measured again,
by `--state-ids` or `--only` where under four minutes, else by another `RUN`. On a fresh worktree run
`uv run just web` and `(cd .claude/scripts/gui && npm ci)` first, and the kit with
`NODE_PATH=/opt/node22/lib/node_modules` and `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
Model: Opus 5.5 at high effort (the build role).
