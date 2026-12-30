# Code review wp0.1201-4: the three older faults, and a race in Analysis' browser tests

2026-12-30 · PR #1222, base `fdb7a67`, head `cf9eb41` · scope: `git diff fdb7a67...cf9eb41`, one commit, against the plan
[`records/plans/standalone/wp0.1201-screen-items.md`](../plans/standalone/wp0.1201-screen-items.md), VER-112 (i) and (k),
VER-142 (k) and WB-160, and the items REV-0.1201-5 to REV-0.1201-7 · reviewer: `np-reviewer`, Opus 5.6 · status:
completed. The reviews before it are [`wp0.1201-2.md`](wp0.1201-2.md) and [`wp0.1201-3.md`](wp0.1201-3.md).

Checks run: the heads of Analysis' tree measured beside the tiles in Inter and in DejaVu Sans, with a throwaway test; the
changed component tests run without the fixes of `layOutTiles` and of the head. Tests run:
`tests/gui/suites/test_gui_analysis.py` with a browser required, `test_file_sizes.py` and `test_fixed_waits.py`; and
`web/tests/suites/analysis.test.ts` and `web/tests/frame/{form,dialogs,robust}.test.ts`; all pass. No benchmark, no gate,
no `--nightly`.

## Findings

Line numbers are the reviewed head's. *Fixed* means in the commit `fix: close the review gaps in a branch's head`.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Minor | `web/src/frame/frame.css:3622`; specification axis (WB-24) | Confirmed by measure. Under 170 px the head leaves the *+* 2 px from the edge of the box that scrolls, and its focus ring reaches 4 px out, so the pane's edge cut the ring's right side away. Before the change the row's 6 px held it | Fixed: there the ring stands against the button and takes the 2 px. No test, because the test scope has none for a style |
| 2 | Minor | `web/src/frame/frame.css:3620`, `docs/design/workbench.md:569`, `records/project/review/REV-0.1201-7.md`; standards axis | Each said that a title too wide is cut at its end. It breaks at its spaces first, as *Probes and cuts* does at 160 px in both fonts, and only a word too wide by itself is cut | Fixed: the three texts say so |

## Checked and found true

- **The race.** The old helper waited for no view open, which held also just after the reset, before Analysis opened its first
  plot. The new one waits for that plot, closes every view and asserts that none is open. Each wait keeps `FORM_WAIT_MS` or
  `quiet`'s own bound, no assertion or skip went, and the loop ends, because *Close view* fails where it closes nothing. The
  first plot group stays selected, and no test of the file reads the selection before it makes one.
- **REV-0.1201-5.** Both links take the address from `documentation.ts`, and the guide's address answers 200. `fixed` holds.
- **REV-0.1201-6.** `layOutTiles` asks `shown()` after its one read, and awaits no other read before its views open. Without
  that line the tiles' case of the VER-142 (k) test fails with four views in Study. The default layout's case asks what it
  asked before. `fixed` holds.
- **REV-0.1201-7.** Without the style VER-112 (i)'s test fails at 164 px against 160. With it the box does not scroll at 160,
  172 or 180 px in either font, each *+* stands inside it, and each title is whole. `fixed` holds.
- **The test scope.** No test is added outside it. Two kept tests ask more than before.
- **Physics and numerics.** The diff changes no form, flux, boundary condition, gate or solver tolerance.
