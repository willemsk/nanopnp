# Code review wp8.19-4: the close of Phase 8, part 3, the tooling of tests and sessions

2026-12-27 · PR #1107, base `be29e214`, head `5cbbd851` · scope: `git diff be29e214...5cbbd851`, against items 41 to 47 of the
plan [`docs/plans/phase-8/wp8.19-the-close.md`](../plans/phase-8/wp8.19-the-close.md), its D10, §8.4.5, RUL-8.19-5, and
REV-8.28-7, REV-p822-1, REV-8.28-2, REV-p782-1, REV-p927-1, REV-p927-2 and REV-p1058-1 · reviewer: `np-reviewer`, Opus 5.6,
with the `/code-review` hunt's leads · status: completed. Part 2's review is [`wp8.19-3.md`](wp8.19-3.md).

Checks run: the whole diff read except the hand-off, with xdist 3.9.0's `load` and `worksteal` schedulers beside it.
`tests/tier1/architecture/test_worker_ended.py` passes with the fixes (13 tests), and its six new cases fail on the base's
`tests/conftest.py`. The scripts have no tests by design, so each fix was run: `usage.py` and `session_events.py` on a copy
of this package's own transcript and on imitated ones, `shoot.cjs` in Chromium on a page with a menu, `digest.py` on the
folder it wrote, and the built page with and without the wish for less motion. Not run again: the kit over
`views.states.json` (REV-8.28-2), the timings of the states' tests (REV-p822-1), and `session_events.py --pages`, for which
there were no pages. No gate, no benchmark, no sweep, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 14 are the hunt's leads, in its order; 15 is the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important, confirmed by a run | `.claude/scripts/gui/shoot.cjs:742`; specification axis (D10; REV-p782-1) | An entry with an open menu and a `clip` was recorded as failed, because the focus went to an element that had left the page | Fixed: the focus is given only to an element still in the page |
| 2 | Important, confirmed by a run | `.claude/scripts/gui/digest.py:75`; specification axis (REV-p782-1) | A digest built from a render's folder took each `<id>-clip.png` for a shot and was refused | Fixed: beside `<id>.png` it is that shot's clip. The module's docstring says so |
| 3 | Important, confirmed by a run | `.claude/scripts/usage.py:206`; specification axis (§8.4.5; REV-p927-1) | The review step ran on to the next command or helper, so most of a standalone ship counted as review | Fixed: a review ends with the last message of its agents, and the session is then back in the step before |
| 4 | Important, confirmed by a run | `.claude/scripts/session_events.py:81`; specification axis (REV-p927-2) | A question call of another form stopped the script, and nothing was listed | Fixed: only a list is read, and only its objects |
| 5 | Minor, older, confirmed | `specification/08-implementation-plan/04-development-process.md:444`; specification axis (§8.4.5) | The clause counted ten scripts where the folder holds thirteen | Fixed, because this part rewrote that sentence with a wrong count: all thirteen are named |
| 6 | Minor, confirmed by a run | `.claude/scripts/usage.py:209`; specification axis (REV-p927-1) | A worker started during a review counted as review, as item 45's own did | Fixed: a worker takes the main session's step with a review left out. The hunt's agent is known by its description. REV-p927-1 states the limit that is left |
| 7 | Minor, confirmed by a probe | `tests/conftest.py:274`; standards axis | Under `worksteal`, an error in sending to a worker still up was dropped where the worker with the longest queue had ended, and its tests waited without end | Fixed: that error is raised as another kind, which the request's handler does not catch |
| 8 | Minor, confirmed by a run | `.claude/scripts/gui/digest.py:353`; specification axis (REV-p782-1) | Two cards on one shot of `clips.py` wrote the still and the clip to one file | Fixed: the still is `cards/<id>-still.png` |
| 9 | Minor, confirmed by a run | `.claude/scripts/session_events.py:120`; specification axis (REV-p927-2) | A hand-back with the words of an earlier one was left out of the list | Fixed: equal reports of one sender are one only within a minute |
| 10 | Minor, confirmed | `docs/project/review/REV-p1058-1.md:53`; specification axis (D10) | The item closed without its check of the hunt's cost, and without saying what became of it | Fixed in part: the item now says that the check cannot be made, since no log holds the earlier cost, and gives the cost of WP8.19's hunts. **The verdict is left to the author**, below |
| 11 | Minor, confirmed in the page | `.claude/scripts/gui/digest.tpl.html:173`; standards axis | The alternative text described the clip while the still was shown | Fixed: it changes with the picture |
| 12 | Minor, confirmed by a run | `.claude/scripts/usage.py:201`; specification axis (REV-p927-1) | `np-ship` called as a skill, and `/code-review` typed, changed no step | Fixed: one table serves both ways |
| 13 | Minor, confirmed by a run | `.claude/scripts/usage.py:197`; specification axis (REV-p927-1) | A prompt that only named a command changed the step | Fixed: the command's tag, or a prompt that starts with it, is needed |
| 14 | Minor, confirmed | `knowledge/07-software-stack/12-the-suites-blas-threads-buy-nothing.md:136`; standards axis | The note said that no unstarted test is blamed any more, which does not hold for a worker that had run one | Fixed: the note states the limit, which the test already asserts |
| 15 | Minor, confirmed | `tests/ci_tests.txt`; standards axis (§7.6; RUL-p1000-6) | Three of the scheduler's tests, two new and one now run three times, take about 2.5 s a case and ran in every push gate | Fixed: named in the list, as the package before added its own |

**Left to the author:** nothing blocks the merge.

- **The verdict of REV-p1058-1** (finding 10). The item keeps the helpers' surveys because the findings did not rise in
  all (52, then 48 and 45). For each plan item they rose, from 1.6 to 1.8 and 2.4, and the item's rule does not say which
  of the two it means. The text gives both. *Recommendation:* keep the practice, because no finding is traced to a survey
  and the tokens fell by either measure. *Taken* by the carrying session on 27 December 2026, on
  the author's delegation and open to their change.

## Checked and found true

- **The schedulers.** What a failed send held goes back in its order, for `load`'s first round and its later sends alike.
  A `worksteal` request that fails is not marked as made, so another can follow. A worker that ends unstarted leaves its
  tests to its replacement, and where xdist makes none, the run fails.
- **The clip's file.** The animated PNG's chunks, their sequence numbers and check sums are right: Pillow and Chromium read
  it, and its first frame is the picture that a reader without animation shows.
- **The tokens by step.** They add up to the tokens by model, over the same messages, before and after the fixes. The list
  of this package's 31 questions and hand-backs is the same before and after them.
- **REV-p1058-1's table.** The three packages' lines are what `usage.py --summary` prints, and its counts of findings
  agree with the reports.
- **Test scope (§8.2.13 N1).** No test was dropped. The six new cases guard the suite's own run, where a fault names the
  wrong test or leaves one out, and item 41 asks for them.
- **Layering and guards.** Nothing under `src/` or `web/` changes, and the parts of the physics and numerics axis do not
  apply.
