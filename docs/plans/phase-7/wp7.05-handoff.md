# WP7.05 hand-off, ship: REV-7.05-2 pulled in

## Step

Ship, `np-ship/wp.md` §4 item 1 (a finding pulled in, BF8). PR #696, head `33b6ca1` (`docs: WP7.05 review recorded`),
review recorded and pushed. The author's word: "I want to pull in the open item", REV-7.05-2, into PR #696 before the
merge.

## Done

- `33b6ca1` docs: WP7.05 review recorded (before this step). This step's commit: this note only.
- GitHub had an Actions outage; a `workflow_dispatch` run on `33b6ca1` passed on all three platforms, and the author
  closed and reopened the PR at 18:50 UTC to start its `pull_request` run.

## Measured

Nothing yet.

## Decided

- The main session has stopped all check-ins and is unsubscribed from the PR, at the author's request: a `WAIT` is
  handed back only with that said in the hand-back, for the main session to ask the author.
- The fix is `np-builder`'s (WORKER); this helper writes no code. Its diff is reviewed by `np-reviewer` at
  `effort: medium` (REVIEW), never a full pass.

## Open

None put to the author.

## Next

1. The fresh helper reads the builder's reply (its commits, its test). Start `np-reviewer` at medium effort on the
   builder's diff alone (REVIEW hand-back, `land: yes` if it holds commits since the last land).
2. After a clean review: set `docs/project/review/REV-7.05-2.md` to `status: fixed` with the fixing commit's
   `ruling`; drop it from the PR's **Deliberately not done**; edit `docs/plans/phase-7/current.md` (*Your call* and the
   WP7.05 bullet no longer name an open item); amend the WP7.05 plan Outcome (the review left no item but
   REV-7.05-1, which stays open for WP7.11) and §3.1's NOTE / VER-92 text if the builder changed its wording;
   update the PR body's Verification with the re-review (reply, base, head). Commit `docs: WP7.05 REV-7.05-2 fixed`
   and delete this note in it. Then `WAIT` (`land: yes`) and read CI on the landed head; name in the hand-back that
   no check-in is scheduled and the main session must ask the author.
