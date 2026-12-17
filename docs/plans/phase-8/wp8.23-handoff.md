# WP8.23 hand-off, implement

- **Step:** implement; items 1 to 11 are done, item 11 being the compaction checkpoint. Item 12, the measures, is
  next. No PR is open for the package yet.
- **Done:**
  - `209802d` fix: an item's file is replaced whole, never seen half written
  - `637bc20` feat: the example's suite, notes, job, tab and five fields (WP8.23 item 10)
  - `2309776` docs: tick WP8.23 item 10
  - the checkpoint's tick and this note, in `docs: WP8.23 hand-off, item 11's checkpoint`
- **Measured:**
  - `test_gui_plugins.py`: 14 browser tests in 15.1 s (`-n 4 --dist load`); the five new ones alone in 6.7 s.
  - `test_gui_frame.py`, `test_gui_plugin_side.py` and `test_gui_frame_side.py`: 108 of 109 passed in 77.1 s; the
    one failure is the cause of `209802d`, and the test then passed three runs of three.
  - `test_project.py`, `test_gui_history.py` and `test_plugin_items.py`: 74 tests in 31.7 s.
  - The three fast static files: 38 tests in 21.6 s.
- **Decided:**
  - The example (`examples/plugin/nanopnp_example_plugin/__init__.py`): suite `example` (Use, icon `example.svg`),
    kind `example:note` (*Notes*, model `NoteFile.model_validate`, template each field's default), setting
    `example.count-to` (10, 1 to 1,000), term *Example note* (`example:example-note`). The tool `example:note`
    holds `example.level` (slider 0 to 10), `example.window` (range), `example.tags` (multi: pore, salt, protein),
    `example.text` (code, 6 lines) and `example.colour`, each a key of the note's file, and the action `count`.
    The job is labelled `Count <name> to <n>` and sends `{note, count, of}` on `example:count` every 0.2 s; the
    view and tab `example:counts` show it in `output[data-counted]` with `data-count` and `data-of`.
  - The icon's `<svg>` carries `aria-hidden="true"`, as Biome's `noSvgWithoutTitle` asks of a file with no title.
  - VER-101 (i) to (m) share one module fixture, `noted`: `charged-tube`, the example's wheel alone, and
    `example.count-to: 500` in the config folder's `workbench.yaml`, so the job still runs when it is stopped.
    React Aria opens a suite's tooltip on a keyboard focus (`Shift`, then `focus()`); a hover did not open it.
  - VER-101 (l) uses the queue's *Stop*, which a running entry offers; the plan's *Cancel* is recorded as an
    Outcome. `plainEntry` read `Count first to 500` as a build's stage, so `EntryView.job` and `LineView.job` mark a
    plugin's job and the frame shows its label unchanged; ADR-004's *Plugins* states it.
  - `ProjectFolder.write_item` wrote with `write_text`, so a reader between the truncation and the write found an
    empty file (`test_ver102_u_a_changed_values_reset_writes_at_once`, once in five runs); it now uses
    `atomic_write_bytes`.
  - `changelog.d/wp8.23.md` gains item 10 and the two fixes; item 13 completes it. The example's `README.md` lists
    the new parts; `docs/guide/plugins.md` is item 13's.
  - No own screen moved apart from the queue's wording of a job, so no `/np-gui render` was run; item 12's `RUN`
    and item 14's digest cover the new parts.
  - In this container a browser test needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
- **Open:** none.
- **Next:** start item 12 of `docs/plans/phase-8/wp8.23-the-plugin-interface-opened.md`.
  1. Read the item's *Implementation details* entry, then `.claude/scripts/gui/gallery/gallery.py`, its
     `index.js`, and `frame.states.json` beside the frame's states.
  2. Register a suite, a kind, a tab and a tool of the five fields in the gallery, and add the states
     `plugin-suite`, `plugin-tab` and `plugin-menu`.
  3. Hand back `RUN` (`.claude/workflow/handbacks.md`) for the measures and K4's walk; the item is done when
     `docs/design/audit/wp8.23.json` holds them and the land's push gate passes.
