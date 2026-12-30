# Code review wp0.1201-5: what two rebases onto main changed

2026-12-30 · PR #1222, base `4bc2507dd0be82248d0798b5ba42b82747de4172`, head
`92c6e6f9489c7f6791bb6d356f083fa690196051` · scope: only what the rebases onto #1225 and onto WP15.03 (#1213, #1223)
changed in the branch, and where its code now meets WP15.03's, against the plan
[`records/plans/standalone/wp0.1201-screen-items.md`](../plans/standalone/wp0.1201-screen-items.md), VER-102, VER-134 (a),
VER-142 and VER-145 · reviewer: `np-reviewer`, Opus 5.6 · status: completed. The reviews of the package's own diff are
[`wp0.1201.md`](wp0.1201.md) to [`wp0.1201-4.md`](wp0.1201-4.md).

Checks run: each table row of `docs/design/workbench.md` and `02-tier-1.md` compared by script over the four ends of each
rebase; the requests' tab and dialog measured at 1280, 900, 700 and 320 px with a throwaway test; `tsc`. Tests run:
`web/tests/frame/{requests,layout,stacking}.test.ts` and `web/tests/views/linked.test.ts`; `test_file_sizes.py`,
`test_fixed_waits.py`, `test_gui_answers.py` and `test_gui_requests.py`; and `tests/gui/frame/test_gui_frame_requests.py`
in Chromium 1243, since the build that Playwright asks for is not installed here. All pass. No gate, no `--nightly`.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Minor | `web/src/frame/frame.css:2539`, `web/src/platform/bottom.ts:1`, `web/src/workbench-api.d.ts:609`; standards axis | Confirmed, in older code. Three comments say that the plugins' tabs follow "the frame's four". WP15.03 added *Requests*, so the frame has five | Left: neither rebase nor this package caused it. Recommendation: a review item, closed by dropping the number from the three comments |

## Checked and found true

- **The merged rows.** VER-102 is the only row that both sides changed, and the branch's change to it is the same before and
  after the rebase. Every other row is one side's text whole. No row is lost or stands twice, and WB-162 to WB-164 and
  VER-142 to VER-146 name one thing each.
- **`platform/ids.ts`.** `viewId` and `parseViewId` moved unchanged, and nothing imports them from `workspace.ts` any more.
  That file has 982 lines, under the limit of 1,000.
- **The tests' commit.** The three presses name the button as the page now does, and no assertion went. The answers of
  `project/asked` differ in the runs' names, the note of no plot open, the empty columns of *Physics*, and times.
  VER-122 finds them equal to the server's.
- **The requests in a narrow window.** The page is never wider than the window. Below 768 px the tab's table is wider than the
  panel and scrolls in it, and the dialog scrolls in its own box. The notices stand at the window's foot there, as WP15.03
  has them. The stacked page stays at its top as the tab opens.
- **The run's time.** WP15.03 writes no time of a run or of a built stage on a screen, so VER-142 (a) still holds. A request's
  own time is told as how long ago it was made.
- **Physics and numerics.** Neither rebase changes a form, flux, boundary condition, gate or tolerance of the branch.
