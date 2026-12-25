---
name: np-ship
description: Ship a finished nanopnp work package or close a phase — land it, reuse its PR, run the /code-review hunt and have np-reviewer review and fix it once, drive CI to green; a phase also checks its close and tags the release. Use when asked to ship, review or open the PR for a package, close a phase, or on /np-ship.
argument-hint: "[wp n | phase n]"
---

# Ship: `$ARGUMENTS`

If `$ARGUMENTS` is neither empty nor of the form `wp <n>` (such as `54` or `5.01`) or `phase <n>`, print `Usage: /np-ship [wp n | phase n]` and stop. Otherwise, read the core at `${CLAUDE_SKILL_DIR}/../../workflow/core.md`. For `phase <n>`, follow `${CLAUDE_SKILL_DIR}/phase.md`, which runs the sections below on the phase's close package.

`/np-ship [wp <n>]` runs after `/np-implement`. It runs on Opus 5.6 at high effort, because its `/code-review` hunt starts agents on this session's model; `np-shipper`, which runs it under `/np-carry`, swaps each step in the table of `.claude/workflow/helper.md` and leaves the hunt to the main session (§8.2.56 BF1; RUL-p927-6). `np-reviewer` and `np-builder` write every fix but formatting and lint.

## 0. The PR and branch

1. Find the PR and branch (*The package's PR and branch* in the core). If no open PR matches, search closed ones (`pulls?state=closed`) by the same title rule, and go to §7 if one is merged. Where the plan's `Delivery` row names a stack, follow *Finding a work package's parts* and *`/np-ship`* in `.claude/workflow/stack.md` through every section below.
2. If no PR exists and the branch holds no commits past `origin/main`, stop, because a plan on `main` is not a build.
3. **Resuming.** If the PR's **Verification** records a completed review:
   - **It is still a draft:** If the commits after the reviewed head are only hand-off notes, the reviewer's commits, commits reviewed on their own diff, `docs: WP<n> review recorded`, or `chore: log the measures`, finish whichever of §4's steps are left. With any other commit, continue at §1.
   - **It is ready:** Its commits were grouped, so their subjects no longer show what followed the review. Compare the branch with the head that the `Ready at` line names, or with the reviewed head where there is no such line (for a part of a stack, with the branch below in place of `main`):

     ```bash
     git fetch origin main <head branch> <that sha>
     git range-diff origin/main <that sha> origin/<head branch>
     ```

     Have `np-reviewer` review each change it shows, on its own diff at `effort: "medium"`, and record that under **Verification**, except for the measures, the reviewer's own commits, and what **Verification** already records as reviewed. Land any fix as *Making it ready* in `.claude/workflow/pr.md` says. Then go to §5.

   A later `/np-ship`, or a fresh `np-shipper` given the author's message, is the author's instruction to check; one told that CI is red goes to §5 the same way.

## 1. Preflight

Read the plan's Execution brief, then the normative sections it points to, because the brief proves nothing. Confirm that:

- every in-scope `VER-` or `VAL-` identifier the plan claims has its test (§8.2.13 N1, N3);
- all changes to `SPECIFICATION.md`, `knowledge/`, and the Outcomes are committed;
- the entry is in `changelog.d/wp<n>.md` and the log lines are in `knowledge/log.d/`, so that `git diff origin/main... -- CHANGELOG.md knowledge/log.md` is empty except at a phase's close.

If you are on `main` or at `origin/main`, stop and ask. If the branch is behind `main`, run `uv run just land <log> --onto-main` (`.claude/workflow/land.md`, step 7, which covers a stack). Resolve by hand a conflict it cannot repair only on the author's instruction, and have `np-reviewer` review a resolution in code on its own diff at medium effort.

## 2. Push

If §1 changed the tree, or `<head>` is ahead of `origin/<head>`, land the branch.

## 3. The PR

Reuse the PR of §0. If none exists and the branch holds the package's commits, open it as `.claude/workflow/pr.md` says, as a draft and without asking.

## 4. Review

Land every pre-review commit, then write the PR's base and head SHAs (a stack part's base is the branch below it) under its **Verification**, so that the review covers that exact head. If the PR changes a screen, run `/np-gui review` and `/np-gui publish`, link the gallery under **Verification**, and run `/np-gui collect` before the merge.

**The early run** (RUL-p988-7): Unless the change is prose alone (`git diff --name-only origin/main... | .github/scripts/prose-only.sh` exits `0`), start the full CI on the recorded head, so that it runs beside the review. No push has run the browser suite or the `ci` tests yet: the push gate leaves them out, and a draft's CI runs no test.

```bash
gh api -X POST repos/{owner}/{repo}/actions/workflows/ci.yml/dispatches -f ref=<head branch> -f 'inputs[early]=true'
```

**The hunt** (§8.2.61 BK1, BK2): With the recorded head checked out, invoke the skill directly from this session, never inside an `Agent`, because the skill starts agents of its own, and inside a helper these would lie below the two layers that `.claude/settings.json` allows. Name the two recorded SHAs, not the branch, so that a later push cannot change what the hunt reads. Its two `--include` options keep the minor findings and those in older code, which the skill otherwise leaves out without saying so (RUL-p1078-3, RUL-p1078-4). Keep its findings exactly as returned, each with `file:line` and its claim, or `none`.

```
Skill(skill="code-review", args="high --max-findings all --include-nits --include-pre-existing <base sha>...<head sha> -- Report only: edit, commit and write nothing. Static review: run no tests, benchmark, sweep, gate.sh or pytest --nightly.")
```

**The review** (§8.2.56 BF4): Run one pass by `np-reviewer`, in the foreground with `Agent` and its agent file's model and effort. It judges the diff and the hunt's findings, fixes and commits what it confirms, and drops any test outside the test scope; this session deletes no test itself.

```text
Review PR #<number> of WP<n>, base <sha>, head <sha>; its plan is <path>. The clauses it cites:
<identifiers>. Drop each test outside the test scope in its own commit, `test: drop tests outside
the test scope`. Run no benchmark, sweep, gate.sh or pytest --nightly.
The hunt's findings: <the /code-review findings, or none>
```

The reply is complete when it gives the reviewed base and head (the recorded ones, or a later head whose extra commits are `chore: log the measures`), its commits, the report's path, and an outcome for each finding, the hunt's included; zero findings is complete. If it is incomplete, start the reviewer once more with the same prompt and findings, and if it still is, stop and report that. Then:

1. **A small finding the reviewer left in the package's own code:** Have `np-builder` fix it now and `np-reviewer` review its diff at `effort: "medium"`; create no review item (§8.2.58 BH1).
2. **Each other finding the reviewer left**, including a small one in older code that the package neither changed nor broke (RUL-p988-4), and one against a decision of the implementing session (§8.2.33 AI4): Record an open review item, `REV-<n>-<k>` (`status: open`), with the reviewer's recommendation (*Open items* in the core), and list it under **Deliberately not done**. For a stack's part below the top, first ask the author as *What a review leaves open* in `.claude/workflow/stack.md` says. The PR merges as reviewed. The author may pull an item in, which `np-builder` fixes and `np-reviewer` reviews on its diff alone at medium effort (BF5, BF8).
3. Delete the hand-off note at `docs/plans/phase-<p>/wp<n>-handoff.md` (a standalone package's is in `docs/plans/standalone/`).
4. Bring the records to their merged state, so that nothing is committed after the merge. For a standalone package, only its own plan's **Status** line applies, with §6's tag:
   - In the stream's position page, `docs/plans/phase-<p>/current.md`, mark this package merged and tagged (§6's tag, or none), and set *Next* and the In brief to the next step.
   - Set both plans' **Status** lines to delivered as *Finishing* in `np-implement/SKILL.md` says, and leave any unticked item unticked.
5. Commit these with the plan's Outcome as `docs: WP<n> review recorded`, with the identifiers in the body. Put the lines of `uv run .claude/scripts/usage.py --summary` beside the In brief's estimate in both the Outcome and the PR's **Measured** section (§8.4.5), and read the early run once:

   ```bash
   gh api "repos/{owner}/{repo}/actions/workflows/ci.yml/runs?event=workflow_dispatch&branch=<head branch>&per_page=1" --jq '.workflow_runs[0] | {id, head_sha, status, conclusion}'
   ```

   Have a failure fixed as §5 says before going on, and have `np-reviewer` review the fix on its own diff at `effort: "medium"`. If it is still running, do not wait for it, because the ready run repeats it.
6. Make the PR ready (*Making it ready* in `.claude/workflow/pr.md`), which lands these commits.

Before step 6, record the pass under **Verification**: the report's link, the findings fixed and left open, and the base and head SHAs. Tell the author of any finding that is architectural or widens the package, because scope is the author's; a refactoring that changes no behaviour is neither.

## 5. Drive to green

Once the PR is ready, subscribe to it, tell the author that it waits on CI, and stop (*Waiting on a pull request* in the core; a helper of `/np-carry` hands back `WAIT` instead). When a red run's event arrives (RUL-p1000-5), or the author says CI has run or asks to check, follow `.claude/skills/steward/SKILL.md`. On a red CI, fix only formatting and lint (`uv run ruff format .`, `uv run ruff check --fix .`), and rerun a flaky runner's job once. Every other failure, including a lint error that `--fix` leaves, goes to `np-builder` with the log classified by `ci-log-classifier` (§8.2.56 BF1), and its fix is landed as *Making it ready* in `.claude/workflow/pr.md` says. After a fix or a rerun, stop again until the next red run or the author's word.

## 6. Report once

When CI is green and the PR is mergeable, tell the author in one message:

- the PR and the checks that passed;
- what the review changed, and each review item it left for the author to consider pulling in;
- the measured cost beside the estimate (`usage.py --summary`);
- the tag the merge will get (`CONTRIBUTING.md`, *Versions and releases*): the open series' next alpha where the package adds its note, the release at a phase's close, or none, counted at the merge, so that another stream's package merged first takes it.

Where another stream has a PR open, say that the second to merge is first brought up to date with `main`, by *Update branch* or, on the author's instruction, `just land --onto-main`. The merge is the author's, and the repository tags it (§8.4.1). Stop there; the author's word that the PR merged, or a later `/np-ship`, resumes at §0.

## 7. After the merge

`.github/workflows/tag.yml` tags the merged commit and starts its release; this session pushes nothing and dispatches nothing. For a stack, the package's PR is the top part.

1. Run `git fetch origin main --tags`, and take the merged commit from the PR's `merge_commit_sha`, or from its last commit on `main` under a rebase merge.
2. Report the lowest tag that `git tag --contains <merged commit>` lists, with its `tag.yml` run and the `release.yml` run it started. If a run was cancelled, say that the next push to `main` tags the commit.
3. If the package added `changelog.d/wp<n>.md` and either no tag holds the commit or a run failed, report the failure with the run's link and the author's repair command, with `<tag>` from `.github/scripts/next_tag.sh <merged commit>`, and stop:

   ```bash
   gh workflow run tag.yml --ref main -f tag=<tag> -f sha=<merged commit>
   ```
