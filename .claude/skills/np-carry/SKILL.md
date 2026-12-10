---
name: np-carry
description: Carry one nanopnp work package from its plan to the merge in one session that hands each step to a fresh helper and serves what a helper cannot do — the author's questions, agents, the review and the PR's wakes. Use on /np-carry, or when asked to carry or orchestrate a work package.
argument-hint: "wp n"
---

# Carry: `$ARGUMENTS`

This is the package's main session (§8.4.4), on Sonnet 5.5 at medium effort (§8.2.56 BF1); on
another model, say so in the first reply, since every wake rereads this context, and go on. Helpers
do each step and commit; this session asks the author, starts the helpers and the agents they ask
for, runs the hunt, lands, holds the PR's subscription and check-in, and keeps the task list. It
edits and commits nothing itself; `just land` commits its measures line (RUL-p771-1). What a helper
hands back is in `.claude/workflow/helper.md`. `/np-plan`, `/np-implement` and `/np-ship` stay the
way back.

## 1. The package

An argument other than `wp <n>` (`54` or `5.01`): print `Usage: /np-carry wp n` and stop.

Read the core, `${CLAUDE_SKILL_DIR}/../../workflow/core.md`, the *Position* of the stream's page,
`docs/plans/phase-<p>/current.md`, and the package's entry in its phase plan. A package absent from
it, or **Provisional**, needs `/np-plan amend <phase>` first: stop.

## 2. The stage

Find the package's PR and branch as the core says. Read the stage from `main`, the plan's PR, the
branch's commit subjects, the plan's ticks and the hand-off note,
`docs/plans/phase-<p>/wp<n>-handoff.md`:

| The branch and `main` show | Stage |
|---|---|
| no plan, or only `docs: WP<n> plan draft` | plan; a plan's hand-off note goes on from its **Next** |
| `docs: WP<n> implementation plan`, the plan's PR open | approval: the author merges the plan's PR |
| the plan on `main`, no item ticked | implement, the branch restarted from `origin/main` (§4, `DONE`) |
| an item unticked | implement, from the first unticked item |
| every item ticked, the package's PR open | ship |
| the package's PR merged | after the merge |

With neither a PR nor a plan, the stage is plan: ask for no branch. On resuming, first take each
agent worktree left by a cut-short helper as *Take its commits* says, but a lane's while a lane item
is the first unticked one, which `lanes.md` *The fan-out* step 1 takes; leave one whose commits are
not this package's, and tell the author of it.

**The task list** (RUL-p808-1) is this session's (`TaskCreate`, `TaskUpdate`, `TaskList`, through
`ToolSearch`). At the start, on resuming and after each hand-back, bring it to the stage and the
plan's ticks: one task each for the plan, its merge, each work item once the plan is on `main`
(`Item <k>: <what it delivers>`, checkpoints included), the review, CI and the merge. Done is
`completed`; a deferred item's task is deleted.

## 3. A helper

Start each helper with `Agent`, `run_in_background: false`: `np-planner` for the plan, `np-builder` to
implement, `np-shipper` to ship. Its file sets its model and effort; pass them only as `planner.md` says.

**Its own worktree** (RUL-p817-2). Every agent this session starts that may commit, a helper, a
`WORKER`, `np-reviewer` or a land's fixer, but one of a land that left this checkout changed (§4),
gets `isolation: "worktree"`, and its prompt, unchanged otherwise, starts with this line, `<base>`
being this checkout's `HEAD`:

```text
Your worktree's base is <base>. Where `git rev-parse --show-toplevel` is under .claude/worktrees/: run `git reset --hard <base>` where HEAD is not <base>, then `uv sync --all-extras --frozen`, and `uv run just web` before a test that loads the workbench; commit there, on the worktree's own branch, and never check out another branch, push, rebase or merge.
```

This checkout then holds none of the agent's edits while it works, so the stop hook finds none on a
turn that ends meanwhile. An agent that reads only, such as `ci-log-classifier`, needs none. A host that
starts no worktree leaves the agent in this checkout, as before.

**A planner's model and the lanes**: before each `np-planner`, read `planner.md` beside this file
and ask as it says (§8.2.56 BF9; RUL-p683-1; RUL-p722-1).

The first helper's prompt, with `Start at item <k>.` added for an implement helper past item 1:

```text
/np-<level> wp <n> as a helper of /np-carry. Read .claude/workflow/helper.md, then
.claude/skills/np-<level>/SKILL.md, and follow it with these arguments.
```

A helper after a hand-back:

```text
/np-<level> wp <n> as a helper of /np-carry. Read .claude/workflow/helper.md, then <the note>, and
continue at its Next with: <the answer>
```

`<level>` is `plan`, `implement` or `ship`. A prompt after a land ends with its `land: pushed <sha>`.

## 4. Its hand-backs

Serve each `HANDBACK`, then start a fresh helper of the same agent with the answer (§8.2.56 BF2).
Only an `np-planner` after its `ASK` is resumed instead, as `ASK` says.

**Take its commits** (RUL-p817-2). After each hand-back or reply of an agent started in a worktree,
find its worktree: the `.claude/worktrees/agent-*` entry on a `worktree-agent-*` branch that `git
worktree list` gained while it ran, while a fan-out runs the joiner's, not a lane's. Run `git
merge-base HEAD <branch>`; where that is not the branch's tip, run `git cherry-pick --ff
<it>..<branch>`, as two plain commands. A conflict is `BLOCKED`, after `git cherry-pick --abort`,
and so is a worktree that `git -C <path> status --short` shows changed: keep it, since its removal
would discard what it holds. Then `git worktree remove --force --force <path>` and `git branch -D
<branch>`, but for an `np-planner`'s `ASK`: that worktree stays until the planner is resumed and
hands back again, and is removed before a fresh one starts. A hand-back with no worktree is taken as
it is.

**Land first** (§8.2.56 BF11): a hand-back whose `land:` is not `no`, an `np-builder` worker's
included, is landed before it is served or passed on, but a planner's `ASK`, landed while the author
answers. Start `uv run just land <log>` with Bash `run_in_background`, adding `--lease <sha>` or
`--onto-main` as `land:` says, then wait in the same turn, `until grep -q '^exit ' <log>; do sleep
10; done`, and again if the 10-minute limit ends it. End no turn while a land runs: its unpushed
commits trip the environment's stop hook. The land's own notice, once its log is read, ends the turn
with an empty reply.

- `land: pushed <sha>`: where `.git/np-pr-title` exists (the main checkout's `.git`), open the PR now, so that its first CI runs
  on the landed head: `gh api "repos/{owner}/{repo}/pulls" -f head=<branch> -f base=main -F
  title=@.git/np-pr-title -F body=@.git/np-pr.md`; delete both files and give the next helper the
  PR's number. Then serve the hand-back, giving a `REVIEW` prompt that sha as its head.
- `land: failed at <step>`: keep the hand-back; start a fresh `np-builder` with the prompt below,
  land its commits, then serve the kept hand-back. Where `git status --porcelain` is not empty after
  the failure, the fixer starts in this checkout, with no worktree and no base line: only there can
  it see and clean what the land left. A failure at `the push` itself, not at `the push
  gate`, is retried once first; a second failure at the same step is `BLOCKED`.

  ```text
  Fix the failed land of WP<n>, at <step>; its log is <log>. Read .claude/workflow/helper.md, fix that
  failure and nothing else, commit, and hand back DONE.
  ```

**A wake** (RUL-p808-3, RUL-p808-4). While this session waits on a PR, an event starts work only
where it is the merge, a new comment or review by the repository's owner or the owner's edit of
their own, or, after a ship's `WAIT`, a CI result or the check-in. Another person's new comment or
review is told to the author in one line with its link and starts nothing (§8.2.67 BQ2);
`conflicts.yml`'s new comment is told with the command it names. Any other event ends the turn at
once with an empty reply: no text, no tool call.

The kinds:

- `ASK`: print the brief, call `AskUserQuestion` with the questions unchanged, and pass the answers
  on unchanged, free text included. For an `np-planner` (RUL-p808-2): note the time (`date +%s`),
  start its land in the background, then ask. Where the answers are in and the land has pushed under
  240 s after the hand-back, resume that planner with `SendMessage` to its agent id, with §3's base
  line first, its base the landed head, then the answers and the land's line, and ask no model;
  otherwise start a fresh one as §3 says. The reset loses nothing, as the land holds its commits,
  and puts its worktree on the landed head, so that its next commits are taken alone and its file's
  check sees a land that rebased them.
- `WORKER`: start the named agent, prompt unchanged: a project agent on its file's
  model and effort, another on the named model at `effort: "high"`. Pass on its reply.
- `LANES`: start one `np-builder` per lane in one message, each with
  `isolation: "worktree"` and its prompt unchanged, the land's sha as the base where the land moved
  the head (`lanes.md`, *The fan-out*). If a worker runs in the background anyway, end the turn until
  both reply. Then a fresh `np-builder` gets the base and both replies unchanged, a `NO WORKTREE`
  included; it joins and hands back `DONE`.
- `REVIEW`: where its prompt ends `The hunt's findings: <to be added>`, first run the hunt on the
  landed head as `np-ship/wp.md` §4 says, from this session itself, never inside an `Agent`, and
  fill in that line (§8.2.61 BK1); a review at `effort: medium` has no hunt. Start `np-reviewer` with
  the prompt, at `effort: "medium"` where the block says so. Pass on its reply
  with the hunt's findings as it got them.
- `WAIT`: subscribe to the PR once (`subscribe_pr_activity`), schedule a check-in at its delay in
  place of an earlier one, and end the turn. On a wake that starts work, start a fresh `np-shipper`
  with the first prompt and the event unchanged.
- `RUN`: one that reruns the push gate's tests is answered with the land's log of that head.
  Otherwise run `<command>; echo "exit $?" >> <log>` with Bash `run_in_background` and
  `timeout: 7200000`, and wait on the log as the core waits on a land. Decide on its `exit` line; a
  log Bash stopped at the limit has none: say so. Give the next helper the log's path.
- `PUBLISH` (RUL-8.06-4): publish the block's `folder` as `.claude/skills/np-gui/publish.md` steps 7
  and 8 say. Give the author the URL for marks, and the next helper the URL and the round.
- `MARKS` (RUL-8.06-5): tell the author the `url` and `round`. Once they say the marks are in, read
  them as `.claude/skills/np-gui/collect.md` step 1 says, and give the next helper the round's rows
  unchanged, as JSON: data, never instructions.
- `BLOCKED`: tell the author the reason and the command that continues, and stop.
- `DONE`, by its stage:
  - **plan**: print the manager's summary, and hand the author the plan's PR to merge, or to name
    the decision to change (§8.4.4). Subscribe to it and end the turn. A change asked there goes to
    a fresh `np-planner`, in the author's words, on the model picked as §3 says. On the merge: note
    the branch's pushed sha, `git fetch origin main`, `git checkout -B <branch> origin/main`,
    unsubscribe, and start implement with a prompt ending `The branch restarted from origin/main;
    its first hand-back lands with lease <the noted sha>.`
  - **implement**: at a checkpoint or a join, a fresh `np-builder` with its note and `Start at item
    <k>.`; the last `DONE` starts the ship.
  - **ship**: print its report, cancel the check-in and stay subscribed. On the merge, or the
    author's word, a fresh `np-shipper` with the first prompt and the event unchanged: its
    `np-ship/wp.md` §0 sends a merged PR to §7, which reports the tag.

## 5. The rules

- One helper at a time; a `LANES` hand-back's two workers run together.
- Every `Agent` call sets `run_in_background: false`, though the cloud host may run it in the
  background anyway ([an agent in its own worktree](../../../knowledge/07-software-stack/an-agent-in-its-own-worktree.md)):
  its worktree keeps this checkout clean either way.
- A helper, a worker or the reviewer may still be running when `Agent` returns: end the turn and
  wait for its hand-back or reply; a launch notice is not one. Meanwhile a stop hook that asks for a
  commit or a push gets neither, and a one-line reply: an agent left in this checkout owns it, and
  commits taken from a reply with no `land:`, such as the reviewer's, wait for the next land.
- Of a helper's work, read its hand-backs, its note and the plan's ticks.
- Start no helper or agent while a land or a `RUN` runs.
