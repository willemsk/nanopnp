# Code review wp0.1201-2: the screen items with no owning phase, the package's review

2026-12-30 · PR #1222, base `af286a2`, head `18af032` · scope: `git diff af286a2...18af032`, against the plan
[`records/plans/standalone/wp0.1201-screen-items.md`](../plans/standalone/wp0.1201-screen-items.md), VER-142 (a) to (o),
VER-102, VER-103 (y), VER-106, VER-107, VER-112, VER-114, VER-116, VER-117, VER-121, VER-125, §5.3.5 and RUL-0.1201-1 to
RUL-0.1201-3 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's five leads · status: completed. The plan's
review is [`wp0.1201.md`](wp0.1201.md); REV-0.1201-1 to REV-0.1201-4 stay open and are not repeated here.

Checks run: the server's, the frame's, the platform's and the plugins' changes read against D1 to D18 and VER-142; the
specification's and the design document's changes read word by word; each new glossary entry read against the clause that it
names; the documentation site's addresses asked; the new and changed tests read against the test scope. Three faults were shown
by a test that fails without the fix: the layout that came back (lead 3), the counts (lead 4) and the dashes (finding 7).
Tests run: `tests/tier1/gui/test_gui_analysis_side.py`, `test_gui_frame_side.py`, `test_gui_plugin_side.py` and
`test_gui_answers.py`; `web/tests/frame/{stacking,layout,form,tools}.test.ts`, `web/tests/views/{map,linked}.test.ts` and
`web/tests/suites/analysis.test.ts`; all pass. The browser suite was not run: no fix needs the page and the server together.
No benchmark, no gate, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Leads 1 to 5 are the hunt's, in its order. *Fixed* means in the commit `fix: close the
review gaps in the screen items`.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/suites/analysis/tree.py:265`; specification axis (D8; VER-112 (l)) | The hunt's lead. `_leave_out` ran for the choosers too, which draw no study's row, so like runs of two studies read alike and the wrong one could be plotted. Confirmed: the plan's grounding says that the choosers need the study. The head of the pane names the item alone by D8, and the form under it says the run whole, so the head stays | Fixed: the study is left out of the drawn tree alone. VER-112 (l)'s test asks for it in each choice; `analysis/solved` is recorded again |
| 2 | Important | `web/src/frame/Form.tsx:51`; specification axis (D4; VER-142 (m)) | The hunt's lead. *Read more* opened a page that does not exist. Confirmed: the site answers 404 without `/en/latest/` and 200 with it. The test held the wrong address | Fixed, with the test. The same fault of *Guide* is finding 11 |
| 3 | Important | `web/plugins/analysis/index.ts:134`; specification axis (D6; VER-142 (k)) | The hunt's lead. The layout waits for two reads and then selects a node, which brought the user back to Analysis. Confirmed by a test | Fixed: the host gives a layout `shown()`, asked after the reads. An addition to the plugin interface, in the guide and the changelog; VER-142 (k) and a test hold it |
| 4 | Minor | `src/nanopnp/gui/workbench/suites/analysis/marks.py:308`; specification axis (VER-142 (d); WB-21) | The hunt's lead. *Numbers* wrote 0 and 12 clamp activations as `0.000` and `12.00`, and *Quantities* as `0` and `12`. Confirmed | Fixed: a count and a zero keep no decimals, by the rule of *Quantities*. VER-142 (d) says so, and its test holds it |
| 5 | Minor | `web/src/platform/workspace.ts:402`; specification axis (D3) | The hunt's lead. A maximised area is restored as the window crosses 768 px. The behaviour is as said | Refuted as a fault: the plan decides it ("A crossing reads `saveShown`, restores a maximised area"), and the test of VER-142 (h) on a maximised area asserts it. No arrangement is lost |
| 6 | Important | `web/src/frame/frame.css:2379`, VER-142 (h), WB-162; specification axis (RUL-0.1201-3) | The build, the clause and the ruling did not agree. The ruling says "at least 480 px high" for each area; an area measured 473 px, because the separators and the dock's edges stood within the 480 px, and VER-142 (h) and WB-162 had been reworded to the build | Fixed on the ruling's side: each area under another adds 496 px to the view area, so that each is 480 px or more. VER-142 (h) and WB-162 say "at least 480 px" again, VER-102 (q) says how the height is counted, and both test files measure each area. A view area that holds one area alone keeps its 480 px, as before |
| 7 | Important | `web/plugins/views/map/draw.ts:492`; specification axis (VER-142 (n)) | `dashedAt` outlived the canvas. A map that rested, or whose context the browser took, was laid anew with whole lines and the same camera, so its dashes were not cut: the probe and the lumen radius then differed from the outline by colour alone, and from their key. Confirmed: 241,465 inked pixels in place of 241,035 | Fixed: each laying forgets where the dashes were cut. VER-142 (n) and its test hold it |
| 8 | Minor | `src/nanopnp/gui/web/glossary.py:357`; standards axis | The source of *Stabilisation* was §5.5, the extension points | Fixed: §6.4 |
| 9 | Minor | `specification/07-verification/02-tier-1.md:119`, `specification/history/*.holds.yaml`; standards axis | VER-142 still said "the tests written so far" and that the items add the others, and RUL-0.1201-1 to RUL-0.1201-3, RUL-0.1151-10 and RUL-p1150-18 were open on a delivered package | Fixed: the clause lists its tests, and each ruling names what holds it |
| 10 | Minor | `tests/tier1/gui/test_gui_analysis_side.py:614, 2161`, `tests/tier1/gui/test_gui_frame_side.py:928`; standards axis (`.claude/rules/tests.md`, test scope; §8.2.13 N1) | Three tests hold the workbench's words or a link, and neither VER-142 nor the plan's rows name them: `test_a_plot_group_over_one_run_leads_to_that_run_in_studys_runs`, `test_ver142_d_two_runs_with_no_unlike_number_say_which_it_is` and `test_ver142_c_ph_and_layer_name_no_term` | Dropped in the commit `test: drop tests outside the test scope` |
| 11 | Minor | `web/src/frame/Help.tsx:42`; older code | *Guide* in the help opens `https://nanopnp.readthedocs.io/guide/`, which is a 404 too | Left to the author, as older code (RUL-p988-4). *Recommendation:* export `DOCUMENTATION` from a module of the frame and use it in both places |
| 12 | Minor | `web/plugins/analysis/index.ts:157`; older code | *Lay out as tiles* waits for the tree and then opens its views without asking whether Analysis is still shown, so a user who leaves at once has them in the other suite's dock | Left to the author, as older code (RUL-p988-4). *Recommendation:* take `shown` of finding 3 and return where it is false, one line |

## Checked and found true

- **The time (D5; VER-142 (a)).** `written_at` is the one writer; its offset is the one in force at the time, since
  `astimezone()` takes the zone for each time, and the test writes both sides of summer time out by hand.
- **The layers (D2; §5.3.5; VER-142 (b), (j)).** `shown` leaves the file where true, both scenes and their bars read `drawn`
  alone, and the form reads every layer. The swatch runs from negative to positive, as the bar does.
- **The column (D3; VER-142 (h)).** `stacked` and `widened` are pure, an area is known by its tab bar, and the tree saved while
  narrow is the wide one. A layout's own arrangement runs outside the hold and is stacked after it.
- **The terms (D4; VER-142 (c)).** The 17 new entries agree with PHY-01, PHY-02, PHY-05, PHY-09 to PHY-11, PHY-20, NUM-02, §6.4
  and the case schema. The bias is the driven electrode's against the grounded one, on either side.
- **The numbers (D7; VER-142 (d)).** Each value is the library's times one factor, the difference is not taken from rounded
  numbers, and a first value of 0 has no share.
- **The lines (D9; VER-142 (e), (n)).** `legible` works in the bytes drawn, so that rounding brings no line under 9:1; the root
  of 9 is the 3:1 that one of the two always holds. The isolevel's line and the built outline come from one stored level.
- **The cameras (D11; VER-107 (c), VER-106 (m)).** 1.2 for Meso's side view alone; *Orientation* and the cut stay at 2.5.
- **The blocked marks (D14; VER-142 (f), (o)).** The reason is the form's own note, from one function.
- **The interface.** `examples/plugin/src/workbench-api.d.ts` equals the workbench's, by bytes.
- **The author's marks.** All 12 cards are *keep*. The later change, the trailing zeros, is as VER-142 (d) says.
- **The tests kept.** No tolerance moved and no test was skipped. The test of a long choice now asks for the value in sight,
  which is stricter than its tooltip.
- **Physics and numerics.** The diff changes no form, flux, boundary condition, gate or solver tolerance.
