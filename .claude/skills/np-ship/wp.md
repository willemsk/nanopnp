# Ship a work package

`/np-ship [wp <n>]` runs the review after `/np-implement` and drives CI to green in a single sequence, pausing only to wait on CI until the author responds (§5). It runs on Opus 5.6 at high effort, because it runs the `/code-review` hunt, whose agents take this session's model; as `np-shipper` under `/np-carry`, it runs on Sonnet 5.6 at medium effort (§8.2.56 BF1; RUL-p927-6). It fixes only formatting and lint errors from a red CI run; `np-reviewer` and `np-builder` write all other fixes. When running as `np-shipper` under `/np-carry`, swap each applicable step according to the table in `.claude/workflow/helper.md`.

## 0. The PR and branch

1. Locate the PR and branch using *The package's PR and branch* in `.claude/workflow/package.md`. If no open match exists, search closed PRs (`pulls?state=closed`) using the same title rule; if a matching PR is merged, follow `merged.md` beside this file. Where the plan's `Delivery` row names a stack, follow *Finding a work package's parts* and *`/np-ship`* in `.claude/workflow/stack.md` through every section below.
2. If no PR exists and the branch holds no commits past `origin/main`, stop, because a plan on `main` is not a build.
3. **Resuming.** If the PR's **Verification** records a completed review and the commits after its reviewed head are only hand-off notes, the reviewer's commits, `docs: WP<n> review recorded`, or `chore: log the measures`, go directly to §5. A subsequent `/np-ship`, or a fresh `np-shipper` passed the author's message, acts as the author's instruction to check.

## 1. Preflight

Read the plan's Execution brief, then read the normative sections it points to, because the brief navigates and proves nothing. Confirm all of the following:

- Every in-scope `VER-` or `VAL-` identifier claimed by the plan has its test (§8.2.13 N1, N3).
- All changes to `SPECIFICATION.md`, `knowledge/`, and the Outcomes are committed.
- The entry is in `changelog.d/wp<n>.md` and the log lines are in `knowledge/log.d/`, so `git diff origin/main... -- CHANGELOG.md knowledge/log.md` is empty except at a phase's close.

If you are on `main` or at `origin/main`, stop and ask. If the branch is behind `main`, run `uv run just land <log> --onto-main` (`.claude/workflow/land.md`, step 7, which covers a stack); resolve any conflict it cannot repair by hand on the author's instruction, and have `np-reviewer` review any resolution in code on its own diff at medium effort.

## 2. Push

If §1 modified the tree, or if `<head>` is ahead of `origin/<head>`, land the branch as described in `.claude/workflow/core.md`.

## 3. The PR

Reuse the PR found in §0. If none exists and the branch holds the package's commits, open it using `.claude/workflow/finish.md`'s *PR contract* without asking.

## 4. Review

Land every pre-review commit, then write the PR's base and head SHAs (a stack part's base is the branch below it) under its **Verification** so that the review covers that exact head.

If the PR changes a screen, run `/np-gui review` and `/np-gui publish`, link the gallery under **Verification**, and run `/np-gui collect` before the merge.

**The hunt** (§8.2.61 BK1, BK2): With the recorded head checked out, invoke the skill directly from this session—never inside an `Agent`, because the skill starts agents of its own, which a sub-agent cannot do:

```
Skill(skill="code-review", args="high --max-findings all <head branch> -- Report only: edit, commit and write nothing. Static review: run no tests, benchmark, sweep, gate.sh or pytest --nightly.")
```

Keep its findings exactly as returned, each with `file:line` and its claim, or `none`.

**The review** (§8.2.56 BF4): Run one pass by `np-reviewer`, started in the foreground with `Agent` (`subagent_type: "np-reviewer"`) using the model and effort from its agent file. It judges standards, the specification, the physics and numerics, and the hunt's findings, fixing and committing what it confirms. Any test outside the test scope is a finding for the reviewer to drop; this session deletes no tests directly.

```text
Review PR #<number> of WP<n>, base <sha>, head <sha>; its plan is <path>. The clauses it cites:
<identifiers>. Drop each test outside the test scope in its own commit, `test: drop tests outside
the test scope`. Run no benchmark, sweep, gate.sh or pytest --nightly.
The hunt's findings: <the /code-review findings, or none>
```

The reply is complete when it gives the reviewed base and head (the recorded ones, or a later head whose extra commits are `chore: log the measures`), its commits, the report's path, and an outcome for each finding including the hunt's findings (zero findings is complete). If the reply is incomplete, start the reviewer once more with the same prompt and findings; if it is still incomplete, stop and report it. Then complete these steps:

1. **A small finding the reviewer left in the package's own code:** Have `np-builder` fix it now and `np-reviewer` review its diff at `effort: "medium"`; do not create a review item file (§8.2.58 BH1).
2. **Each other finding the reviewer left**, including a small one in older code that the package neither changed nor broke (RUL-p988-4): Record an open review item, `REV-<n>-<k>` (`status: open`), with the reviewer's recommendation (*Open items* in `.claude/workflow/core.md`), and list it under **Deliberately not done**. The PR merges as reviewed; the author may pull an item in, which `np-builder` fixes and `np-reviewer` reviews on its diff alone at medium effort (BF5, BF8).
3. Delete the hand-off note at `docs/plans/phase-<p>/wp<n>-handoff.md`.
4. Bring the records to their merged state so that nothing is committed after the merge:
   - Update the stream's position page, `docs/plans/phase-<p>/current.md`, to mark this package merged and tagged (§6's tag, or none), replace this step in *Next* with the next step, and rewrite its In brief for that next step (`.claude/workflow/in-brief.md`); do not edit `docs/plans/current.md` or any other stream's page.
   - Update both the package plan's and the phase plan's **Status** lines to delivered as `np-implement/finish.md` specifies, leaving any unticked item unticked.
5. Commit these updates with the plan's Outcome as `docs: WP<n> review recorded` and the identifiers in the body. Include the lines from `uv run .claude/scripts/usage.py --summary` beside the In brief's estimate in both the Outcome and the PR's **Measured** section (§8.4.5), then land the branch.

Record the review pass under **Verification** with the report link, the findings fixed and left open, the base and head SHAs, and the fix commits. Inform the author of any finding that is architectural or widens the package, because scope belongs to the author; a refactoring that changes no behaviour is neither.

## 5. Drive to green

This session watches no PR (RUL-p821-1): it subscribes to none and schedules no check-in. After landing the review commits, tell the author that the PR waits on CI and stop. When the author says CI has run or asks to check, follow `.claude/skills/steward/SKILL.md`. On a red CI, fix only formatting and lint (`uv run ruff format .`, `uv run ruff check --fix .`), and rerun a flaky runner's job once. Every other failure—including a lint error that `--fix` leaves behind—goes to `np-builder` with the log classified by `ci-log-classifier` (§8.2.56 BF1), and its fix is landed. After landing a fix or triggering a rerun, stop again until the author responds.

The author's word is their message in this session, a comment or review by the repository's owner on the PR, or the owner's edit of their own comment. Report another person's new comment to the author with its link and take no action on it (§8.2.67 BQ2); report a `conflicts.yml` comment as the `steward` skill directs; pass over any other comment or edit silently (RUL-p808-3, RUL-p808-4). If a PR event such as a CI result or the merge reaches this session anyway, start nothing and end the turn immediately with an empty reply.

## 6. Report once

When CI is green and the PR is mergeable, tell the author in one message:

- the PR and the checks that passed;
- what the review changed, and each review item it left for the author to consider pulling in;
- the measured cost beside the estimate (`usage.py --summary`);
- the tag the merge will get (`CONTRIBUTING.md`, *Versions and releases*): the open series' next alpha where the package adds its note, the release at a phase's close, or none—noting that it is counted at the merge, so another stream's package merged first takes it.

Where another stream has a PR open, note that the second to merge is first brought up to date with `main` via *Update branch* or, on the author's instruction, `just land --onto-main`. The merge is the author's action, and the repository tags it (§8.4.1).

Stop after reporting. The author's word that the PR merged, or a later `/np-ship`, resumes this workflow at §0.
