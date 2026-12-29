# Code review wp8.29-3: Sweep's form, part 2 of 2

2026-12-23 · PR #1038, base `5d340119`, head `83d530a5` · scope: `git diff 5d340119...83d530a5`, items 10 to 17 of the
plan
[`docs/plans/phase-8/wp8.29-the-sweeps-generators-and-the-cluster-script.md`](../plans/phase-8/wp8.29-the-sweeps-generators-and-the-cluster-script.md),
against VER-123 (j) to (m), VER-108 (g), VER-122, FR-24, FR-25, FR-31, FR-39, CON-07, QR-13, WB-46, WB-82, WB-119,
WB-144, WB-145, RUL-8.29-1 to RUL-8.29-7 and RUL-P8.4-12 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review`
hunt's nine leads · status: completed. Part 1's review is [`wp8.29-2.md`](wp8.29-2.md), the plan's
[`wp8.29.md`](wp8.29.md).

Checks run: the server's side, the front end, the tests and the documentation of the diff read against D5 to D10. Each
new side test was run on the reviewed head's code and failed there. The browser test of finding 6 failed on the reviewed
front end, and that of finding 7 with finding 6's fix alone. A throwaway test, not kept, timed a plan without its
forecast: 0.4 s for 100 points and 5.6 s for 1,000. Tests run, all passing with the fixes:
`tests/tier1/gui/test_gui_study_side.py`, `tests/tier1/gui/test_gui_follow.py`, `tests/tier1/architecture/`,
`tests/tier1/validation/test_error_base.py` and `tests/gui/suites/test_gui_study.py`. Not run here: Safari, which
finding 6 names; the other browser files; macOS and Windows. No gate, no benchmark, no sweep and no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 9 are the hunt's leads, all confirmed.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/suites/study.py:1340`; specification axis (WB-144; VER-123 (j)) | Confirmed. In a project with no `sweeps/` folder, linking a CSV of `inputs/` was refused as not there | Fixed: the folder is made before the CSV is read. New test |
| 2 | Important | `src/nanopnp/gui/workbench/suites/study.py:1506`; specification axis (WB-144) | Confirmed. An uploaded CSV whose link is refused stayed in `inputs/`, and refused the corrected file its name | Fixed: the copy goes with the refusal, unless a file of that name stood before. New test |
| 3 | Important | `src/nanopnp/gui/workbench/suites/study.py:2627`; specification axis (WB-144) | Confirmed. After a restart *Keep the file linked* read off beside a linked CSV, so a replacement ended the link in silence | Fixed: until the user sets it, the toggle is on where the sweep links a CSV. It still starts off elsewhere, as RUL-8.29-7 says. WB-144 states it. New test |
| 4 | Important | `src/nanopnp/gui/web/runs.py:339`; numerics axis (VER-123 (l)) | Confirmed. The Slurm limit was twice a time taken at *Threads per solve*, or from a neighbour's solution, while the script pins one thread and a point whose neighbour failed climbs the full ladder | Fixed: the limit is twice the longest point's time, counted cold and times *Threads per solve*, and the library's 2 h at least in place of 10 min. The plan's row is corrected. New test |
| 5 | Important | `src/nanopnp/gui/workbench/suites/study.py:2376`; specification axis (VER-123 (b), (c)) | Confirmed. The plan's own warnings, a Sobol count that is no power of two among them, were printed by the command line alone | Fixed: *Plan* holds them. New test |
| 6 | Important | `web/src/frame/Info.tsx:77`; specification axis (WB-119) | Confirmed in Chromium. A press on an explanation's own text shut its box | Fixed: the box takes the focus of such a press. The browser test covers it |
| 7 | Important | `web/src/frame/Info.tsx:77`; specification axis (WB-119) | Confirmed in Chromium. The glossary opened from an explanation's term gave the focus back to no control | Fixed: the symbol takes the focus before the glossary opens, and has it again after. The browser test covers it |
| 8 | Important | `src/nanopnp/gui/workbench/suites/study.py:1449`; numerics axis | Confirmed by reading and by the time of 1,000 points. A mistyped count was written, then planned at each read of the form | Fixed: the form refuses a sweep of more than 10,000 points before a value is made, and a CSV of more. The figure is this review's choice, about a minute of planning; a sweep file written by hand has no limit. Two cases in the tests of the refusals |
| 9 | Important | `src/nanopnp/gui/web/study.py:806`; specification axis (WB-144) | Confirmed. A refusal for want of permission stood after the permission was given | Fixed: a linked CSV's stamp holds the time its state changed. Windows keeps no such time, so there the CSV or the sweep must be written again. New test, skipped on Windows |
| 10 | Minor | `src/nanopnp/gui/web/study.py:831`; standards axis (tests: every platform) | Doubt, from reading. The refusal of a CSV was shortened with `/` alone, so Windows would show the whole path, and the test of its words would fail in the nightly run there | Fixed: the CSV is named from the project's root, whatever the separators |
| 11 | Minor | `src/nanopnp/gui/workbench/suites/study.py:1587`; specification axis (WB-144) | Confirmed by reading. An unread CSV among several axes, a form with no rows, held *Run sweep* with "Its axis says why.", though a note says it | Fixed: the words name the note there. No test |
| 12 | Minor | `specification/07-verification/02-tier-1.md:103`; standards axis (records) | Confirmed. VER-123 (d) did not name part 1's refusal of a cell that gives no value | Fixed: (d) names it, and (j) to (m) hold what findings 1 to 9 add |

**Left to the author:** nothing blocks the merge. One recommendation: the plan's warning of an axis that no warm start
crosses (`src/nanopnp/sweep/plan.py:649`, older code) speaks of coefficient vectors and Newton. Finding 5's fix now shows
it in *Plan* for an axis of models, so its words should be made plain in a later change.

## Part 1's two findings

- **An edited linked CSV leaves the old plan (its finding 6).** Closed: `planned` keeps a plan under the stamps of the
  CSVs that the sweep names, and `follow.py` names Study's topic for each, in `inputs/` and outside.
- **A CSV that is gone or refused shows as no axis (its finding 7).** Closed: `read_sweep` reads the file again with its
  CSVs unread, and the form shows the axis by its file with the reason, holds *Run sweep*, and takes another CSV or the
  axis's removal.

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped. Each test of the diff is of a claim that VER-123 (j) to (m) or
  VER-108 (g) names.
- **One source of each answer (QR-13).** The values, the sample's points, the estimate's sentence and the script's texts
  are the library's.
- **An origin (D2).** It is written only where declared, 0 of a recipe included, and follows its value as the row
  changes.
- **The marks (RUL-8.29-5 to RUL-8.29-7).** The symbols, the names above their boxes, the fold and the path of
  *Browse…* are Sweep's alone; [REV-8.29-1](../project/review/REV-8.29-1.md) holds the other screens.
