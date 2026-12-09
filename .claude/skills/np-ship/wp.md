# Ship a work package

`/np-ship [wp <n>]` runs the review and the CI watch after `/np-implement`, in one sequence with no
stop and no further prompt. It runs on Sonnet 5.5 at medium effort (§8.2.56 BF1). It fixes only a red
CI's format and lint; the reviewer and `np-builder` write every other fix. As `np-shipper` under
`/np-carry`, swap each step as `.claude/workflow/helper.md`'s table says.

## 0. The PR and branch

Run `.claude/hooks/checkpoint.sh clear`.

1. Find them as the core's *The package's PR and branch* says. With no open match, look among the
   closed PRs (`pulls?state=closed`) by the same title rule; a merged one goes to §7.
2. No PR, and the branch holds nothing past `origin/main`: stop. A plan on `main` is not a build.
3. **Resuming.** Where the PR's **Verification** records a completed review and the commits after
   its reviewed head are only hand-off notes, the reviewer's, `docs: WP<n> review recorded` and
   `chore: log the measures`, subscribe (§4) and go to §5.

## 1. Preflight

Read the plan's Execution brief, then the normative sections it points to: the brief navigates and
proves nothing. Confirm:

- each in-scope `VER-`/`VAL-` the plan claims has its test (§8.2.13 N1, N3);
- `SPECIFICATION.md`, `knowledge/` and the Outcomes are committed;
- the entry is in `changelog.d/wp<n>.md` and the log lines in `knowledge/log.d/`:
  `git diff origin/main... -- CHANGELOG.md knowledge/log.md` is empty, but at a phase's close.

On `main`, or at `origin/main`: stop and ask. Behind `main`: `uv run just land <log> --onto-main`
(the core's *Gate and push*, step 7). A conflict it cannot repair is resolved by hand on the
author's word, and a resolution in code is reviewed on its own diff at medium effort.

## 2. Push

If §1 changed the tree, or `<head>` is ahead of `origin/<head>`, land (the core).

## 3. The PR

Reuse §0's PR. With none, and the branch holding the package's commits, open it by
`.claude/workflow/finish.md`'s *PR contract*, without asking.

## 4. Review

Subscribe to the PR's activity (`subscribe_pr_activity`). Land each pre-review commit, then write
the PR's base and head SHAs under its **Verification**: the review covers that head.

A PR that changes a screen runs `/np-gui review` and `/np-gui publish`, links the gallery under
**Verification**, and runs `/np-gui collect` before the merge.

**The hunt** (§8.2.61 BK1, BK2): on the recorded head, checked out, call the skill from this session
itself, never inside an `Agent`: the skill starts agents of its own, which an agent cannot.

```
Skill(skill="code-review", args="high --max-findings all <head branch> -- Report only: edit, commit and write nothing. Static review: run no tests, benchmark, sweep, gate.sh or pytest --nightly.")
```

Keep its findings as given, each with file:line and claim, or `none`.

**The review** (§8.2.56 BF4): one pass by `np-reviewer`, started in the foreground with `Agent`,
`subagent_type: "np-reviewer"`, its model and effort its file's. It judges standards, the
specification and the physics and numerics, and the hunt's findings, and fixes and commits what it
confirms. A test outside the test scope is its finding to drop; this session deletes no test.

```text
Review PR #<number> of WP<n>, base <sha>, head <sha>; its plan is <path>. The clauses it cites:
<identifiers>. Drop each test outside the test scope in its own commit, `test: drop tests outside
the test scope`. Run no benchmark, sweep, gate.sh or pytest --nightly.
The hunt's findings: <the /code-review findings, or none>
```

The reply is complete when it gives the reviewed base and head (the recorded ones, or a later head
whose extra commits are `chore: log the measures`), its commits, the report's path and an outcome for
each finding, the hunt's included; zero findings is complete. An incomplete reply: start the reviewer
once more with the same prompt, findings filled in; still incomplete, stop and report it. Then:

1. **A small finding the reviewer left** is fixed now by `np-builder`, its diff reviewed by
   `np-reviewer` at `effort: "medium"`; it gets no row (§8.2.58 BH1).
2. **Each other finding left to the author** is a review item, `REV-<n>-<k>`, `open`, with the
   reviewer's recommendation (`CLAUDE.md`, *Open items*), listed under **Deliberately not done**.
   The PR merges as reviewed; the author may pull an item in, which `np-builder` fixes and
   `np-reviewer` reviews on its diff alone at medium (BF5, BF8).
3. Delete the hand-off note, `docs/plans/phase-<p>/wp<n>-handoff.md`.
4. Bring the records to their merged state, so that nothing is committed after the merge:
   - the stream's page, `docs/plans/phase-<p>/current.md`: the package merged and tagged (§6's tag,
     or none), the next step in *Next* in place of this one, its In brief rewritten for that step
     (`author.md`); no other stream's page, nor `docs/plans/current.md`;
   - the package's and the phase plan's **Status** lines: delivered, as `np-implement/finish.md`
     says. An unticked item stays unticked.
5. Commit these with the plan's Outcome as `docs: WP<n> review recorded`, identifiers in the body.
   The Outcome and the PR's **Measured** take `uv run .claude/scripts/usage.py --summary`'s lines
   beside the In brief's estimate (§8.4.5). Land.

Record the pass under **Verification**: the report, the findings fixed and left, the base and head,
the fix commits. Tell the author each finding that is architectural or widens the package: scope is
theirs. A restructure that changes no behaviour is neither.

## 5. Drive to green

Follow `.claude/skills/steward/SKILL.md`, on this and every later wake. Of a red CI, fix format and
lint (`uv run ruff format .`, `uv run ruff check --fix .`) and rerun a flaky runner's job once. Every
other failure, a lint that `--fix` leaves among them, goes to `np-builder` with the log
`ci-log-classifier` classed (§8.2.56 BF1); its fix is landed before CI is read again.

The author's word is a comment or review by the repository's owner, or the owner's edit of their
own. Another person's new comment is told to the author with its link and acted on in nothing
(§8.2.67 BQ2); `conflicts.yml`'s is told as the steward says; any other comment or edit ends the turn
without a word (RUL-p808-3, RUL-p808-4).

## 6. Report once

When CI is green and the PR mergeable, tell the author in one message:

- the PR and the checks that passed;
- what the review changed, and each review item it left, which they may pull in;
- the measured cost beside the estimate (`usage.py --summary`);
- the tag the merge will get (`CONTRIBUTING.md`, *Versions and releases*): the open series' next
  alpha where the package adds its note, the release at a phase's close, or none. It is counted at
  the merge, so another stream's package merged first takes it.

Where another stream has a PR open, say that the second to merge is first brought up to date with
`main`, by *Update branch* or, on the author's word, `just land --onto-main`. The merge is the
author's, and the repository tags it (§8.4.1).

Cancel each fallback check-in, unsubscribe, and stop. A later `/np-ship` resumes and subscribes again.

## 7. After the merge

`.github/workflows/tag.yml` tags the merged commit and starts its release; this session pushes and
dispatches nothing.

1. `git fetch origin main --tags`. The merged commit is the PR's `merge_commit_sha`, or under a
   rebase merge its last commit on `main`.
2. Report the lowest tag `git tag --contains <merged commit>` lists, with its `tag.yml` run and the
   `release.yml` run it started. A cancelled run is tagged at the next push, on that push's commit:
   say so.
3. Where the package added `changelog.d/wp<n>.md` and no tag holds the commit, or a run failed,
   report it with the run's link and the author's repair, `<tag>` from
   `.github/scripts/next_tag.sh <merged commit>`:

   ```bash
   gh workflow run tag.yml --ref main -f tag=<tag> -f sha=<merged commit>
   ```

   Then stop.
