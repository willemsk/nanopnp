# A pull request and its In brief

Read this file before writing an *In brief* or opening or updating a pull request. An outside contributor's pull request uses `.github/pull_request_template.md` instead (§8.2.67 BQ2).

## The In brief

Every phase plan, work-package plan, and work-package pull request opens with this section, for an author who does not write code (§8.2.33 AI7; §8.4.4):

```markdown
## In brief

Write about 250 words (at most 10% over, i.e. 275 words) in plain prose, with no backticks or
internal identifiers.

**What changes.** Explain what the reader or user will notice and why it matters.
**Cost.** State the effort in sessions, agent hours, and author touches based on measured
comparable packages (§8.3), plus any user-facing cost (runtime speed, new dependencies, or money)
in plain units.
**What could go wrong.** List each meaningful risk and how the user or author would notice it.
**Your call.** State each decision the author owns as a clear question, followed by
*Recommendation:* and the single main reason behind it.
```

## The PR contract

- **Opening and reusing:** Open the branch's pull request against `main` as a draft, or reuse the open one, without asking. It stays a draft until *Making it ready* below. Reuse one only after checking its repository, exact head branch, and `main` base, and keep human edits and review evidence. For a part of a stack, `stack.md` gives the base, title, and description. If you cannot create the PR, report the blocker and the pushed branch.
- **Title:** Use `feat: WP<n> — <what it delivers>`, or `fix: WP<n> — <what it delivers>` for a package that fixes findings. Use `docs: plan WP<n>: <title>` for a work-package plan, without an em dash, so that *The package's PR and branch* in `core.md` does not mistake it for the package's PR. Use the commit's subject for any other plan level, and `chore: <what>` for a chore.
- **Body:** Start with the In brief (a part of a stack puts its chain above it; a chore has none), then fill in the template below and end with this session's attribution footer. Tick a checklist line only for a check that ran. Give numbers rather than adjectives: convergence rates with their meshes, route agreement, and timings, each with its stabilisation mode. Link derivations and tables rather than copying them. On a reused PR, bring the body up to date with the tree, and update the In brief if the review changed an author's decision.

## Making it ready

A pull request is a draft until its work is done (RUL-p988-7). Each push to a draft runs only lint and the documentation build. Marking it ready starts the full CI, whose `CI result` the merge needs. Take these steps once every finding is closed, the records are in their merged state, and the body is up to date:

1. **Land with the commits grouped** (RUL-p988-6): run `uv run just land <log> --onto-main --group`, or for a part of a stack follow *Making the stack ready* in `stack.md`. After the push gate, the land joins neighbouring commits of one work item, of the plan, or of the review, folds the bookkeeping into them, and changes no file.
   - The rule joins little in a change whose commits name no work item. Where `uv run .claude/scripts/group_commits.py origin/main --dry-run` (for a part of a stack, the branch below in place of `origin/main`) shows more than about ten commits left, write a groups file outside the checkout as that script's header says and land with `--group <file>`. Only neighbours can be joined.
   - The land gives the commits new shas, so take each sha that the body names from its log.
2. **Wait for the push's own run, then mark it ready.** GitHub can create the run of a push some seconds late. Where the pull request is marked ready before that run exists, the late draft run can cancel the full run. It is then the newest run on the head and reports no `CI result`, so GitHub refuses the merge. Wait with Bash `timeout: 600000` until the landed head has a `pull_request` run, which the command prints as `run <id>`:

   ```bash
   timeout 590 bash -c 'sha=$(git rev-parse --verify "<head sha>^{commit}") || exit 1; until id=$(gh api "repos/{owner}/{repo}/actions/workflows/ci.yml/runs?event=pull_request&head_sha=$sha" --jq ".workflow_runs[0].id // empty") && [ -n "$id" ]; do sleep 10; done; echo "run $id"'
   ```

   - **No run appears:** GitHub starts no `pull_request` run while a pull request conflicts with its base, so resolve the conflict, land, and wait again. Where there is no conflict, tell the author and leave the pull request a draft. Do not mark it ready before the run exists.
   - **Already refused** (`Required status check "CI result" is expected`): GitHub also refuses with this while the full run is still going, and that needs only time. Where the newest `pull_request` run on the head has a job named `draft result` (`gh api repos/{owner}/{repo}/actions/runs/<id>/jobs --jq '.jobs[].name'`), run `gh api -X POST repos/{owner}/{repo}/pulls/<n>/ccr/convert_to_draft`, or `update_pull_request` with `draft: true`, then mark it ready again. Re-running the cancelled run does not help, because it stays the older run.

   Mark it ready with `gh api -X POST repos/{owner}/{repo}/pulls/<n>/ccr/ready_for_review`, or with `update_pull_request` and `draft: false`. On a package's pull request, first add the line `Ready at <sha>.` under **Verification**, with the SHA that the land pushed. Leave that line as it is after later commits, because a resumed ship finds from it what no review has read (`np-ship/SKILL.md` §0).
3. **Land any later commit the same way,** such as the fix of a red CI. The pull request stays ready.

A helper of `/np-carry` hands back `land: ready`, and the main session takes these steps.

## The body's template

Delete any section that does not apply, except *Specification changes*, where "None." is a required answer. A chore keeps only *What this delivers*, *Specification changes*, and *Verification*. `/np-implement` fills the template in, and `/np-ship` keeps it current.

```markdown
## What this delivers

<!-- One paragraph, then the new or substantially changed modules by path. -->

## Identifiers discharged

<!-- Every FR-, QR-, CON-, PHY-, NUM-, VER-, VAL-, and RSK- identifier this PR closes or implements. -->

| Identifier | Discharged by |
|---|---|
|  |  |

## Specification changes

<!-- Every amendment and NOTE with its argument. For a changed tolerance, explain why the specified *reference* was the wrong quantity. -->

None.

## Measured

<!-- Concrete numbers with the configuration that produced them: rates with their meshes, timings with DOF counts, the minimum damping factor and the rung that needed it. At ship time, the work's cost from `.claude/scripts/usage.py --summary` (§8.4.5). -->

## Deliberately not done

<!-- What a reader will expect here and not find, which package owns it next, and any switch left behind a flag with its default. -->

## Verification

- [ ] `.claude/hooks/gate.sh run` passed on this branch (lint, format, types, the lock check, and the per-push selection without the `ci` tests, which CI runs; or ruff alone when the branch changes only Markdown).
- [ ] The strict documentation build passed (`uv run just docs`), which CI's `docs` job checks on every push, including prose-only pushes.
- [ ] Every added or changed test is in the test scope (`SPECIFICATION.md` §8.2.13 N1) and its name states which silent failure it catches; any test outside the scope was deleted rather than kept.
- [ ] No test was skipped, `xfail`ed, or had its tolerance loosened to make the suite pass.
- [ ] `uv.lock` was regenerated if `pyproject.toml` changed.
- [ ] Any switch set away from the validated default is opt-in, default off, and recorded in the FR-25 manifest.
- [ ] Durable findings were written into `knowledge/` as concepts, marked `[tested: <test>]` (naming an in-scope test) or `[verified]` with their source, and logged.
- [ ] `records/plans/` was updated with Outcome annotations wherever a prediction was wrong, and the work-package section of the phase plan was updated.

<!-- Tiers 3 and 4 do not run in CI. State and give the result of either if it was run locally; if a `slow` benchmark backs a claim above, name it. -->
```
