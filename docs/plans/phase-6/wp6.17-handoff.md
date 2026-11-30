# WP6.17 hand-off

## Step

Ship, §0 to §4 start: PR #650 resolved, preflight passed (changelog note `changelog.d/wp6.17.md` and knowledge
log note present, `CHANGELOG.md` and `knowledge/log.md` untouched, branch level with `origin/main`), the PR's
**Measured** replaced and its **Verification** holds the review's base and head. Handing back `REVIEW`.

## Done

- No code commit this step. The PR body of #650 was edited (Measured items 5 to 7, base and head under
  Verification).
- This note, committed as `docs: WP6.17 hand-off, ship review`.

## Measured

- Measured (ship, so far): 1 sub-agent, under 0.1 agent hours, 0 touches.

## Decided

- Review base `097d6ac44dc25381c09a0818c0ff37bf0b17f154` (= `origin/main`); head is the sha the land pushes
  after this note (the land may add commits of its own, §8.2.56 BF11). Update the PR's Verification line to that
  head once the land's sha is known.

## Open

None.

## Next

After the review's reply: handle any small finding by `WORKER` (`np-builder`), list the others as REV rows under
**Deliberately not done**; delete this note and `docs/plans/phase-6/wp6.17-handoff.md` in the
`docs: WP6.17 review recorded` commit, with the stream's `docs/plans/phase-6/current.md`, both Status lines and the
plan's Outcome (the PR's Measured lines summed); then `WAIT` per `np-ship/wp.md` §5.
