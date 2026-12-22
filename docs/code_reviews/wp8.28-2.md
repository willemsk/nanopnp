# Code review wp8.28-2: Study's runs, part 1 of 2

2026-12-22 · PR #1016, base `fc69063e`, head `e6f9ea12` · scope: `git diff fc69063e...e6f9ea12`, items 1 to 11 of
the plan [`docs/plans/phase-8/wp8.28-studys-runs-and-setup.md`](../plans/phase-8/wp8.28-studys-runs-and-setup.md),
against FR-25, FR-27, FR-31, FR-32, QR-13, QR-16, VER-121 (a), (b), (d) to (g) and (i) to (k), VER-103 (z),
VER-102 (o), VER-108 (h), WB-98, WB-102, WB-138, WB-140, WB-141, RUL-8.10-6, RUL-8.10-7, RUL-8.22-2, RUL-8.28-1,
RUL-8.28-2, RUL-P8.4-16, RUL-P8.6-4 and §5.3.5's NOTE · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review`
hunt's five leads · status: completed. The plan's review is [`wp8.28.md`](wp8.28.md).

Checks run: the whole diff read against the plan's decisions, D1 to D9 and D12. The new tests of findings 1 and 3, and
the assertion of finding 4, were run on the reviewed head's code and failed there. Finding 2's refusal and finding 5
were each checked by a throwaway script, not kept. Tests run, all passing with the fixes:
`tests/tier1/gui/test_gui_study_side.py`, `test_gui_frame_side.py` and `test_gui_scenes.py`;
`tests/tier1/api/test_project_sweep_points.py`, `test_results_manifests.py` and `test_project_stale.py`; and the browser
files `test_gui_views_others.py`, `test_gui_study.py` and `test_gui_plugins.py`. No gate, no benchmark, no
`--nightly`, no other browser file: `test_gui_frame.py`, which holds VER-102 (o), was read and not run.

## Findings

Line numbers are the reviewed head's. All five are the hunt's leads.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/runs.py:345`; specification axis (WB-140; RUL-8.28-1; D8) | Confirmed. A point waited only for the earlier waves of its own call, so with *Solves at once* at 2, *Retry failed* followed by *Run the rest* started a point beside the root it starts from, and it solved cold | Fixed: a point waits for each entry of its sweep that has not ended and is of an earlier wave, whichever call queued it. New test of VER-121 (f) |
| 2 | Important | `src/nanopnp/gui/web/runs.py:310`; standards axis (user-facing messages) | Confirmed. *Retry* on a point's queue line answered with a server error where the sweep's plan was gone or malformed | Fixed: `queue_points` refuses such a plan with a `SweepPlanError` that names the file from the project and says to run the sweep again; the entry keeps its *Retry*. No test, as the refusal is no gate |
| 3 | Important | `web/plugins/views/table/view.ts:747`; specification axis (QR-16; VER-103 (z)) | Confirmed. In a table of more than 200 rows, a focused group's header scrolled out of the page took the focus with it to the document | Fixed: the table takes the focus, as for a row. New test of VER-103 (z) |
| 4 | Minor | `web/plugins/views/table/view.ts:1000`; specification axis (QR-16) | Confirmed for Ctrl and Command with Left or Right, which folded the sweep and stopped the browser's own action. The lead's case, Alt and Left, did not fold in Chromium: a press sent no write, since the workbench takes that chord for *Back* first | Fixed: a chord moves and folds nothing. Asserted with Ctrl and Left in the test of the arrows |
| 5 | Important | `src/nanopnp/api/sweep.py:453`, `src/nanopnp/gui/workbench/suites/study.py:2114`; specification axis (RUL-8.28-1) | Confirmed. The question says "Solved points keep their results.", and a point solved before that is running again when the sweep is cancelled loses them: `run_point` writes `cancelled`, with no numbers, over its `ok` member file. It also happens with the solve still in the store, wherever the cancel is seen before the walk ends. The run's own folder and its record stay whole | Fixed after the review, as recommended. The review left it to the author, since `run_point` is older code and the fix changes what Python and `nanopnp sweep` leave on disk; the carrying session decided it on 22 December 2026 under the author's delegation of that day ("Use your best judgement on decisions"), so it is no ruling of the author's. A cancelled member leaves an `ok` file of its own point in place, and one that fails replaces it (§5.3.4). `run_point` still returns the member as cancelled, so the queue reads *stopped* while the point reads *solved*. New test of VER-38 |

## For part 2

VER-121 (f) and the plan's item 7 say that a point is queued "after the entries of earlier waves it queued". This stays
true and no longer says all: it now waits for those queued before too. Part 2 rewrites the same row of §7.2, so the
words are left to it. *Recommendation:* "after the entries of earlier waves that have not ended".

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped. Each new test is of a row of VER-121, VER-103 (z), VER-102 (o)
  or VER-108, or names the silent failure it catches.
- **A point's state (D4; RUL-8.28-1).** An entry says it until it ends, then an `ok` member file outweighs a dropped
  entry; `sweep_points` marks a member refused for the exit classes of a case and a gate alone.
- **The cache of records (D6).** The stamp is taken before the read, so a file written meanwhile is read again, and
  `staleness` still reads the run's own files each time.
- **The pace (D7).** A topic heard within the pace leaves one timer, which the next read clears, so the last is kept.
- ***Manifest* and *Differences* (D9).** The titles cover the eight groups. A number equal in both runs is left out, and
  a number is written with the figures that tell the two apart, in the unit of its key.
- **The order of the two buttons.** *Run the rest* pressed before *Retry failed* starts its points cold where their root
  failed. RUL-8.28-1 asks for a warm start "where there is one", so this is as ruled.
- **Layering and guards (QR-13, CON-07, CON-09, CON-10).** The library answers the points and the differences, the page
  compares nothing, and no dependency is added. No form, flux, boundary condition, gate or tolerance changes.
