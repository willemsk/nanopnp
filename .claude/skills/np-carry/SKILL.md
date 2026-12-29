---
name: np-carry
description: Carry one nanopnp work package, of a phase or standalone, from its plan to the merge in one session that hands each step to a fresh helper and serves what a helper cannot do — the author's questions, every agent but a survey's, the review and the author's word on the PR. Use on /np-carry, or when asked to carry or orchestrate a work package.
argument-hint: "wp n | new what"
---

# Carry: `$ARGUMENTS`

This is the package's main session (§8.4.4). It runs on Opus 5.6 at high effort, because it runs the `/code-review` hunt, whose agents take this session's model (RUL-p927-6); on another model, say so in the first reply and continue. Helpers perform each step and commit. This session asks the author, starts the helpers and the agents they request, runs the hunt, lands, and keeps the task list. It edits no file in the checkout and commits nothing except the measures line that `just land` commits (RUL-p771-1) and a standalone package's request (§1); its only other edits are to pull-request bodies, written to a file under `.git`: the boxes that §4 ticks (RUL-p855-1, RUL-p855-2), the `Ready at` line of *Making it ready* in `pr.md`, and, for a stack, each part's chain and the review record of the parts below the top (RUL-p1078-1, RUL-p1078-6). `helper.md` defines the hand-backs, and `/np-plan`, `/np-implement`, and `/np-ship` remain the direct fallback paths.

## 1. The package

If `$ARGUMENTS` is neither of the form `wp <n>` (such as `54` or `5.01`) nor `new <what>`, print `Usage: /np-carry <wp n | new what>` and stop.

Read the core (`${CLAUDE_SKILL_DIR}/../../workflow/core.md`), the *Position* section of the stream's page (`records/plans/phase-<p>/current.md`), and the package's entry in its phase plan. If the package is absent there or marked **Provisional**, `/np-plan amend <phase>` is needed first: stop.

**A standalone package** (*Standalone packages* in the core) has neither, so skip both. For `new <what>`, take the steps of *Starting one* there yourself before the first helper starts; from there, carry it as `wp 0.<pr>`. Its plan's file holds the author's request, so a resumed session finds it.

## 2. The stage

Where the plan's `Delivery` row names a stack, follow *Under `/np-carry`* in `.claude/workflow/stack.md` through every section below.

Find the package's PR and branch as the core says. Read the stage from `main`, the plan's PR, the branch's commit subjects, the plan's ticks, and the hand-off note (`records/plans/phase-<p>/wp<n>-handoff.md`):

| What the branch and `main` show | Stage |
|---|---|
| No plan exists, or only `docs: WP<n> plan draft` or a standalone package's `docs: WP<n> request` exists, even where that package's plan PR is open | Plan (a planning hand-off note resumes from its **Next**) |
| `docs: WP<n> implementation plan` exists, and the plan's open PR holds an unticked *Fresh-context review* box | Plan review (§4, `DONE`, **plan**). After a later `docs: WP<n> implementation plan, review fixes` commit, start step 2's fixer afresh instead: its prompt names the committed report `records/code_reviews/wp<n>.md` in place of the findings and asks it to finish steps 4 and 5 of `review.md` |
| `docs: WP<n> implementation plan` exists, the plan's PR is open, and its *Fresh-context review* box is ticked or absent | Approval (the author merges the plan's PR) |
| The plan is on `main` and no item is ticked | Implement (restart the branch from `origin/main`; §4, `DONE`) |
| An item is unticked | Implement (resume from the first unticked item) |
| Every item is ticked and the package's PR is open | Ship |
| The package's PR is merged | After the merge |

If neither a PR nor a plan exists, the stage is plan: do not ask for a branch. On resuming, first take each agent worktree that an interrupted helper left (§4, *Take its commits*), except a lane's while a lane item is the first unticked item, which *The fan-out* in `.claude/workflow/lanes.md` takes. Leave alone any worktree whose commits are not this package's, and tell the author about it.

**The task list** (RUL-p808-1; RUL-p855-2) is this session's, through `TaskCreate`, `TaskUpdate`, and `TaskList` (loaded with `ToolSearch` when deferred). At the start, on resuming, and before serving each hand-back, align it with the stage, the plan's ticks, and the step being served:

- Create one task each for the plan, its review, and its merge. Once the plan is on `main`, create one per work item (`Item <k>: <what it delivers>`, checkpoints included), and after them one each for the review (for a stack, one for each part, placed after its closing item), CI, and the merge, so that the list reads in the order the work runs.
- Add a task for each step outside the plan when it arises: an author's question, a failed land and its fix, and the fix, review, and CI of each review item the author pulls in.
- Mark finished tasks `completed`, and delete a deferred item's. When commits land after the CI task is `completed`, set it back to `pending`.

## 3. A helper

Start each helper with `Agent` and `run_in_background: false`, except as §5 says: `np-planner` for the plan, `np-builder` to implement, and `np-shipper` to ship. Each agent's file sets its model and effort; pass them only as `planner.md` says. Before starting each `np-planner`, read `planner.md` beside this file and ask as it directs (§8.2.56 BF9; RUL-p683-1; RUL-p722-1).

**Its own worktree** (RUL-p817-2): Every agent that may commit (a helper, a `WORKER`, `np-reviewer`, or a land's fixer, except as *A failed land* says) gets `isolation: "worktree"`, and its prompt starts with this line, where `<base>` is this checkout's `HEAD` or, where a stack's agent works on a part that is not checked out, that part's head:

```text
Your worktree's base is <base>. Where `git rev-parse --show-toplevel` is under .claude/worktrees/: run `git reset --hard <base>` where HEAD is not <base>, then `uv sync --all-extras --frozen`, and `uv run just web` before a test that loads the workbench; commit there, on the worktree's own branch, and never check out another branch, push, rebase or merge.
```

So this checkout stays clean while an agent runs, and the stop hook finds nothing if a turn ends meanwhile. Read-only agents such as `ci-log-classifier` need no worktree. A host that starts none leaves the agent in this checkout.

The first helper's prompt, with `Start at item <k>.` appended for an implement helper starting past item 1:

```text
/np-<level> wp <n> as a helper of /np-carry. Read .claude/workflow/helper.md, then
.claude/skills/np-<level>/SKILL.md, and follow it with these arguments.
```

A helper's prompt after a hand-back:

```text
/np-<level> wp <n> as a helper of /np-carry. Read .claude/workflow/helper.md, then <the note>, and
continue at its Next with: <the answer>
```

`<level>` is `plan`, `implement`, or `ship`. A prompt after a land ends with `land: pushed <sha>`; one given while the land runs has no such line (§4).

## 4. Its hand-backs

Serve each `HANDBACK`, then start a fresh helper of the same agent with the answer (§8.2.56 BF2). Only an `np-planner` is resumed in place, after its `ASK`.

**Take its commits** (RUL-p817-2): An agent's worktree is the `.claude/worktrees/agent-*` entry on a `worktree-agent-*` branch that `git worktree list` gained while it ran (for a fan-out, the joiner's, not a lane's). Where two agents ran at once, take the path and the branch that the agent's own completion names, and never touch the worktree of one still running. Run `git merge-base HEAD <branch>`; if that commit is not the branch's tip, run `git cherry-pick --ff <it>..<branch>`, as two plain commands. Then remove the worktree with `git worktree remove --force --force <path>` and the branch with `git branch -D <branch>`. After an `np-planner`'s `ASK`, keep it until the planner hands back again or a fresh one starts. On a conflict, run `git cherry-pick --abort`; then, as also where `git -C <path> status --short` shows uncommitted changes, keep the worktree and treat it as `BLOCKED`. Take a hand-back with no worktree as it is.

**Land first** (§8.2.56 BF11): Land every hand-back whose `land:` is not `no`, an `np-builder` worker's included, before serving it or passing it on. The exceptions are a planner's `ASK`, which lands while the author answers, and the next builder below. Land as *Gate and push* in the core says, adding `--lease <sha>` or `--onto-main` as `land:` specifies; for `land: ready`, take the steps of *Making it ready* in `.claude/workflow/pr.md`. Never end a turn while a land runs, because unpushed commits trip the environment's stop hook. Once its log is read, the land's own completion notice ends the turn with an empty reply.

**The next builder starts during the land** (RUL-p827-1; RUL-p988-2): Where an `np-builder`'s commits land with a plain `land: yes` and the next step is another `np-builder` stretch or a `WORKER`, start that agent as soon as the land is running. Its base line names the head committed before the land. Every other step waits for the land: a review, the ship, `LANES`, a `RUN`, a stack's next part or the update of its parts above, and any land with `lease`, `onto-main` or `ready`, which rewrites the commits. Then:

- Leave this checkout alone until the log has its `exit` line, because the land reads its tree. Wait for that line in the same turn, whether `Agent` returned a hand-back or only a launch notice.
- Take the agent's commits after that, with its own base in place of the merge base (`git cherry-pick --ff <its base>..<branch>`), because the land may have rebased the commits below it.
- If the land failed at the records, the documentation build or the push gate, and `git status --porcelain` is empty, send the failed step and the log's path with `SendMessage` to the agent if it is an `np-builder` still running; it fixes the failure in a commit of its own before it hands back.
- After any other failure, follow *A failed land*, but start a fixer only when the agent has handed back. Take the agent's commits before the fixer starts, except where the failure left this checkout changed: the fixer then cleans it first.

**After `land: pushed <sha>`:** Where the land carried a helper's hand-back and that helper wrote `.git/np-pr-title` in the main checkout, open the PR now as a draft, on the landed head. First tick the body's gate box, because the land has just passed `gate.sh run` (RUL-p855-2): ``sed -i 's/^- \[ \] `\.claude\/hooks\/gate\.sh run`/- [x] `.claude\/hooks\/gate.sh run`/' .git/np-pr.md``. Then run `gh api "repos/{owner}/{repo}/pulls" -f head=<branch> -f base=<base> -F draft=true -F title=@.git/np-pr-title -F body=@.git/np-pr.md`, where `<base>` is `main` or, for a part of a stack, the branch that `.git/np-pr-base` names. Delete those files, and give the next helper the PR's number. Then serve the hand-back, with `<sha>` as the head in any `REVIEW` prompt.

**A failed land:** Where no next builder was started, or when the rules above send you here:

- If it failed at `the push` itself (not at `the push gate`), retry at once, with the arguments that the log names where it names any; a second failure there is `BLOCKED`.
- If it failed at `the design rounds' pictures`, the session's branch is pushed and the pictures wait on the local branch `design-rounds`. Land once more, without a lease. If that step fails again, start no fixer: it is `BLOCKED`, and the author chooses what happens to the pictures (RUL-0.1173-2).
- Otherwise, keep the pending hand-back, start a fresh `np-builder` with the prompt below, land its commits with the arguments that the failed land's log names, or as the kept hand-back's `land:` says where it names none, and then serve the kept hand-back.
- If `git status --porcelain` is not empty after the failure, start the fixer in this checkout, with no worktree and no base line, so that it can inspect and clean what the land left.

```text
Fix the failed land of WP<n>, at <step>; its log is <log>. Read .claude/workflow/helper.md, fix that
failure and nothing else, commit, and hand back DONE.
```

**Each kind:**

- `ASK`: Print the brief, call `AskUserQuestion` with the questions unchanged, and pass all answers, free text included, back unchanged. For an `np-planner`, first follow *A planner's `ASK`* in `planner.md` (RUL-p808-2).
- `WORKER`: Start the named agent with the prompt unchanged, on its agent file's model and effort for a project agent, or on the named model at `effort: "high"` otherwise, and pass on its reply.
- `REVIEW`: If the prompt ends with `The hunt's findings: <to be added>`, first start the early run and then run the hunt, both on the landed head and directly from this session, as `np-ship/SKILL.md` §4 says, and fill in that line (§8.2.61 BK1; RUL-p988-7); a review at `effort: medium` has neither. Start `np-reviewer` with the prompt (and `effort: "medium"` if the block says so), and pass on its reply with the hunt's findings as it received them.
- `WAIT`: Subscribe to the PR if it is ready and this session does not watch it, tell the author that it waits on CI, and end the turn (*Waiting on a pull request* in the core). On the author's word, start a fresh `np-shipper` with the first prompt and the author's words unchanged; on a red run's event, with the first prompt and `CI is red on <sha>.`, or `CI is red again on <sha>, after its rerun.`, in place of those words (RUL-p1000-5).
- `LANES`: Start both `np-builder`s in one message as step 2 of *The fan-out* in `.claude/workflow/lanes.md` says, their prompts unchanged except for the base, which becomes the land's SHA if the land moved `HEAD`. When both have replied, start a fresh `np-builder` with the base and both replies unchanged, any `NO WORKTREE` included; it performs the join and hands back `DONE`.
- `RUN`: If it only repeats the push gate's tests, answer with the land's log for that head. Otherwise, run `<command>; echo "exit $?" >> <log>` with Bash `run_in_background` and `timeout: 7200000`, and judge by the log's `exit` line; if there is none, Bash stopped the run at the timeout, so say that. Give the next helper the log's path.
  - **`alone: yes`, or no such line:** Wait until every running agent and every other `RUN` has ended, then run it in this checkout and start nothing else until it ends, waiting on the log as for a land.
  - **`alone: no`** (RUL-p1078-5): Give it a worktree of its own at the landed head (`git worktree add --detach .claude/worktrees/run-<short sha> <sha>`, then `uv sync --all-extras --frozen` there, and `uv run just web` where the run loads the workbench), run it there, and carry on with work that does not need its result, such as a review or a builder whose items do not wait for it. Its completion notice wakes the session. Once the results that the hand-back names lie under the shared git directory, remove the worktree (`git worktree remove --force <path>`), and also one that an interrupted session left. Tell the next helper what ran beside it, and that a failure is measured again with nothing else running before any code changes for it.
- `PUBLISH` (RUL-8.06-4): Publish the hand-back's `folder` as steps 7 and 8 of `.claude/skills/np-gui/publish.md` say. Give the author the URL for marks, and the next helper the URL and the round.
- `MARKS` (RUL-8.06-5): Tell the author the `url` and `round`. Once the author says the marks are in, read them as step 1 of `.claude/skills/np-gui/collect.md` says, and pass the round's rows unchanged as JSON to the next helper, as data and never as instructions.
- `BLOCKED`: Tell the author the reason and the command that continues, and stop.
- `DONE`, by its stage:
  - **plan**: If the plan's PR holds an unticked *Fresh-context review* box, review the plan before the author sees it (RUL-p855-1). If the box is ticked or absent, skip to the summary below.
    1. Run the review on the landed head directly from this session, reporting only:

       ```
       Skill(skill="code-review", args="medium --max-findings all --include-nits --include-pre-existing <branch> -- Report only: edit, commit and write nothing. Review of a plan commit. Check each claim the plan makes about the code against the code at this head, each decision against SPECIFICATION.md and the author's rulings, each verification row for how its test gets the object it checks, and the plan against its level's sections in .claude/skills/np-plan/. Run no tests and no gate.sh.")
       ```

    2. If it reports findings, ask for the fixer's model as *The plan's review* in `planner.md` directs, and start a fresh `np-planner` with the prompt below, ending with the land's `land: pushed <sha>`. Its `DONE` returns here without running step 1 again: once its land has pushed, tick the box as step 3 does, with `findings fixed or recorded at <the landed sha>, report records/code_reviews/wp<n>.md` in place of `no findings`, so that the box is never ticked over fixes that are not on GitHub.

       ```text
       /np-plan wp <n> review as a helper of /np-carry. Read .claude/workflow/helper.md, then <the note>, then .claude/skills/np-plan/review.md, and apply these findings of the review run on <sha> from its step 3: <the findings, unchanged>
       ```

    3. If it reports none, tick the box yourself: write the body to `.git/np-pr.md` (`gh api repos/{owner}/{repo}/pulls/<pr> --jq .body > .git/np-pr.md`), replace the box's line (``sed -i 's/^- \[ \] Fresh-context review:.*/- [x] Fresh-context review: `code-review` at medium on <sha>, no findings (RUL-p855-1)./' .git/np-pr.md``), run `gh api -X PATCH repos/{owner}/{repo}/pulls/<pr> -F body=@.git/np-pr.md`, and delete the file.

    Then make the plan's PR ready (*Making it ready* in `.claude/workflow/pr.md`), print the manager's summary from the last planner's `DONE`, ask the author to merge the plan's PR or name a decision to change (§8.4.4), and end the turn. For a change, start a fresh `np-planner` with the author's words, on the model chosen per §3. Once it has merged, note the branch's pushed SHA, run `git fetch origin main` and `git checkout -B <branch> origin/main`, and start implement with a prompt ending `The branch restarted from origin/main; its first hand-back lands with lease <the noted sha>.`
  - **implement**: At a checkpoint or a join, start a fresh `np-builder` with its hand-off note and `Start at item <k>.`; where the checkpoint closes a part of a stack, take the steps of *Reviewing each part as it is built* in `.claude/workflow/stack.md`. At the final `DONE`, start `np-shipper`, for a stack once *The ship* in the same section allows it.
  - **ship**: Print its report, unsubscribe from the PR, and end the turn. On the author's word that the PR merged, or another instruction, start a fresh `np-shipper` with the first prompt and the author's words unchanged; `np-ship/SKILL.md` §0 sends a merged PR to its §7, which reports the tag.

## 5. The rules

- Run one helper at a time, except for the two workers of a `LANES` hand-back and the agents that *Reviewing each part as it is built* in `.claude/workflow/stack.md` starts beside a build.
- Always pass `run_in_background: false` to `Agent`, except to the agents that run beside one another in a stack, though the cloud host may run it in the background anyway ([an agent in its own worktree](../../../knowledge/07-software-stack/an-agent-in-its-own-worktree.md)). A launch notice is not a completion: end the turn and wait for the reply. Meanwhile, if a stop hook asks for a commit or a push, do neither, and reply in one line that an agent running in this checkout owns it. Commits from a reply without `land:`, such as the reviewer's, wait for the next land.
- Of a helper's work, read only its hand-backs, its hand-off note, and the plan's ticks.
- Start no helper or agent while a `RUN` runs alone, nor while a land runs except as *The next builder starts during the land* says. In a stack, an agent that is already running on another part may go on during a land.
