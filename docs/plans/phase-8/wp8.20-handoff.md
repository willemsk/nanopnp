# WP8.20 hand-off

**Step:** implement, item 13 (the measures, D13), in progress. The RUN at `fc683c5` was read, its misses fixed and
checked by `--only`/`--state-ids`; a second `RUN` over the seven states files is handed back, because the fixes touch
the form every suite draws. K4's walk and `docs/design/audit/wp8.20.json` remain; item 13 stays unticked.

**Done:**
- `840d84f` fix: the kit's misses at fc683c5's RUN: a field kept clear of the footer, a number box's width, the
  scope's marker (WP8.20 item 13).

**Measured:** the RUN at `fc683c5` (`<git common dir>/wp8.20/kit/`, every file exit 0, no page error):
- K1: 0 failing in every file (frame 60 runs, views 24, continuum 22, physics 22, molecular 26, meso 28, study 26).
- K2: frame 8 of 120 failing (the settings' scope choice, a 1.2:1 fill, states `settings` and `settings-keys`); meso
  4 of 56 (`charge-deployed`, Map range's box 18 px wide); the other five 0.
- K3: views, physics and study met. Frame: the regions walk missed the rail (the keys left the tree folded).
  Continuum, molecular, meso: a focused field under the footer (`div.np-Footer`), not topmost. Meso: also 4 of 24
  actions (Map range typed as its default, 30.7, is no write).
- K11: met in all seven. The view area in `frame.json`: 802 px at `frame-1280`, 1,228 at `focus-1280`.
After `840d84f`, by the kit at the worktree's tree:
- K3: continuum 17 of 17 and molecular 22 of 22 in both themes with no unringed focus; meso 24 of 24 in both, the
  walk 37 and 40 presses; frame dark 20 of 20, the walk reaching the rail.
- K2: frame `settings`, `settings-keys` 0 of 8 failing; meso `charge-deployed` 0 of 4.
- `test_error_base.py`, `test_layering.py`, `test_public_api.py`, `test_gui_frame.py` (browser required): 103 passed;
  `test_gui_{meso,continuum,physics,study}.py` (browser required): 55 passed.

**Decided:**
- Frame K3 by `--only k3` failed `suite` and `theme-dark` in light only, in five of five runs, also with `840d84f`'s
  Properties and CSS reverted: with K3 first in the run, `move-tab` leaves the focus on the cut's *Quantity*, then
  *Cut position z*, a text field, where a Ctrl+Alt chord is left to the field by design (WB-70,
  `platform/commands.ts`). In the full RUN, after K1 and K2, light passed 19 of 19. It is an artefact of the run's
  order, not a fault; if the second RUN shows it, make the keys' `close-view` step end on the body
  (`frame.states.json`), not the frame.
- shoot.cjs counts `[role=radio][aria-checked=true]` (React Aria's toggle group of one choice) as a selected item.

**Open:** none.

**Next:** the main session runs this `RUN` and passes its log's path. The next helper reads
`<git common dir>/wp8.20/kit2/<file>.json` and `.exit` for each file (K1, K2, K3, K11; `view_area` in `frame.json`),
fixes any miss as before, then walks K4 over what WP8.20 changed into `docs/design/audit/wp8.20-criteria.md` in the
form of `wp8.10-criteria.md` (or hands back `WORKER` for `np-reviewer` to walk it). The walk judges the hand-off's two
looks: at 188 px the tree breaks a model's name inside a word ("charge" / "d-tube", `.np-RowLabel`'s `overflow-wrap:
anywhere`), and the properties' head truncates both parts, "charge… › Prepare st…" (1.4.10; RUL-P7.1-8). It writes
`docs/design/audit/wp8.20.json` in the form of `wp8.10.json` (K1 to K4, K11, criterion 15's two widths, the faults
fixed at `840d84f`), commits, ticks item 13 in its own commit and hands back `land: yes`. On a fresh worktree run
`uv run just web` and `(cd .claude/scripts/gui && npm ci)` first; run the kit with
`NODE_PATH=/opt/node22/lib/node_modules` and `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
