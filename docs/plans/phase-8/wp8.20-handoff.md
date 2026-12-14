# WP8.20 hand-off

**Step:** implement; items 1 to 3 are built and the item 4 checkpoint is ticked. Item 5 comes next.

**Done:**
- `c9a85e8` feat: the library renames and deletes a model, and reads a typed number (WP8.20 item 1)
- `ab84374` feat: a queue per project, the frame's model writes and kept reads (WP8.20 item 2)
- `53807cb` feat: checks' verdicts, every item's states in one read, typed numbers served (WP8.20 item 3)
- `95a7bdb`, `40c087a`, `ea97754`, `cc58bdd`: the ticks for items 1 to 4

**Measured:**
- `test_project.py` and `test_variables.py`: 30 passed. Under `-n 4` without the thread variables,
  `test_fr32_qr08_…rebuilt_to_its_record` drifted by 1.15e-5 on `route_agreement.relative_difference`, a
  value near 2e-10. It passes with `OMP_NUM_THREADS=1`, which `CLAUDE.md` requires for a parallel run, so the
  drift comes from threading and is not a regression.
- `test_gui_frame_side.py`: 4 passed in 3.3 s. `test_gui_frame.py` with the four side files and
  `test_gui_workbench.py`: 62 passed in 71 s. The five suites' browser files: 69 passed in 257 s (`-n 4 --dist load`).
- `uv run just web` still prints its nine `noDescendingSpecificity` warnings, which item 6 removes.

**Decided:**
- `ProjectModels.rename` and `ProjectModels.delete` drop every saved view whose id's `item` (the query of
  `<kind>?…`) names the model. An area left empty goes, and so does a suite left empty. A deletion is refused
  with "<name> is used by the study a, the linked variant b and the continuum model c. Choose another model
  there first." A deleted model's copied variants lose `variant_of` and keep their values.
- `typed_number` refuses with "v is not a number. …", "3 V is not in nm." ("a pure number" where the path is
  dimensionless) and "2.5 is not a whole number." `served.number_typed` reads a path that is not a case path's
  number as a pure number and returns a float for a float field.
- *Retry*: a build retries through `dataclasses.replace(self).build(upto)`, and a run or a rebuild calls its
  `queue_run` or `queue_rebuild` again. A sweep point re-queues that point alone, and the sweep is collected
  once every entry has ended. `EntryView` gains `steps` (`{done: rung index + 1, of}`) and `again` (bool).
- `Opened.queues` is keyed by project root. The first project opened after none takes the queue held without
  one. `new-project` logs its import in the new project's queue. `Opened.tick(limit)` gives each queue the limit
  less the other queues' running entries, then sets every limit again after the ticks.
- `FrameSide` caches `_problems` and `listed_changes` under (`events.published`, root, bench, file stamps).
  Without `events`, as in `test_gui_study_side.py`, it caches nothing.
- `every_state` leaves out an item whose states read is refused (`REFUSED`). Notes marked `verdict`: Continuum's
  gate (unbuilt, and passed in `ok`) and refusal, Molecular's refusal, Meso's verdict (`ok`) and every measure
  note (the passed one in `ok`).
- Item 3's `ok` tone shows only on Continuum's and Meso's notes, which the `workbench` render's boards do not
  hold, so `/np-gui render` was not run for it. Item 13's K marks and the digest show it.
- The browser runs need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, because
  Playwright expects build 1255, which this host lacks.

**Open:** none.

**Next:** the main session lands these commits with `--lease ac702e1117b5a1ebc6d2594ebd35ed70608ce4b3`. The next
helper then starts item 5. First it reads the plan's *Item 5* details and D1 to D3, then
`web/src/frame/ActivityBar.tsx`, `App.tsx` and `Properties.tsx`, and runs `uv run just web` before any browser test.
Item 5 needs `test_gui_frame.py`'s (q), which is new and is VER-102 (q) in `specification/07-verification/`. Read it
with `uv run .claude/scripts/clause.py VER-102`.
