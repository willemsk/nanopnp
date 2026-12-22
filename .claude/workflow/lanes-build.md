# The fan-out and the join of a build's lanes

When a build's plan splits its items into two lanes (`lanes.md` beside this file; RUL-p722-1 to RUL-p722-3), it fans those items out to two `np-builder` workers and joins their commits. A lane worker reads `lane-worker.md` alone. The knowledge note `knowledge/07-software-stack/an-agent-in-its-own-worktree.md` records what a worktree gives and costs.

## The fan-out

Start the fan-out when the first unticked item is a lane item, the join item is unticked, the working tree is clean, and no lane replies are in hand. If the session already holds the lane replies in its prompt or hand-off note, proceed directly to *The join*.

1. **Recover any interrupted fan-out and record the base.** An interrupted fan-out leaves a worktree under `.claude/worktrees/` (`git worktree list`) on a `worktree-agent-*` branch. Such a worktree belongs to this package if its commits not on `HEAD` end with `(WP<n> item <k>)` for this package's lane items (or bear a chore's piece subjects), or if it has no new commits and sits at `HEAD` (the fan-out's base). Cherry-pick any commits from that branch that `git cherry HEAD <branch>` marks with `+`, in plan order, so commits already picked by an interrupted join are not picked again. Remove that worktree as described in *The join* step 4, and assign the workers only the lane items that no branch held: start no worker for a lane whose items all came back, and if no lane items remain, go to *The join* step 3. Your own worktree under `/np-carry` (`git rev-parse --show-toplevel`, RUL-p817-2) is not one of those leftover worktrees even though it sits at `HEAD`; leave any unrelated worktree intact and inform the author about it. Then record the base SHA (`git rev-parse HEAD`) after the last pre-fan-out commit (or use the hand-off note's base under `/np-carry`), because each worker builds on it.
2. **Launch both lane workers.** Start one `np-builder` per lane in a single message in the foreground (`run_in_background: false`), each with `isolation: "worktree"` and this prompt:

   ```text
   Build lane <L> of WP<n> (or: of the chore on branch <branch>) as a lane worker. Read
   .claude/workflow/lane-worker.md, then the plan <path>, items <k> to <l>, and build
   them. The base is <sha>.
   ```

   If an agent runs in the background anyway (see the knowledge note), wait for both workers' completion notices by ending the turn between them, and touch neither the tree nor the branch until both replies arrive—never start the join on a single lane's reply. If a stop hook asks meanwhile for a commit or a push, end the turn again. Any worker that finishes without a `LANE` or `NO WORKTREE` reply was cut short; once both workers have finished, restart this fan-out from step 1.

   For a chore, replace the plan items in the prompt with the lane's pieces in order, the files each piece writes, and the test files that check it; record the split in the chore's PR body.
3. **Under `/np-carry`, hand back `LANES`.** An `np-builder` that reaches the fan-out hands back `LANES` with both prompts (`handbacks.md`, `LANES`), setting its note's **Next** section to the join. The main session runs step 2 and then hands both replies unchanged to a fresh `np-builder` to perform the join. If a helper resumes from that note without the replies, or with a reply that is neither `LANE` nor `NO WORKTREE`, restart this fan-out from step 1.

If `Agent` cannot start a worktree, or if a worker replies `NO WORKTREE`, build the lane items serially (lane A, then lane B) and use the join item only to tick completion.

## The join

Perform the join in the package's checkout during `/np-implement` or `/np-chore`, or under `/np-carry` using a fresh `np-builder` in its own worktree (RUL-p817-2) from which the main session takes the join:

1. **Cherry-pick lane commits.** For each lane that has commits, run `git cherry-pick <base>..<its branch>` in plan order. If a conflict occurs, the split missed a shared file: resolve it manually and name the conflicting files in the join's commit body (or in a chore's PR body) for the review to read.
2. **Run lane tests.** Run the lanes' own test files together once if they finish within about 4 minutes; the land's push gate runs the rest on the joined tree, and CI runs the `ci` tests and the browser suite (RUL-p975-1).
3. **Tick items and commit.** Tick every joined lane item and the join item in a single commit titled `docs: join lanes A and B (WP<n> item <j>)`, including the records from the workers' replies. Leave any item a worker stopped on unticked and build it serially after the join as `main`; for a chore, tick nothing and build any unfinished piece yourself after the join.
4. **Remove lane worktrees.** Remove each lane's worktree and branch—never your own—using `git worktree remove --force --force <path>` and `git branch -D <branch>` (two `--force` flags are required because a modified agent worktree is locked and a single `--force` is refused).
5. **Land.** Land the branch (see `core.md`, *Gate and push*); a `/np-carry` helper hands back `DONE` with `land: yes`.

In the PR's **Measured** section, state the lanes and their two estimates alongside the measured build time so later estimates rest on measured lane data.
