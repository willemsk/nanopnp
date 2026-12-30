# Code review wp0.1201-3: a run's time in a font wider than Inter

2026-12-30 · PR #1222, base `31c1532`, head `509c312` · scope: `git diff 31c1532...509c312`, one commit, against the plan
[`records/plans/standalone/wp0.1201-screen-items.md`](../plans/standalone/wp0.1201-screen-items.md) (D5 and its outcomes),
VER-112 (i), WB-160 and WB-102 · reviewer: `np-reviewer`, Opus 5.6 · status: completed. The package's review is
[`wp0.1201-2.md`](wp0.1201-2.md).

Checks run: the tree measured in Inter and in DejaVu Sans at each second pixel of the tree's box from 160 to 262 px, with a
throwaway test; the two changed tests run without the commit's style. Tests run: `web/tests/suites/analysis.test.ts`,
`web/tests/suites/study.test.ts` and `web/tests/frame/layout.test.ts`; all pass. No benchmark, no gate, no `--nightly`.

## Findings

Line numbers are the reviewed head's. *Fixed* means in the commit `fix: close the review gaps in a run's time in the tree`.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Minor | `web/src/frame/frame.css:3600`; specification axis (WB-160; VER-112 (i)) | The builder's open point, confirmed by measure. With the pane dragged to 179 to about 183 px, a time four levels deep passed its row and the pane's edge by up to 5.5 px in DejaVu Sans, because the break before the offset began only under 170 px of tree. Inter is not affected | Fixed: that break begins under 176 px, and the rest of the 170 px rule stays. WB-102 and the plan's outcome say 176 px. The test of the lines also drags the pane 8 px narrower, and fails by 3.5 px with the old limit |
| 2 | Minor | `web/src/frame/frame.css:3500`, `web/src/frame/SuiteTree.tsx:330`; older code (WB-160's narrow tree) | In DejaVu Sans the *+* of a branch's head passes the pane's edge by up to 4 px with the tree's box at 160 px, about its width beside the tiles, so that the box scrolls sideways. Its icon stays whole. The commit did not cause it: its margins give the head 4 px more | Left to the author, as older code (RUL-p988-4). *Recommendation:* let the head's title shrink with an ellipsis, or drop the row's gap before the *+*, under 170 px |

## Checked and found true

- **The failure's cause.** Without the commit's style the two tests fail here in the wide font with CI's figures: 212.09375 px
  against 212, and 239.546875 px against 236. Both therefore hold the fix, and `wideFont()` reaches the tree.
- **The checks kept.** The two tests ask in Inter what they asked before, with the same limits, and ask it again in the wide
  font. `wideFont()` moved word for word, and it is undone after its test.
- **The rows.** Their margins take the tree's own 4 px and no more, so they add no sideways scroll. The guides are drawn from
  each row's box and move with it.
- **The focus ring.** The rule outranks the page's general one, so the ring stands inside the row where the row meets the edge.
- **The test scope.** The commit adds no test, and none is outside the scope.
- **Physics and numerics.** The diff changes no form, flux, boundary condition, gate or solver tolerance.
