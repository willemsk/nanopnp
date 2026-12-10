# WP8.08 hand-off

**Step.** Implement, first helper: items 1 to 3 done and ticked; item 4 half done, unticked. The branch is
`claude/elegant-babbage-oofv8w`, restarted from `origin/main`; no package PR is open yet.

**Done.**

- `abba9ba` feat: the seam of Molecular (item 1); `f005088` its tick.
- `ab2a535` feat: the host's file field, a write's select and a view opened beside (item 2); `a9330d0` its tick.
- `8ac9dc5` feat: the molecule's picks, bar and theme background; the table's keys and filter (item 3); `cf4db32`
  its tick.
- `2eb04ed` feat: the structure's seven checks in the workbench's words, edit labels, glossary (item 4, D10 to
  D12's part).

**Measured.** None yet: the plan's measures are item 8's.

**Decided.**

- The interface's `Field` gains `send?(file: {name, data})`, the function a pane's file field takes a file of this
  computer by; `served.ts` gives a served `file` field one that writes `{field, file}`. The frame's store gains the
  dialog `file` and `choosing` (`Dialogs.tsx:ChooseFile`); `Browse`'s `files` is now a list of suffixes, a case
  file's `[".yaml", ".yml"]`.
- `openViews` splits a `beside` view off only where it is newly opened, is not the tool's first view, and the dock
  has one area.
- The molecule view's probe gains `loads`, `picked` and `background`; the table view's `kept` and `picked`. The
  table's rows are reached by the arrows from its region and picked by Enter or a click.
- The gallery (`.claude/scripts/gui/gallery/gallery.py`) gains the writes `pick-residue`, `pick-row` and
  `molecule-look`, a bar on its molecule, and keys and a filter on its table.
- The coverage check raised inside `detect_channel`'s loop carries `limit` = 2 / max(planes, 2); its words ask for
  at least max(2, ⌈limit × planes⌉) planes.
- `suites/molecular.py`'s reads and writes but `tools`, `states` and `exposed` raise `InvalidValueError(UNSERVED)`
  until item 5: VER-88 refuses a bare `NotImplementedError`. Item 5 removes `UNSERVED`.
- This container's Playwright lacks its default headless shell: run a browser test with
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome NANOPNP_REQUIRE_BROWSER=1`, as
  `gate.sh run` sets it. `tests/tier1/test_gui_screens.py` takes over 290 s here: the land's gate runs it.

**Open.** None.

**Next.** Item 4's rest, D1: move what `gui/web/tools.py:_MolecularPane` decides without NiceGUI into
`gui/web/molecular.py`, as the plan's *Implementation details*, "The logic (item 4)", lists (`chains()`,
`edits(staged)`, `readout(tool)`, `warnings(tool)`, `unbuilt(tool)` with the PQR model's reason, `build_held()`,
`Draft`, `draft(model)`, `prepare_choices`, `estimate`, `save_prepared`, and the module helpers `_draft` to
`LINKED_NOTE`), and have the classic pane call it. Then run `tests/tier1/test_gui_viewmodels.py` and
`tests/tier1/test_structure_axis.py`, commit `refactor: Molecular's logic in its model (WP8.08 item 4)`, tick
item 4, and go on with item 5 from `docs/plans/phase-8/wp8.08-molecular.md`.
