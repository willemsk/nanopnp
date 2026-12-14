# WP8.20 hand-off

**Step:** ship, at `np-ship/wp.md` §4, after the review reply (PR #860). The hunt (12 findings) and the review ran on
base `0e6f5ee9`, head `c67e1e5d`. The reviewer's commits are `ba2fb10a`, `5811976f` and `7c17d869` (report
`docs/code_reviews/wp8.20-2.md`).

**Done:**
- `ba2fb10a` fix: close the review gaps in the frame's models, queue and numbers (findings 2 to 5, 7, 9 to 12)
- `5811976f` test: drop tests outside the test scope (finding 13)
- `7c17d869` docs: code review wp8.20-2

**Measured:** none. The reviewer ran 40 covering tests and 8 browser tests, all passing.

**Decided:**
- Finding 8 is refuted (no change). Findings 9 and 11 are refuted in part.
- Finding 1 (rename and deletion ignore the model files named in `sweeps/<study>.sweep.yaml`) and finding 6 (the
  problems and changes cache key misses `inputs/`, linked files and run folders) are concrete fixes the reviewer
  specified, so both go to `np-builder` (§8.2.58 BH1), then `np-reviewer` at `effort: medium` on that diff.
- Finding 14 (`docs/design/reviews/2026-12-14-frame.md:33` still cites the dropped 2560 px test) is not fixed: the
  record stands as of its date. List it under **Deliberately not done**.

**Open:** none.

**Next:**
1. Start `np-builder` on findings 1 and 6, land, then start `np-reviewer` (`effort: medium`) on its diff.
2. Continue `np-ship/wp.md` §4 steps 1 to 5: record `REV` rows for any finding left to the author, delete this note,
   update `docs/plans/phase-8/current.md` and the plan and phase Status lines, commit `docs: WP8.20 review recorded`
   with `usage.py --summary`, record the review pass under the PR's **Verification** (base `0e6f5ee9`, head, report
   link, fixed and open findings), and land.
3. Tell the author the PR waits on CI (§5).
