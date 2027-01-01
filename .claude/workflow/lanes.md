# The lanes of a build

A build may run two groups of its work items at once, each in an `np-builder` in its own worktree, and join them in a fixed order (§8.4.4; RUL-p722-1 to RUL-p722-3). A planner or a chore reads down to *What the plan writes*; a build whose plan has lanes reads *The fan-out* and *The join*; a lane worker reads `lane-worker.md` instead of this file. The knowledge note `knowledge/07-software-stack/an-agent-in-its-own-worktree.md` measures what a worktree gives and costs.

## The question

Ask once per plan, before planning, in the same `AskUserQuestion` call as the planning model (RUL-p722-1): "Build in parallel lanes where they pay?", with "Lanes where they pay (Recommended)", because the split falls back to serial where it does not pay, and "Serial". Under `/np-carry` the main session asks, and a helper does not. `/np-chore` asks before making the change, and only when it touches `src/` or `tests/`, in one call with the question of `stack.md` where that applies too.

"Serial" ends the matter: draft no split, and set the plan's `Lanes` row to "serial, by the author".

## Can it be split

Split a build only when every condition holds:

1. **Two lanes at most (RUL-p722-3):** Items before the first lane item and after the join run serially.
2. **Disjoint files:** No file is written by both lanes. The plan, the stream's position page, the hand-off note, `changelog.d/`, `knowledge/log.d/`, `pyproject.toml`, and `uv.lock` belong to the join. A shared record, such as the traceability matrix, a register, or a specification clause, is assigned to one lane and named in the split.
3. **No lane reads the other:** No import, call, fixture, or test in one lane depends on anything the other adds or changes. Build a seam that both need, such as a type, an interface, or a registry entry, in a serial item before the first lane item.
4. **Checks inside the lane:** Each lane item's done-criterion names test files that the lane writes or only reads, and they run in its worktree within about 4 minutes. A criterion that names the land's push gate is checked at the join's land.
5. **Nothing for the author mid-lane:** No lane item asks the author, hands back a `RUN`, or waits on a screen verdict.

## Does it pay

Estimate each item's agent time from measured comparable packages (§8.3; their plans' **Measured** lines). A commit gate runs no tests and takes seconds (RUL-p822-1).

- **serial** is the sum over all items.
- **lanes** is the serial items plus the longer lane, plus about 5 minutes for starting the workers and about 10 minutes for the join.

Split only when `serial − lanes` is at least 30 minutes and at least one-quarter of `serial` (RUL-p722-2). Otherwise keep the build serial, and record both estimates in the plan. A chore estimates from its own pieces and says in its PR body why it did or did not split.

## What the plan writes

- Add a row in `### Decisions`: `D<k>. Lanes | serial, or lanes A (items k to l) and B (items m to n), joined A then B | the two estimates in minutes, and which point of "Can it be split" fails where serial; ruled by the author (RUL-p722-1) and decided by the plan`.
- Set each lane item's executor to `**Executor:** np-builder, lane A` (or `lane B`). A lane worker is the build's own agent, on the model that the plan's `Builders` row names for its lane (*Models by scope* in `core.md`), so an item that would otherwise stay on `main` may go in a lane. After the last lane item, add the join: `- [ ] <j>. Join lanes A and B (D<k>); done when both lanes' commits are on the branch and it lands. **Executor:** main`.
- Add a table in `### Implementation details` with each lane, its items, the files it writes, and its test files.

## The fan-out

Start it when the first unticked item is a lane item, the join item is unticked, the working tree is clean, and no lane replies are in your prompt or hand-off note. If both replies are there, each a `LANE` or a `NO WORKTREE`, go to *The join*.

1. **Recover an interrupted fan-out, then record the base.** Such a fan-out leaves a worktree under `.claude/worktrees/` (`git worktree list`) on a `worktree-agent-*` branch. It is this package's if its commits not on `HEAD` end with `(WP<n> item <k>)` for this package's lane items (or bear a chore's piece subjects), or if it has no new commits and sits at `HEAD`. Cherry-pick, in plan order, the commits that `git cherry HEAD <branch>` marks with `+`, and remove that worktree (*The join*, step 4). Start workers only for lane items that no branch held; if none remain, go to *The join*, step 3. Your own worktree under `/np-carry` (`git rev-parse --show-toplevel`, RUL-p817-2) is not a leftover, even at `HEAD`. Leave any unrelated worktree alone and tell the author about it. Then record the base, `git rev-parse HEAD`, or under `/np-carry` the hand-off note's base.
2. **Start one `np-builder` per lane** in a single message in the foreground (`run_in_background: false`), each with `isolation: "worktree"`, `model: "sonnet"` and `effort: "high"` where the `Builders` row puts its lane on Sonnet, and this prompt:

   ```text
   Build lane <L> of WP<n> (or: of the chore on branch <branch>) as a lane worker. Read
   .claude/workflow/lane-worker.md, then the plan <path>, items <k> to <l>, and build
   them. The base is <sha>.
   ```

   If an agent runs in the background anyway, end the turn until both workers have finished, and touch neither the tree nor the branch before then. If a stop hook asks meanwhile for a commit or a push, end the turn again. A worker that finishes without a `LANE` or `NO WORKTREE` reply was cut short: once both have finished, restart from step 1.

   For a chore, put the lane's pieces in order, the files each writes, and the test files that check it in place of the plan items, and record the split in the PR body.
3. **Under `/np-carry`, hand back `LANES`** with both prompts, and set the note's **Next** to the join. The main session runs step 2 and gives both replies to a fresh `np-builder` for the join. A helper that resumes from that note without both replies, or with a reply that is neither `LANE` nor `NO WORKTREE`, restarts from step 1.

If `Agent` cannot start a worktree, or a worker replies `NO WORKTREE`, build the lane items serially, lane A then lane B, and use the join item only to tick completion.

## The join

Join in the package's checkout, or under `/np-carry` in a fresh `np-builder`'s own worktree (RUL-p817-2):

1. **Take the commits.** For each lane that has commits, run `git cherry-pick <base>..<its branch>` in plan order. A conflict means that the split missed a shared file: resolve it by hand and name the files in the join's commit body (or a chore's PR body) for the review to read.
2. **Test.** Run the lanes' own test files together once if they finish within about 4 minutes. The land's push gate runs the rest on the joined tree, and CI runs the `ci` tests and the browser suite (RUL-p975-1).
3. **Tick and commit.** Tick every joined lane item and the join item in one commit, `docs: join lanes A and B (WP<n> item <j>)`, with the records from the workers' replies. Leave any item a worker stopped on unticked and build it serially as `main` afterwards. A chore ticks nothing and builds the unfinished piece itself.
4. **Remove the lanes' worktrees**, never your own, with `git worktree remove --force --force <path>` and `git branch -D <branch>`; a modified agent worktree is locked, and a single `--force` is refused.
5. **Land** (`core.md`, *Gate and push*).

In the PR's **Measured** section, give the lanes and their two estimates beside the measured build time.
