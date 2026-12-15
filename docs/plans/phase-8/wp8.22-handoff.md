# WP8.22 hand-off

**Step:** implement, at the second compaction checkpoint: items 1 to 7 are ticked, and item 8 is next. Written by
Opus 5.5 at high, a `/np-carry` helper, on the branch whose last push was `8453236`.

**Done:**

- `c766417` feat: the page's undo and redo, its Edit menu and notice (WP8.22 item 5)
- `d2f6af2` docs: tick WP8.22 item 5
- `8265414` feat: the questions undo makes needless are gone (WP8.22 item 6)
- `86b6b7c` docs: tick WP8.22 item 6
- `671146a` docs: tick WP8.22 item 7
- `docs: WP8.22 hand-off, checkpoint` (this commit)

**Measured:**

- 80 passed in 98 s: `test_gui_frame.py` and `test_gui_plugins.py` at item 5, browser, `-n 4 --dist load`.
- 115 passed in 770 s: `test_gui_frame.py`, `test_gui_meso.py`, `test_gui_study.py` and `test_gui_plugins.py` at
  item 6, with `NANOPNP_REQUIRE_BROWSER=1`, `-n 4 --dist load`.
- 104 passed in 39 s: `test_gui_history.py`, the study, physics, continuum and frame side tests,
  `test_gui_settings.py` and `test_meso.py`.
- 38 passed: VER-88, VER-61 and VER-45's static checks; 3 passed: `pytest -m records`.

**Decided:**

- The *Edit* menu words its items "Undo: <label>" and "Redo: <label>", or "Undo" and "Redo" with no step; the
  notice says "Undone: <label>" or "Redone: <label>". Notices of the history and their refusals have the owner `app`.
- `window.__nanopnp.state()` gains `history` (`{undo, redo}`), which the tests and the states files can wait on.
- `app:show-item {item}`, hidden, shows the item's suite as `showField` does and selects it.
- A chord of an `outsideText` command is left to a box only once text is typed there since the box took the focus
  (`platform/commands.ts`, `typedIn`). Otherwise Ctrl+Z after a *Reset* would undo nothing, since
  `Properties.tsx:focusKept` leaves the focus in the field's box. D5 carries the outcome; ADR-004's *Plugins*,
  the interface's comment and VER-102 (t), (u) say so.
- VER-102 (t) and (u) run on a module server of their own, `undoing` in `test_gui_frame.py`. Each test types a
  temperature of its own, so that no write leaves the file as it was.
- In the K3 walks, the study's `remove-axis-asks` and `remove-axis-kept` become `remove-axis` and
  `remove-axis-undone` (Ctrl+Z). Meso's `confirm-discard` and `confirm-reset` are removed, and their checks move
  to `discard` and `range-reset`. Physics', Continuum's and Molecular's `reset-value` and `unexpose` lose their
  dialog steps.
- VER-108 (c) was also amended (its reset asks nothing, Ctrl+Z puts it back), beside (g) and VER-107 (k).

**Open:** none.

**Next:** The main session lands these commits. A fresh Opus 5.5 helper at high then runs `/np-implement wp 8.22`
from item 8 of `docs/plans/phase-8/wp8.22-undo-and-redo.md`. It adds two states to
`.claude/scripts/gui/frame.states.json`: *Edit* open after a write, and the notice after Ctrl+Z (wait on
`window.__nanopnp.state().history`). It then hands back `RUN` for `render_workbench.py --kit` over it and the five
suites' states files, and K4's walk. It runs `uv run just web` first. On this host, browser tests take
`NANOPNP_REQUIRE_BROWSER=1 NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
