# WP8.22 hand-off

**Step:** implement, at the compaction checkpoint: items 1 to 4 are ticked, and item 5 is next. Written by Opus 5.5
at high, a `/np-carry` helper. The branch restarted from `origin/main` at `a6010e7`, and its first land takes the
lease `96af9feb3de2bda1ea74e57acdcb2b937680e350`.

**Done:**

- `f3cc219` feat: the history of a project's edits (WP8.22 item 1)
- `0ce62e1` docs: tick WP8.22 item 1
- `7084eb7` feat: the tools' held values in the history (WP8.22 item 2)
- `7b53920` docs: tick WP8.22 item 2
- `cd6f7fd` feat: every write recorded, and the frame's undo and redo (WP8.22 item 3)
- `e811293` fix: the holders take back only what they gave (WP8.22 item 2)
- `b386760` docs: tick WP8.22 item 3
- `24ebb1e` docs: VER-111's molecular edits on the pore (WP8.22 item 1)
- `0d0304f` docs: tick WP8.22 item 4
- `docs: WP8.22 hand-off, checkpoint` (this commit)

**Measured:**

- 49 passed: `tests/tier1/test_gui_history.py`, VER-111 (a) to (f), in about 30 s with `-n 4`. Building the pore's
  project takes 15 s once per module.
- 2 passed: `tests/tier1/test_gui_workbench.py`, VER-111 (g) among them, in 7 s.
- 69 passed in 645 s: `test_gui_meso.py` (`ci`, browser), `test_gui_frame_side.py` and `test_gui_history.py`, with
  `NANOPNP_REQUIRE_BROWSER=1`, `-n 4 --dist load`.
- 58 passed and 9 skipped: VER-88, VER-61 and VER-45's static checks, `test_gui_plugins.py` and the physics,
  continuum and study side tests.

**Decided:**

- A `Holder` is a frozen dataclass `(title, kind, held, hold)`. The `kind` names the item in a step's label and
  *Show* (`Range of physics model x`). Holder names are `outline`, `prepare`, `staged`, `chosen` and
  `<kind>:ends`.
- The `_ABSENT` sentinel represents a project-file key that is not there, which undo removes instead of setting to
  null.
- `Opened.queues_for(root)` is new, so `undo` says its line in the history's own project's log.
- Meso's *Undo* and *Redo* buttons are held by whether the project's history holds a step (`_MesoForm.steps`).
  Their labels stay "Undo" and "Redo".
- `_poll_assess` records a traced seed with a `Context` that names `continuum:model` and `meso:look`, not with none, so
  undoing the seed redraws Meso.
- `FrameSide.undo` and `redo` with no step refuse with "There is no edit to undo." (or "redo"). Their answer's
  `path` is null wherever `item` is null.
- VER-111 (a)'s molecular value, its reset and the saved variant run on the pore's project, because the tube's
  molecular model is a PQR file. VER-111 is amended to say so (`24ebb1e`).
- A holder's `hold` casts what the history hands back instead of raising `TypeError`, which VER-88 refuses.

**Open:** none.

**Next:** The main session lands these commits with `--lease 96af9feb3de2bda1ea74e57acdcb2b937680e350`. A fresh
Opus 5.5 helper at high then runs `/np-implement wp 8.22` from item 5 of
`docs/plans/phase-8/wp8.22-undo-and-redo.md` (the front end: `web/src/frame/commands.ts`, `store.ts`,
`TitleBar.tsx`, `Palette.tsx`, `platform/commands.ts` and `workbench-api.d.ts` with the example's copy). It runs
`uv run just web` before `tests/tier1/test_gui_plugins.py` and `test_gui_frame.py`. On this host, Playwright's own
browser is missing, so it runs browser tests with
`NANOPNP_REQUIRE_BROWSER=1 NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. The frame's
server side is ready: the read `frame/history` answers `{undo, redo}` labels, and the writes `frame/undo` and
`frame/redo` take `root` and answer `{label, item, path}`.
