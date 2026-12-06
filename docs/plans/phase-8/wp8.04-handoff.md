# WP8.04 hand-off

**Step.** Implement, at the checkpoint of item 4: items 1 to 4 of
[the plan](wp8.04-the-frame.md) are done and ticked; item 5, the boards, is next.

**Done.**

- `78691b0` feat: the kit's React, React Aria and Biome, pinned (WP8.04 item 1)
- `492e36d` feat: the frame's seam: the form, the project's workspace, the frame's reads and writes (WP8.04 item 2)
- `7ada96b` feat: the host's frame, first cut (WP8.04 item 3)
- `ea8213e` docs: WP8.04 compaction checkpoint (WP8.04 item 4)

**Measured.**

- `uv run just web`: 11 s with both `npm ci` runs, in this container, Node 22.23.5; 31 bundled packages, 18 of
  them new (the plan's Grounding is corrected at item 1).
- The host's module: 747 kB, 215 kB compressed (`build.mjs` raises Vite's warning limit to 1000 kB).
- `tests/tier1/test_gui_frame.py`: 6 tests, VER-102 (a) in the four states, (b) and (c), 32 s;
  `test_gui_plugins.py` 9 tests, 3.3 s; `test_gui_workbench.py` 1 test, 2.2 s; each with `NANOPNP_CHROMIUM` set
  to `/opt/pw-browsers/chromium-*/chrome-linux*/chrome` and Node on `PATH` from `/opt/node22/bin`.

**Decided.**

- `app:settings` takes `Accel Alt S`: `Accel ,` splits as a chord sequence. A function key alone, `F1` for
  `app:help`, is allowed outside a view (`platform/commands.ts`, `modified`).
- An installed plugin named `frame`, `app` or `workspace` is refused at the server's start, as `register_own`
  refuses an own name (`gui/workbench/frame.py:register`); the listing leaves out a plugin with no module.
- `listed_changes`, `unit_of` and `KINDS` move to `gui/web/changes.py`, free of NiceGUI.
- Another project opened reloads the page, which then restores that project's workspace.
- The dock's repairs carried so far: each tab names its panel, the close icon is hidden and Delete on a tab
  closes it, each separator is focusable, named, valued and moved by the arrows. Not yet: the keyboard order
  across areas and a tab made current on release, the trial's repairs 4 and 5, which K11's measure at item 11
  needs.
- First cut only, for item 8: the settings edit `keys` as JSON text; a text field commits each keystroke; the
  `about` plugin is unchanged; VER-102 (d) to (g) are not written yet.
- `tests/tier1/test_project.py::test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record` fails here
  without `OMP_NUM_THREADS=1`, on `main` too; the gate sets it, and it passes.

**Open.** None.

**Next.** Start item 5, the boards: read `.claude/skills/np-gui/` and `.claude/scripts/gui/shoot.cjs`,
`kit.cjs` and `digest.py`, then build `.claude/scripts/gui/render_workbench.py` and the `boards/` plugin as the
plan's *The boards* says, with `/np-implement wp 8.04` on Opus 5.5 at high effort.
