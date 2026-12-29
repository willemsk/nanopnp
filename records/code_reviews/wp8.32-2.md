# Code review wp8.32-2: the project tree, the map and the Library, the package's review

2026-12-22 · PR #989, base `1ee0996b`, head `2104e450` · scope: `git diff 1ee0996b...2104e450`, against the plan
[`docs/plans/phase-8/wp8.32-the-project-tree-the-map-and-the-library.md`](../plans/phase-8/wp8.32-the-project-tree-the-map-and-the-library.md),
FR-31, FR-32, FR-50, IF-09, QR-13, VER-78 (a), VER-102, VER-106 (h), VER-108 (b) and (f), VER-119, VER-120, §5.3.1's and
§5.3.5's NOTEs, WB-132 to WB-139 and RUL-8.32-1 to RUL-8.32-6 · reviewer: `np-reviewer`, Opus 5.6, with the
`/code-review` hunts' leads · status: completed. The plan's review is [`wp8.32.md`](wp8.32.md).

Checks run: the Python and TypeScript diffs read against the plan's decisions, the style sheets only in part; the hunks
resolved by hand in `9cd3b3d` and `7b8a68b` compared with the automatic merge of both sides. The tests of findings 1 to 5,
7 to 9 and 13, and the map's part of 14, were run on the reviewed head's `src/` and failed there. Finding 12's browser
test was run with the fix alone; findings 6, 10 and 11 have no test of their own. Tests run, all passing with the fixes: the Tier 1 files of `api` (`test_project.py`,
`test_project_library.py`, `test_project_forks.py`) and of the workbench (Library, Study, Physics, Molecular, Meso and
Continuum sides), `tests/tier1/physics/test_model_interface.py`, `-m records`, and the browser files
`test_gui_library.py`, `test_gui_study.py`, `test_gui_tree.py`, `test_gui_frame.py` and `test_gui_frame_robust.py`.
`just docs` built. No benchmark, no gate, no `--nightly`, no other browser file.

## Findings

Line numbers are the reviewed head's. Findings 1 to 13 are the hunts' leads, all confirmed; 14 is the review's own;
15 to 18 are points the hand-off left open.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/suites/served.py:324`; specification axis (FR-32; WB-136) | A reset of a Physics, Continuum or Meso fork's own value wrote the schema's default, where the form's hint and the guide say that it follows the source | Fixed in `700a7134b`: `set_values` takes `resets`. A value the fork holds leaves its file; one it reads from its source still goes to the default. A solid's permittivity, a field's name, the parameter set and the element orders do the same. §5.3.1 and VER-120 (g) say so |
| 2 | Important | `src/nanopnp/gui/web/library.py:103`; specification axis (VER-120 (e)) | A study's file that does not read took the *What it is* line from every continuum model, also one with an outline of its own | Fixed in `700a7134b`: the pairing is read only for a model with no outline, and says when it is not known |
| 3 | Important | `src/nanopnp/gui/web/map.py:288`, `web/src/frame/Rail.tsx:504`; physics axis (VER-120 (d)) | Where a study pairs a continuum model with another molecular model, *Charge map* showed the state of the map over the model's own pairing, as *built* for a charge the study does not use | Fixed in `700a7134b`: no state is shown in the map or the tree, and the cell says that the pairing differs |
| 4 | Important | `src/nanopnp/api/project/studies.py:148`; specification axis (§5.3.5's NOTE; VER-120 (a)) | `clone` set the copied sweep's base to the copy, also where the source's sweep varies another case, so its points changed | Fixed in `700a7134b`. **Decided here,** as the hand-off asked: such a sweep keeps its base, and the copy is refused an edit by `write_sweep` as the source is |
| 5 | Important | `src/nanopnp/api/project/studies.py:345`; specification axis (RUL-8.32-5) | A study given a model with no ladder took `continuation: none` only where it then loaded, not where another of its values stayed refused | Fixed in `700a7134b`: the model's own file decides |
| 6 | Minor | `src/nanopnp/gui/workbench/suites/library.py:67`, `web/plugins/library/index.ts:23`; specification axis (D10) | A new folder for the user's library left the Library showing the old one | Fixed in `700a7134b`: both follow `frame:settings`. The topic has no test |
| 7 | Important | `src/nanopnp/gui/web/library.py:244`; physics axis (RUL-8.32-3) | A row of differences could show the same words twice: two numbers alike to the figures shown, or two files of one name | Fixed in `700a7134b`: the figures that tell them apart, or the whole path; in *Updates* and *Send back* too |
| 8 | Important | `src/nanopnp/gui/workbench/suites/library.py:616`; specification axis (VER-120 (f)) | *Tidy unused* deleted what was unused when the answer came, not the models its question named | Fixed in `700a7134b`: the action carries the list |
| 9 | Important | `src/nanopnp/gui/workbench/suites/library.py:671`; specification axis (FR-50) | *Save to my library* replaced a model the library came to hold after the form was drawn, with no question | Fixed in `700a7134b`: such a save is refused, and the next one asks |
| 10 | Minor | `web/src/frame/SuiteTree.tsx:141`; standards axis | A count not known was read out as "null" | Fixed in `700a7134b` |
| 11 | Minor | `src/nanopnp/physics/registry.py:254`; physics axis (§5.4's NOTE on a model's title) | A model coupled to a kernel took its base model's title, so the two read alike | Fixed in `700a7134b` |
| 12 | Important | `web/plugins/study/map.ts:171`; specification axis (WB-138; VER-120 (k)) | *Change…* in a cell over several studies always changed the first one's model | Fixed in `700a7134b`: one button for each study, as *Change in second…* |
| 13 | Minor | `src/nanopnp/gui/web/map.py:350`; specification axis (VER-120 (d)) | One model whose file does not read emptied the forks and the continuum models a change of any other reaches | Fixed in `700a7134b`: each is read alone |
| 14 | Minor | `src/nanopnp/gui/workbench/suites/study.py:155`, `web/src/frame/store.ts:541`; specification axis (VER-120 (c)) | A change of the figures or the number style left the map's lines and each study's current as they were | Fixed in `700a7134b`. Study's other views, which are older, still wait for their next read |
| 15 | Doubt | `web/src/frame/places.ts`; specification axis (VER-120 (i)) | *Back* from a cell opened on the project map lands on the study's *Overview*, not on the map. VER-120 (i) asks for the item, the suite and the tool, which it gives | **Left to the author.** *Recommendation:* a chore that keeps the view in front in each place |
| 16 | Doubt | `src/nanopnp/gui/web/tree.py:204`; specification axis (WB-139; VER-120 (c)) | The shared note's "3 finished runs" counts a sweep's points, where the tree and the map count a study's own runs. Each count is the one its clause names | **Left to the author.** *Recommendation:* keep the count, and have the note say that points of sweeps are among them |
| 17 | Doubt, minor | `web/src/frame/frame.css`; standards axis | Analysis' narrow tree squeezes the names of runs. Not looked at in a browser here | **Left to the author.** *Recommendation:* a layout chore, with a render |
| 18 | Doubt | `src/nanopnp/gui/workbench/suites/meso.py`; the hand-off's *Open* | "Meso's forms carry no fork note" | **Refuted** by a probe: Density, Outline and Charge map of a fork each hold the note *Fork of charged-tube*, which Meso's form inherits from Continuum's |

## What a kept screen shows otherwise

The author marked the six cards *keep* ([the record](../design/reviews/2026-12-22-library.md)). The fixes change:

- **`map`:** a model's cell over several studies holds a *Change in …* button for each, in place of one *Change…*; a
  *Charge map* cell whose pairing differs shows no state and other words.
- **`tree`:** the *Charge map* row of such a study shows no state.
- **`library` and `chooser`:** only where two values would have read alike, or a pairing cannot be read.

## Checked and found true

- **The merge with `main`.** Both sides' intent stands in the resolved hunks; what went is the package's
  `gui/web/stale.py`, as the hand-off says. A continuum model outside the project now reads "no continuum model of the
  project" in the map, where `main`'s graph named the file.
- **The test scope (§8.2.13 N1).** No test is dropped: VER-120 names each new one.
- **Layering and guards (QR-13, CON-07, CON-09, CON-10).** The library answers *used by*, the differences and what is
  stale; no new dependency and no coefficient in Python. The group `library` is refused to a package.
- **Not run.** K1, K2 and `cut` over Molecular's 17 states, and a shot of the Library's *Updates*, are a helper's, as the
  hand-off says. The changed map cell was not rendered for the author.

## The fix of the window's picture

2026-12-22 · PR #989, base `0afb68a0`, head `8dd89205` · scope: `git diff 0afb68a09..8dd892054`, against VER-103 (y)
and RUL-p941-2 · reviewer: `np-reviewer`, Opus 5.6, no hunt · status: completed.

Checks run: the four cases of VER-103 (y), all passing. A throwaway browser test, not kept, drew seven boxes over the
workbench and compared the picture with the screenshot. The boxes scrolled down, across and both ways, one held another,
one was scrolled, and one had thin bars. It ran in Chromium with hidden and with classic scrollbars, with the fix and
with the fix made inert. No gate, no benchmark, no `--nightly`.

| Share of pixels that differ | Hidden bars, before | Hidden bars, after | Classic bars, before | Classic bars, after |
|---|---|---|---|---|
| The window with the map | 0.84 % | 0.03 % | 0.00 % | 0.00 % |
| The boxes not scrolled | 1.25 to 14.71 % | 0.00 % | 0.00 % | 0.00 % |
| The scrolled box | 0.00 % | 0.00 % | 13.99 % | 13.99 % |

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 19 | Minor | `web/src/platform/picture.ts:49`; specification axis (VER-103 (y)) | Where the screen shows classic bars, the picture has none on a box that is scrolled, and its content fills their room. SnapDOM 3.11.0 does this itself, and did before the fix. VER-103 (y) runs with hidden bars, so it does not see it | **Left to the author**, and written into the knowledge note. *Recommendation:* keep it, and report it to SnapDOM |
| 20 | Doubt | `tests/gui/views/test_gui_views_others.py:1428`; physics axis (VER-103 (y)) | CI should now read 2.4 to 2.5 % against 3 %, nearly all of it text antialiased by subpixels, so more text on the screen can turn it red again. This host cannot show CI's share | **Left to the author.** *Recommendation:* start the suite's browser with `--disable-lcd-text` in `BROWSER_ARGS`, in a chore. The limit then stands and measures the picture alone |
| 21 | Minor | `knowledge/07-software-stack/a-picture-of-the-window-copied-by-snapdom.md:47`; standards axis | A sentence read as if the headless screen drew no bars only until WP8.32 | Fixed in the commit that holds this section |

**Checked and found true.** The style is set on the copy alone: SnapDOM's `nodeMap` runs from the copy to the page's node,
and no element of the page held `scrollbar-width: none` after a picture. A capture that fails can therefore leave no such
style behind either; this was read, not run. The only thing left on the page is SnapDOM's own hidden `iframe`, as before
the fix. The test's limits, 3 % of the window and 1 % of the canvas, and its assertions are unchanged, so it catches a
blank canvas as before. A return of the bars alone is caught on CI only, since here they make 0.84 %.

## The fix of the results changed during a read

2026-12-22 · PR #989, base `cb67f152`, head `15ac7536` · scope: `git diff cb67f152e...15ac75360`, against VER-115 (d)
and ADR-004's paragraph on the follower · reviewer: `np-reviewer`, Opus 5.6, no hunt · status: completed.

Checks run: `tests/tier1/gui/test_gui_follow.py`, all 37 passing; the new test's two cases fail with the follower as it
was at the base. A throwaway probe, not kept, over `Follow` and two `Project` objects in one process, on Linux: 72
results writes from six threads of overlapping reads, the pump polling, and 40 rounds of another object's write placed
at random about a read's own. No browser test, no benchmark, no gate, no `--nightly`.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 22 | Minor | `specification/05-software-design/06-architecture-decisions.md:256`; specification axis (ADR-004) | The new sentence said that a served write leaves to the next catch-up whatever another program saves while it runs. `Follow.settle` takes a file silently where the write's own topics hold all those of its kind, since every page then reads it again | Fixed in the commit that holds this section |
| 23 | Doubt, minor | `src/nanopnp/api/project/results.py:338`; specification axis (VER-115 (d)) | The gap the fix's author names: a program that takes no project lock, and saves between the server's write and the stat just after it, is taken as the server. It lasts one stat call, and the next change shows both | **Left to the author.** *Recommendation:* keep it. To close it, `atomic_write_bytes` would return the temporary file's stat from before its rename, which every caller in `io/` shares |
| 24 | Minor, older code | `src/nanopnp/gui/workbench/follow.py:220`; specification axis (ADR-004) | Where another program changes or removes a model while a served write of the same kind runs, `settle` takes it, and the pages read it again, but `forget` is not called: a refused build stays refused, and a removed model's held build stays. Read, not run | **Left to the author**, as a review item. *Recommendation:* a chore in which `settle` leaves to the next catch-up an item the write did not itself record |

**Checked and found true.**

- **No other program's change is taken silently.** A change under the lock breaks the chain of stamps, whether it comes
  before, between or after the server's writes. The probe missed none in 40 rounds.
- **No loop.** One read's own write names nothing. Of overlapping reads that each write, a write can be named once more:
  the probe's 72 writes gave one such naming, and the next catch-up gave none. A read writes the defaults, a comparison
  or a reserved name once only, so the page's second read ends it. The follower did this before the fix too.
- **Threads.** Each `_save` holds the project's lock, which also excludes the process's other threads, so its two stats
  enclose its own write. `wrote` only looks up entries, and none is ever removed.
- **The record's growth.** One small entry a write of the results, for as long as the project is open. A walk of 100,000
  took 0.06 s, so no bound is needed.
- **One tick of the clock.** Writes of equal time and size are one stamp, a limit of the follower everywhere and not of
  this fix. A chain that returns to an earlier stamp ends, since the walk is bounded by the record's length.
- **Windows.** The time is set before the rename, which keeps it, and the file is flushed and closed by then. This was
  read, not run.
- **The other files of a read.** The project file is taken only where nothing of another program's was taken in
  (`reads_back`), and models, studies, sweeps, inputs and runs are never taken by a read. A comparison's removal is taken
  once the server's index lacks it; removed by another program that read it in, it has changed the results file too,
  which is now named.
- **The results written outside `_save`.** A study's rename writes them through `write_results`, unrecorded. A read then
  leaves them to that write's `settle` or to the next catch-up, so the worst is one more read.
