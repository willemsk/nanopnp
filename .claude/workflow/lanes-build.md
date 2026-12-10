# The fan-out and the join of a build's lanes

A build whose plan splits its items into two lanes (`lanes.md` beside this file; RUL-p722-1 to
RUL-p722-3) fans them out to two `np-builder` workers here and joins their commits. A lane worker
reads `lane-worker.md` alone. The knowledge note
`knowledge/07-software-stack/an-agent-in-its-own-worktree.md` measures what a worktree gives and costs.

## The fan-out

When the first unticked item is a lane item, the join item is unticked, the tree is clean, and no
lanes' replies are in hand. A session holding them, in its prompt or hand-off note, goes to *The
join*.

1. A fan-out cut short leaves a worktree under `.claude/worktrees/` (`git worktree list`) on a
   `worktree-agent-*` branch. It is this package's where its commits not on `HEAD` end
   `(WP<n> item <k>)` for its lane items (a chore's bear its pieces' subjects), or where it has none
   and sits at `HEAD`, its fan-out's base. Cherry-pick such a branch's commits that `git cherry HEAD
   <branch>` marks `+`, in the plan's order, so that a lane a cut-short join already picked is not
   picked again,
   remove it as *The join*'s step 4 does, and give the workers only the lane items no branch held: a
   lane whose items all came back starts no worker, and where none is left go to *The join*'s step 3.
   Your own worktree, `git rev-parse --show-toplevel`, under `/np-carry` (RUL-p817-2), is none of
   them, though it sits at `HEAD`. Leave any other worktree, and tell the author of it. Then note the base, `git rev-parse HEAD`,
   after the last commit before the fan-out (under `/np-carry`, the hand-off note's): each worker
   builds on it.
2. Start one `np-builder` per lane, both in one message, in the foreground (`run_in_background:
   false`), each with `isolation: "worktree"` and the prompt:

   ```text
   Build lane <L> of WP<n> (or: of the chore on branch <branch>) as a lane worker. Read
   .claude/workflow/lane-worker.md, then the plan <path>, items <k> to <l>, and build
   them. The base is <sha>.
   ```

   An agent may start in the background anyway (the knowledge note). Then wait for both
   workers' completion notices, ending the turn between them, and touch neither the tree nor the
   branch until both replies are in: the join never starts on one. Answer a stop hook that asks
   meanwhile for a commit or a push by ending the turn again. A worker that ends with
   neither a `LANE` nor a `NO WORKTREE` reply was cut short: once both have ended, run this fan-out
   again from step 1.

   A chore's prompt names, in place of the plan's items, the lane's pieces in order, the files each
   writes and the test files that check it; its PR body records the split.
3. Under `/np-carry`, the `np-builder` that reaches the fan-out hands back `LANES` with the two
   prompts (`handbacks.md`, `LANES`), its note's **Next** being the join; the main session runs
   step 2 and a fresh `np-builder` joins, given both replies unchanged. A helper resuming from that note without
   the replies, or with one that is neither `LANE` nor `NO WORKTREE`, runs this fan-out again from
   step 1.

Where `Agent` cannot start a worktree, or a worker replies `NO WORKTREE`, the lane items are built
serially, lane A then B, and the join item only ticks.

## The join

In the package's checkout, by the `/np-implement` or `/np-chore` session, or under `/np-carry` a
fresh `np-builder` in its own worktree (RUL-p817-2), from which the main session takes the join:

1. For each lane with a commit, in the plan's order: `git cherry-pick <base>..<its branch>`. A
   conflict means the split missed a shared file: resolve it by hand and name the files in the join's
   commit body, or a chore's PR body, for the review to read.
2. Run the lanes' test files together once, where they take under about 4 minutes; the land's push
   gate runs the rest on the joined tree, and CI the `ci` tests.
3. Tick each joined lane item and the join item in one commit, `docs: join lanes A and B (WP<n> item
   <j>)`, with the records from the workers' replies. An item a worker stopped on stays unticked and
   is built serially after the join, as `main`; a chore ticks nothing and makes such a piece itself
   after the join.
4. Remove each lane's worktree and its branch, never your own: `git worktree remove --force --force
   <path>`, `git branch -D <branch>`. An agent's changed worktree is locked: one `--force` is refused.
5. Land (the core's *Gate and push*); a `/np-carry` helper hands back `DONE` with `land: yes`.

The PR's **Measured** names the lanes and their two estimates beside the measured build, so later
estimates rest on measured lanes.
