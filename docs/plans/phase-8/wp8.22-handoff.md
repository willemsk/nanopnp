# WP8.22 hand-off

**Step:** implement, item 8 (the measures, D9), in progress. The two new states and one fix are committed; the kit's
`RUN` over `frame.states.json` and the five suites' states files is handed back. Item 8 stays unticked until
`docs/design/audit/wp8.22.json` holds the marks and K4's walk. Written by Opus 5.5 at high, a `/np-carry` helper,
on the branch whose last push was `9b3f5b8`.

**Done:**

- `7a2a5e0` fix: an open menu's button draws a control's edge (WP8.22 item 8)
- `ff5bd39` chore: the frame's states gain the Edit menu and an undo's notice (WP8.22 item 8)
- `docs: WP8.22 hand-off, item 8's states and the kit's RUN` (this commit)

**Measured** (`render_workbench.py --kit <s> --state-ids edit-menu,undone`, in the scratchpad):

- K1 over `edit-menu` and `undone`: 0 of 4 runs with a violation.
- K2 over them: 4 of 8 runs missed first, all `edit-menu`'s: the open *Edit* button's edge, `--line`, 1.37:1 light
  and 1.31:1 dark against the title bar. After `7a2a5e0` (`.np-MenuButton[data-hovered]` and
  `[aria-expanded="true"]` take `--control-edge`): 0 of 8. K11 met.
- The shots: `edit-menu` shows "Undo: Temperature of physics model charged-tube" (Ctrl Z) and "Redo" greyed (Ctrl
  Shift Z); `undone` shows the notice "Undone: Temperature of physics model charged-tube" with *Show* at the foot.

**Decided:**

- `edit-menu` and `undone` each have a server of their own (`edited`, `undone`), as a written state needs. Each writes
  `physics/set` of `electrolyte.temperature_K` to 301.25 (macro `@edit`) after `@open-split`. `undone` presses
  Control+z, then rests the pointer on the notice so that it stays past its 8 s while K1 and K2 read it.
- `shoot.cjs`'s `act` gains `{until: <expression>}`, `page.waitForFunction` with 60 s, which both states use to
  wait on `window.__nanopnp.state().history`.
- The menu button's edge is a small finding fixed (K2, 1.4.11). The walk records it in its prose, as WP8.21's did.

**Open:** none.

**Next:** The main session lands these commits and then runs this `RUN`, passing its log's path:
`cd /home/user/nanopnp && bash .git/wp8.22/run.sh > /home/user/nanopnp/.git/wp8.22/run.log 2>&1`. The script (in the
git common dir, untracked) prints the head, syncs, runs `uv run just web` and `npm ci` in `.claude/scripts/gui`, runs
`fixture.sh` (physics and continuum name the `fixture` server), then `render_workbench.py --kit` with `--shots` and
`--json` over `frame` (all marks) and, with `--only k1,k2,k3,k11` (molecular and meso also `p1`), over `physics`,
`continuum`, `molecular`, `meso` and `study`. Each writes `.git/wp8.22/kit/<name>.json`, `.err`, `.exit` and
`<name>/shots/`.

The next helper, Opus 5.5 at high, reads each `<name>.json`. It fixes any miss, or puts one beyond a small edit to the
author (RUL-P7.1-8), and measures again with `--state-ids` or `--only` where under four minutes. It walks K4 over what
WP8.22 changes into `docs/design/audit/wp8.22-criteria.md`, in the form of `wp8.21-criteria.md`. The changes are the
*Edit* menu and its items, Ctrl+Z and Ctrl+Shift+Z in and outside a box, the palette's *Edit* area, the notice and
its *Show*, and the questions removed (Reset, Stop exposing, Remove variable, Remove axis, Discard edit). It uses the
shots under `.git/wp8.22/kit/frame/shots`. It writes `docs/design/audit/wp8.22.json` in the form of `wp8.21.json`
(K1 to K4, K11, P1), runs the fast static checks (`test_error_base.py`, `test_layering.py`, `test_public_api.py`),
commits, ticks item 8 in its own commit and hands back `land: yes`. On a fresh worktree it runs `uv run just web` and
`(cd .claude/scripts/gui && npm ci)` first. Browser tests take `NANOPNP_REQUIRE_BROWSER=1
NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`; the kit finds Playwright through
`NODE_PATH=/usr/local/lib/node_modules_global`.
