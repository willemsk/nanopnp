# Code review wp0.1202: The trial of Dockview in Lumino's place, the plan's review

2026-12-30 · PR #1202, head `3a6dbf2` · scope: the plan
[`records/plans/standalone/wp0.1202-dockview-trial.md`](../plans/standalone/wp0.1202-dockview-trial.md), its ruling record with
its sidecar and RSK-20's amendment, against `SPECIFICATION.md`, RUL-0.1202-1 to RUL-0.1202-3, RUL-p1150-22, the code at that
head and `np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on the landed head, reporting
only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.6 at `xhigh`, the author's choice · status: completed.

Checks run by the fixer: each finding read against the files that it names at that head; the line of `just web-install` run on
a copy of `web/package.json` and its lock, with no `patches/` and with a README in it; `@lumino/widgets` 2.11.0's
`docklayout.ts`, for how a restored split is merged and scaled; and the published files of `dockview-core` and `dockview`
8.11.1 with their npm records. The review had not checked the plan's claims on Dockview and npm. The fixer read these again in
the source, and each holds: the keys on a tab, the current tab on a press, a pointer drag that starts after a prevented
default, the sash without a role, the two renderers, the button's role in the default tab, the arrangement's writer, the paid
option, the sizes of the module and the sheet, the maintainers and the releases of a year. No test of the repository was run,
and no build with Dockview exists.

## Findings

All nine are the review's, in its order; line numbers are the reviewed head's. Each was confirmed. None changes a ruling of the
author's, and none changes specified behaviour.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 137; D5, D6 | The patch deletes the only file of `web/patches/`, and `just web-install` then stops on `cat package-lock.json patches/*`. Confirmed by running the line: `npm ci` passes, `cat` exits 1. A second run passes, because the first has already written `node_modules/.lock`, so the fault would have looked like a chance one | Fixed: the patch adds `web/patches/README.md` in the file's place. With it the line passes and `patch-package --error-on-fail` finds no patch and exits 0. `justfile` stays as it is, so both copies are built by one recipe. The check of D6 expects the README alone |
| 2 | Important | Line 80; criterion 1 | Criterion 1 asked K4 of both docks from one commit, and only Dockview's build is walked. "Not reached by the dock" is no verdict that K4 allows. Confirmed against the marks | Fixed: criterion 1 exempts K4, D4 names WP8.19's walk as Lumino's result, 46 passing and 9 not applicable, and says why it is not repeated. In D9 each line reads pass, fail or not applicable, and one that the dock does not reach takes WP8.19's verdict and is marked so |
| 3 | Important | Line 193 | `measure` passed over any JSON file that existed, so old numbers could outlive a fix, and a partial file counted as done. Confirmed: `kit.cjs` names no commit and no patch | Fixed: results stand in a folder named after `BASE` and the patch's SHA-256, so a changed adapter starts an empty one. A file gets its name only once its command exits 0 and its JSON is read. `about.json` and `results.json` hold both in full, and a verification row compares them with the committed patch. Every mark is measured again after a fix, those that had passed included |
| 4 | Important | Line 196; item 1 | `render_workbench.py:_asked` drops the `measures` where `--only` names none of `c3`, `p1` and `p3`, so K6 alone gave nothing and exited 0. Confirmed | Fixed: item 1 names the function, and the check of K6 has a run with `--only k6` alone |
| 5 | Important | Line 268; D7 | `test_ver102_c_…` compares the project's file with the page, and one adapter writes both. Confirmed | Fixed: `kit.cjs` writes two trees in today's form into the project, reloads and compares what the dock gives back with a listed result, one tree with a split inside one of its own direction. Lumino's run shows that the listed trees are its own, and Dockview's must then give the same. The test stays, for what the file holds |
| 6 | Nit | Line 174 | No rule moved the pinned commit when a script was fixed. Confirmed | Fixed: *A fault of a script* moves `BASE` to the fix, builds both worktrees again and measures both docks again. It is not one of the adapter's two rounds, and the report names it. `save` compares with its worktree's own `HEAD`, so a moved `BASE` does not enter the patch |
| 7 | Nit | Line 272 | The check that nothing stays compared with the tip of `main`. Confirmed | Fixed: `git diff origin/main...HEAD` |
| 8 | Nit | Line 219; U6 | U6 said "the existing tests", and item 5 runs some. Confirmed. No other file of `tests/gui/` runs a command that splits an area or moves a tab, and one more, `test_gui_tree.py`, closes a view | Fixed: U6 names the files that it counts, and item 5 runs `test_gui_tree.py` too |
| 9 | Nit | Line 92; D7 | The project's own maximise code was kept on Dockview, against D7's own order and D3's count. Confirmed, and the reason given does not hold: Dockview's `Gridview.serialize` also writes the whole arrangement while an area is maximised | Fixed: the adapter uses `maximizeGroup`, and the project's code stays only where an existing assertion fails without it. *Grounding* names the one difference found: a split ends Dockview's maximised state, where today it stays inside the area |

**What the fixer found besides**, each now in the plan:

- The adapter merged a split inside one of its own direction by multiplying the shares, where Lumino puts the inner shares in
  the place of the outer one and divides by the sum. A project that holds such a split would have opened with other sizes than
  today. The adapter now merges as Lumino does, and finding 5's second tree checks it.
- *The needs* had no entry for whether Dockview brings the current tab into sight. It does (`_scrollTabIntoView`), so the row
  reads "Given".
- *The needs* counts repairs of Lumino, and maximising is a feature that the project wrote. The plan now says that it has no row
  and that U1 alone counts its code. A row would have raised Lumino's U2 from 10 to 11, so leaving it out favours Lumino, if
  anything.

No finding is in older text or code that the plan neither touched nor broke, so none becomes a review item.

## The word targets

With the fixes the plan holds about 5,670 words against a target of 3,500: 1,310 in the grounding, 1,380 in the details against
1,000, and 2,980 elsewhere against 1,500. Before the review it held 4,660, with 1,040, 940 and 2,670. Of the growth, 430 words
are steps (what a result belongs to, a script's fault, the saved form and its two trees), 270 are facts that the findings rest
on, and the rest are the changed decisions, the criterion and two verification rows. Each is a choice that affects
correctness, a required check or a grounding fact (RUL-p988-3). The In brief is unchanged, at 247 words.
