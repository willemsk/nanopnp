# Code review wp8.28-3: Study setup, the map and a table's columns, part 2 of 2

2026-12-22 · PR #1018, base `5662cc58`, head `2c405678` · scope: `git diff 5662cc58...2c405678`, items 12 to 18 of
the plan [`docs/plans/phase-8/wp8.28-studys-runs-and-setup.md`](../plans/phase-8/wp8.28-studys-runs-and-setup.md),
against FR-25, FR-27, FR-31, FR-32, QR-13, QR-16, CON-07, CON-09, VER-121 (c), (d), (h), (j), (l) and (m),
VER-103 (aa), VER-108 (c), WB-82, WB-102, WB-142, WB-143, RUL-8.28-3 to RUL-8.28-6, REV-8.28-1 and REV-8.28-2 ·
reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's six leads and the rebase's two points · status:
completed. Part 1's review is [`wp8.28-2.md`](wp8.28-2.md); the plan's is [`wp8.28.md`](wp8.28.md).

Checks run: the whole diff of code, tests, clauses and guide read against the plan's D10, D11 and D13 and the author's
marks. The new tests of findings 1, 2, 3, 5 and 7 were run on the reviewed head's front end and failed there; finding
8's verdict was read from a throwaway test before its fix, not kept. Tests run, all passing with the fixes:
`tests/tier1/gui/test_gui_study_side.py`, `test_gui_follow.py` and `test_gui_frame_side.py`;
`tests/tier1/post/test_qoi_stage.py`; `tests/tier1/sweep/test_forecast.py` and `test_study.py`;
`tests/tier1/api/test_project_preflight.py` and `test_models.py`; and, as the tab bar, the form and the table are
every suite's, the browser files of `tests/gui/suites/`, `views/test_gui_views_others.py` and `frame/`'s
`test_gui_frame.py`, `test_gui_frame_layout.py`, `test_gui_frame_robust.py`, `test_gui_frame_undo.py` and
`test_gui_plugins.py`, 323 tests. No gate, no benchmark, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 6 are the hunt's leads, 7 and 9 the rebase's points, 8 the
reviewer's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/plugins/views/table/view.ts:933`; specification axis (WB-143; VER-103 (aa)) | Confirmed. The longest text was measured by its words alone, so a head lost its arrow's room and a sweep's name its chevron's: in the gallery, *Symbol* and *Current* were cut by the command that shows every text whole | Fixed: the widths are those of a hidden copy of the table laid out with no width set and no name cut, so each holds its padding, arrows and marks. New test of VER-103 (aa), and an assertion in the command's |
| 2 | Important | `web/plugins/views/table/view.ts:935`; specification axis (WB-143) | Confirmed. In a table of more than 200 rows only the rows drawn were measured | Fixed: the eight rows whose plain text is widest in the column, of all the scene's, join the copy. New test of VER-103 (aa) |
| 3 | Important | `web/src/host.css:71`; specification axis (WCAG 2.2 1.4.10's fix; VER-121 (j)) | Confirmed. In a bar scrolled sideways Lumino measures the tabs as unscrolled, so one let go 8 px on jumped over its neighbours | Fixed in `PressedTabBar`: the places Lumino takes at a drag's start are moved by the bar's scroll. It reads a private field of the pinned Lumino 2.11.0, which the new test of VER-121 (j) guards at an update |
| 4 | Important | `src/nanopnp/gui/workbench/suites/study.py:468`; specification axis (D13; VER-121 (h)) | Confirmed. *Run all not run* asked the check of the case alone, so a study that a stage refuses was counted and queued, while D13, the guide and the design document say that no check refuses it | Fixed: a study `preflight` refuses is neither counted nor queued. An answer takes 12 to 22 ms on the test's studies and is kept. Asserted in the test of the button; the plan's item 14 says so |
| 5 | Important | `web/src/frame/Form.tsx:355`; specification axis (VER-108 (c)) | Confirmed. An earlier tick's read that landed while a later tick was being written unticked its box, and the next tick sent the list without it | Fixed: a box keeps its tick until a read shows it, or until the second read after the writes are answered. New test of VER-108 (c). Two browser tabs that tick within one read of each other can still overwrite one another, as the field sends its whole list, which is the `multi` kind's contract in the plugin interface |
| 6 | Important | `src/nanopnp/gui/web/study.py:741`; specification axis (WB-142; VER-121 (h)) | Confirmed for a run made by another process: the kept answer outlived it. The new run's record is now read, and the map, which did not hear of such a run, does | Fixed: the times of the study's run records join what the answer is kept by, and the map listens on `analysis:results`, which the server's follower names for a run made elsewhere, and not on `study:run`, which moves twice a second in a solve. New test of VER-121 (h). A store cleaned by another process is left: see below |
| 7 | Minor | `web/plugins/views/table/view.ts:1179`; specification axis (QR-16) | Confirmed. Ctrl, Command or Alt with Left or Right on a column's edge set its width and stopped the browser's own action, as finding 4 of `wp8.28-2` did for a row | Fixed: a chord on an edge does nothing. Asserted with Ctrl and Left in the test of the keys |
| 8 | Important | `src/nanopnp/api/project/studies.py:319`, by `src/nanopnp/post/stage.py:157`; specification axis (WB-142; RUL-8.28-3) | Confirmed. For a study with no mesh built, *Before the run* said *Ready to run* although the run would be refused at its quantities, after the whole solve: an output that only a sweep gives, as `mesh_error`, was checked after the mesh was read, which a walk that is only keyed does not have | Fixed: the quantities' stage checks the outputs before it reads the mesh; its key is unchanged. A sweep's points are asked for no such output, so no forecast moves. Asserted in the test of a refused run |
| 9 | Minor | the plan, *Item 7*; standards axis (records) | Confirmed. "after the entries of earlier waves it queued" no longer says all | Fixed: "that have not ended", as VER-121 (f) |

Two comments that said the summary stands under the map now say beside it, and a broken line of the changelog's note is
joined.

## Left to the author

- **A store cleaned by another process** (doubt, minor; `src/nanopnp/gui/web/study.py:741`). *Before the run* keeps its
  answer until the tool is shown again, a queue entry ends or a file is edited. The workbench follows no other process's
  clean-up of the store anywhere. *Recommendation:* leave it to WP8.15, which measures the map, as watching the store's
  folders costs a look at each.
- **A run outside the workbench is not listed until *Runs* is read again** (confirmed by reading, minor; older code:
  `LIST_TOPICS`, `src/nanopnp/gui/workbench/suites/study.py:166`). The follower names `study:run` and
  `analysis:results`, and *Runs* and the form listen on neither. *Recommendation:* a review item; add
  `analysis:results` to `LIST_TOPICS`.
- **A run asks for an output that only a sweep gives, and is refused after its solve** (confirmed by reading, minor;
  older code: `src/nanopnp/post/stage.py`, `src/nanopnp/pipeline/run.py`). The run keys each stage as it reaches it, so
  hours of solving end in that refusal. *Recommendation:* a review item; check `outputs:` where the case is resolved.
- **The first press in a view moves a narrow page** (confirmed, minor; older code: the active view's part of the
  properties pane). At 320 px, where the frame stacks, the first press in a view adds the *Active view* section above
  it, and the page moves some 600 px under the pointer, so a drag begun there is lost. *Recommendation:* a review item.

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped: each is of a row of VER-121, VER-103 (aa) or VER-108 (c), or
  names the silent failure it catches.
- **`preflight` (D11; VER-121 (c)).** It keys the walk a run takes and builds nothing; its time is that of the newest
  run that built every stage left to build; a cached stage never counts. What it raises is worded as the plan's.
- **`Outputs` (D10).** The value holds the known words alone, each written word is checked, and the order is
  `options_at`'s.
- **The rulings.** The summary's place and its 660 px, a point's name in *Runs* and the whole label elsewhere, and the
  fit of *Differences* are as RUL-8.28-4 to RUL-8.28-6 say, each with its pointer, its row in `holds.yaml` and its test.
- **REV-8.28-1 and REV-8.28-2.** The first is fixed as it says; the second is open with its cause not looked for.
- **Layering and guards (QR-13, CON-07, CON-09, CON-10).** The library answers the build, the reuse, the time and the
  values, the page computes no number, and no dependency is added. No form, flux, boundary condition, gate or tolerance
  changes.
