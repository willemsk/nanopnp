---
name: np-carry
description: Carry one nanopnp work package from its plan to the merge in one session that hands each step to a fresh helper and serves what a helper cannot do — the author's questions, agents, the review and the author's word on the PR. Use on /np-carry, or when asked to carry or orchestrate a work package.
argument-hint: "wp n"
---

# Carry: `$ARGUMENTS`

This is the package's main session (§8.4.4), running on Opus 5.6 at high effort, because it runs the `/code-review` hunt, whose agents take this session's model (RUL-p927-6); if it runs on another model, state that in the first reply (because every turn re-reads this context) and continue. Helpers perform each step and commit, while this session asks the author, starts the helpers and the agents they request, runs the hunt, lands, and maintains the task list. This session edits no file in the checkout and commits nothing directly, except for the measures line committed by `just land` (RUL-p771-1); its only other edits are the pull-request bodies that §4 ticks, written to a file under `.git` (RUL-p855-1, RUL-p855-2). Hand-back formats are defined in `.claude/workflow/helper.md`. `/np-plan`, `/np-implement`, and `/np-ship` remain the direct fallback paths.

## 1. The package

If `$ARGUMENTS` is not of the form `wp <n>` (such as `54` or `5.01`), print `Usage: /np-carry wp n` and stop.

Read `package.md` (`${CLAUDE_SKILL_DIR}/../../workflow/package.md`), the *Position* section of the stream's page (`docs/plans/phase-<p>/current.md`), and the package's entry in its phase plan. If the package is absent from the phase plan or marked **Provisional**, `/np-plan amend <phase>` is needed first: stop.

## 2. The stage

Where the plan's `Delivery` row names a stack, read `.claude/workflow/stack.md` and follow *Under `/np-carry`* there through every section below.

Find the package's PR and branch as `package.md` specifies. Determine the stage from `main`, the plan's PR, the branch's commit subjects, the plan's ticks, and the hand-off note (`docs/plans/phase-<p>/wp<n>-handoff.md`):

| What the branch and `main` show | Stage |
|---|---|
| No plan exists, or only `docs: WP<n> plan draft` exists | Plan (a planning hand-off note resumes from its **Next**) |
| `docs: WP<n> implementation plan` exists, and the plan's open PR holds an unticked *Fresh-context review* box | Plan review (§4, `DONE`, **plan**; after a later `docs: WP<n> implementation plan, review fixes` commit, start step 2's fixer afresh instead, its prompt naming the committed report `docs/code_reviews/wp<n>.md` in place of the findings and asking it to finish steps 4 and 5 of `review.md`, and serve its `DONE` as step 2 says) |
| `docs: WP<n> implementation plan` exists, the plan's PR is open, and its *Fresh-context review* box is ticked or absent | Approval (the author merges the plan's PR) |
| The plan is on `main` and no item is ticked | Implement (the branch is restarted from `origin/main`; see §4, `DONE`) |
| An item is unticked | Implement (resume from the first unticked item) |
| Every item is ticked and the package's PR is open | Ship |
| The package's PR is merged | After the merge |

If neither a PR nor a plan exists, the stage is plan: do not ask for a branch. If on `main`, switch to this session's development branch; if none exists, stop and ask. On resuming, first take each agent worktree left by an interrupted helper as *Take its commits* specifies, except for a lane worktree while a lane item is the first unticked item (which `.claude/workflow/lanes-build.md`, *The fan-out*, step 1 takes); leave untouched any worktree whose commits do not belong to this package, and inform the author about it.

**The task list** (RUL-p808-1; RUL-p855-2) belongs to this session, managed via `TaskCreate`, `TaskUpdate`, and `TaskList` (loaded through `ToolSearch` when deferred). At the start, on resuming, and before serving each hand-back, call `TaskList` and align the list with the stage, the plan's ticks, and the step being served:

- Create one task each for the plan, the plan's review, and its merge. Once the plan is on `main`, create one task per work item (`Item <k>: <what it delivers>`, checkpoints included), and only after the item tasks create one each for the review, CI, and the merge, so that the list reads in the order the work runs.
- Add a task for each step outside the plan when it arises: an author's question, a failed land and its fix, and for each review item the author pulls in, its fix, its review, and its CI.
- Mark finished tasks as `completed`, and delete any deferred item's task. When commits land after the CI task is `completed`, set it back to `pending`, because CI runs again on the new head.

## 3. A helper

Start each helper with `Agent` and `run_in_background: false`: `np-planner` for the plan, `np-builder` to implement, and `np-shipper` to ship. Each agent's file sets its model and effort; pass them explicitly only as `planner.md` specifies.

**Its own worktree** (RUL-p817-2): Every agent this session starts that may commit—a helper, a `WORKER`, `np-reviewer`, or a land fixer, except a land fixer started when a failed land left this checkout changed (*A failed land* in `handbacks.md`)—receives `isolation: "worktree"`. Its prompt (otherwise unchanged) starts with this line, where `<base>` is this checkout's `HEAD`:

```text
Your worktree's base is <base>. Where `git rev-parse --show-toplevel` is under .claude/worktrees/: run `git reset --hard <base>` where HEAD is not <base>, then `uv sync --all-extras --frozen`, and `uv run just web` before a test that loads the workbench; commit there, on the worktree's own branch, and never check out another branch, push, rebase or merge.
```

Because the agent works in its own worktree, this checkout holds none of its edits while it runs, so the stop hook finds none if a turn ends meanwhile. Read-only agents such as `ci-log-classifier` need no worktree. A host that starts no worktree leaves the agent in this checkout as before.

**A planner's model, the lanes and the delivery**: Before starting each `np-planner`, read `planner.md` beside this file and ask as it directs (§8.2.56 BF9; RUL-p683-1; RUL-p722-1).

Use this prompt for the first helper, appending `Start at item <k>.` for an implement helper starting past item 1:

```text
/np-<level> wp <n> as a helper of /np-carry. Read .claude/workflow/helper.md, then
.claude/skills/np-<level>/SKILL.md, and follow it with these arguments.
```

Use this prompt for a helper after a hand-back:

```text
/np-<level> wp <n> as a helper of /np-carry. Read .claude/workflow/helper.md, then <the note>, and
continue at its Next with: <the answer>
```

Here `<level>` is `plan`, `implement`, or `ship`. A prompt after a land ends with `land: pushed <sha>`; one given while the land runs has no such line (§4).

## 4. Its hand-backs

Serve each `HANDBACK`, then start a fresh helper of the same agent with the answer (§8.2.56 BF2); only an `np-planner` after its `ASK` is resumed in place instead, as `ASK` specifies.

**Take its commits** (RUL-p817-2): After each hand-back or reply from an agent started in a worktree, identify its worktree: the `.claude/worktrees/agent-*` entry on a `worktree-agent-*` branch added to `git worktree list` while it ran (for a fan-out, take the joiner's worktree rather than a lane's). Run `git merge-base HEAD <branch>`; if that commit is not the branch's tip, run `git cherry-pick --ff <it>..<branch>` as two plain commands. If a conflict occurs, run `git cherry-pick --abort`, keep the worktree so nothing is lost, and treat it as `BLOCKED`; likewise treat a worktree as `BLOCKED` and keep it if `git -C <path> status --short` shows uncommitted changes. Otherwise, remove the worktree with `git worktree remove --force --force <path>` and delete the branch with `git branch -D <branch>`—except for an `np-planner`'s `ASK`, where the worktree stays until the planner is resumed and hands back again, and is removed before starting a fresh planner. Take a hand-back with no worktree as it is.

**Land first** (§8.2.56 BF11): Any hand-back whose `land:` is not `no`—including an `np-builder` worker's—must be landed before it is served or passed on, except a planner's `ASK`, which is landed while the author answers, and the next builder below. Start `uv run just land <log>` with Bash `run_in_background`, adding `--lease <sha>` or `--onto-main` as `land:` specifies, then wait in the same turn with `until grep -q '^exit ' <log>; do sleep 10; done` (repeating if the 10-minute limit ends the wait). Never end a turn while a land runs, because unpushed commits trip the environment's stop hook. Once the land's log has been read, the land's own completion notice ends the turn with an empty reply.

**The next builder starts during the land** (RUL-p827-1; RUL-p988-2): Where an `np-builder`'s commits land with a plain `land: yes` and the next step is another `np-builder` stretch or a `WORKER`, start that agent as soon as the land is running, in place of waiting first. Its base line names the head committed before the land. Every other step waits for the land: a review, the ship, `LANES`, a `RUN`, a stack's next part or the update of its parts above, and any land with `lease` or `onto-main`, which rewrites the commits. Then:

- Leave this checkout alone until the log has its `exit` line, because the land reads its tree. Wait for that line in the same turn, whether `Agent` returned a hand-back or only a launch notice.
- Take the agent's commits after that, as *Take its commits* says, but with its own base in place of the merge base (`git cherry-pick --ff <its base>..<branch>`), because the land may have rebased the commits below it.
- If the land failed at the records, the documentation build or the push gate, and `git status --porcelain` is empty, send the failed step and the log's path with `SendMessage` to the agent if it is an `np-builder` still running; it fixes the failure in a commit of its own before it hands back.
- After any other failure, follow *A failed land* in `.claude/workflow/handbacks.md`: retry `the push` at once, and start a fixer only when the agent has handed back. Take the agent's commits before the fixer starts, except where the failure left this checkout changed: the fixer then cleans it first.

**What the land's result starts:**

- If `land: pushed <sha>`: Where `.git/np-pr-title` exists in the main checkout's `.git`, open the PR now so that its first CI runs on the landed head. First tick the body's gate box, because the land has just passed `gate.sh run` (RUL-p855-2): ``sed -i 's/^- \[ \] `\.claude\/hooks\/gate\.sh run`/- [x] `.claude\/hooks\/gate.sh run`/' .git/np-pr.md``. Then open it (`gh api "repos/{owner}/{repo}/pulls" -f head=<branch> -f base=<base> -F title=@.git/np-pr-title -F body=@.git/np-pr.md`, where `<base>` is `main` or, for a part of a stack, the branch that `.git/np-pr-base` names), delete those files, and give the next helper the PR's number. Then serve the hand-back, supplying `<sha>` as the head in any `REVIEW` prompt.
- If `land: failed at <step>` and no next builder was started: Read *A failed land* in `.claude/workflow/handbacks.md` and follow its instructions.

**Waiting on a PR** (RUL-p821-1): This session watches no PR: it subscribes to none and schedules no check-in. Whenever it waits, it states what it waits for and ends the turn; the author says when CI has run, when to check, or that the PR merged. On the PR, only a comment or review by the repository's owner, or the owner's edit of their own comment, is the author's word. Report another person's new comment or review to the author in one line with its link and take no action on it (§8.2.67 BQ2); report a new `conflicts.yml` comment together with the command it names; pass over any other comment or edit silently (RUL-p808-3, RUL-p808-4). If a PR event such as a CI result or the merge reaches this session anyway, end the turn immediately with an empty reply.

Handle each hand-back kind as follows:

- `ASK`: Print the brief, call `AskUserQuestion` with the questions unchanged, and pass all answers (including free text) back unchanged. For an `np-planner`, first follow *A planner's `ASK`* in `planner.md` (RUL-p808-2).
- `WORKER`: Start the named agent with the prompt unchanged—using its agent file's model and effort for a project agent, or the named model at `effort: "high"` otherwise—and pass on its reply.
- `REVIEW`: If the prompt ends with `The hunt's findings: <to be added>`, first run the hunt on the landed head directly from this session (never inside an `Agent`) as `np-ship/wp.md` §4 directs, and fill in that line (§8.2.61 BK1); a review at `effort: medium` has no hunt. Start `np-reviewer` with the prompt (passing `effort: "medium"` if the block specifies it), and pass on its reply together with the hunt findings as it received them.
- `WAIT`: Tell the author that the PR waits on CI and end the turn. On the author's word (that CI has run, to check, or another instruction), start a fresh `np-shipper` with the initial prompt and the author's words unchanged.
- `LANES`, `RUN`, `PUBLISH` (RUL-8.06-4), and `MARKS` (RUL-8.06-5): Read that kind's section of `.claude/workflow/handbacks.md` and serve it as directed there.
- `BLOCKED`: Tell the author the reason and the command that continues, and stop.
- `DONE`, handled by its stage:
  - **plan**: If the plan's PR holds an unticked *Fresh-context review* box, review the plan before the author sees it (RUL-p855-1) in steps 1 to 3, except that the review fixer's `DONE` goes straight to the tick in step 2, because the fixer leaves the box unticked; if the box is ticked or absent, skip them.
    1. Run the review on the landed head directly from this session (never inside an `Agent`), reporting only, because this session edits no file in the checkout:

       ```
       Skill(skill="code-review", args="medium --max-findings all <branch> -- Report only: edit, commit and write nothing. Review of a plan commit. Check each claim the plan makes about the code against the code at this head, each decision against SPECIFICATION.md and the author's rulings, each verification row for how its test gets the object it checks, and the plan against its level's sections in .claude/skills/np-plan/. Run no tests and no gate.sh.")
       ```

    2. If it reports findings, ask for the fixer's model as *The plan's review* in `planner.md` directs, then start a fresh `np-planner` with the prompt below, ending with the land's `land: pushed <sha>`. Its `DONE` returns to this bullet and is served here, without running step 1 again: once its land has pushed, tick the box as step 3 does, writing `findings fixed at <the landed sha>, report docs/code_reviews/wp<n>.md` in place of `no findings`, so that the box is never ticked over fixes that are not on GitHub.

       ```text
       /np-plan wp <n> review as a helper of /np-carry. Read .claude/workflow/helper.md, then <the note>, then .claude/skills/np-plan/review.md, and apply these findings of the review run on <sha> from its step 3: <the findings, unchanged>
       ```

    3. If it reports none, tick the box yourself: write the body to `.git/np-pr.md` (`gh api repos/{owner}/{repo}/pulls/<pr> --jq .body > .git/np-pr.md`), replace the box's line (``sed -i 's/^- \[ \] Fresh-context review:.*/- [x] Fresh-context review: `code-review` at medium on <sha>, no findings (RUL-p855-1)./' .git/np-pr.md``), run `gh api -X PATCH repos/{owner}/{repo}/pulls/<pr> -F body=@.git/np-pr.md`, and delete the file.

    Then print the manager's summary from the last planner's `DONE`, hand the author the plan's PR to merge or ask them to name any decision to change (§8.4.4), and end the turn. If a change is requested, start a fresh `np-planner` with the author's words on the model chosen per §3. On the author's word that it merged (or to check, when it has merged), note the branch's pushed SHA, run `git fetch origin main` and `git checkout -B <branch> origin/main`, and start implement with a prompt ending `The branch restarted from origin/main; its first hand-back lands with lease <the noted sha>.`
  - **implement**: At a checkpoint or a join, start a fresh `np-builder` with its hand-off note and `Start at item <k>.`; at the final `DONE`, start `np-shipper` to begin the ship stage.
  - **ship**: Print its report and end the turn. On the author's word that the PR merged or another instruction, start a fresh `np-shipper` with the initial prompt and the author's words unchanged; `np-ship/wp.md` §0 sends a merged PR to `merged.md`, which reports the tag.

## 5. The rules

- Run only one helper at a time, except for the two concurrent workers of a `LANES` hand-back.
- Always pass `run_in_background: false` to `Agent`, even though the cloud host may run it in the background anyway ([an agent in its own worktree](../../../knowledge/07-software-stack/an-agent-in-its-own-worktree.md)); its worktree keeps this checkout clean either way.
- A helper, worker, or reviewer may still be running when `Agent` returns: end the turn and wait for its hand-back or reply, because a launch notice is not a completion. Meanwhile, if a stop hook asks for a commit or a push, do neither and give a one-line reply explaining that an agent running in this checkout owns it; commits collected from a reply without `land:` (such as the reviewer's) wait for the next land.
- When reviewing a helper's work, read only its hand-backs, its hand-off note, and the plan's ticks.
- Start no helper or agent while a `RUN` runs, nor while a land runs except as *The next builder starts during the land* in §4 says.
