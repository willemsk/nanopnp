# The lanes of a build

A build may run two groups of its work items at once, each in an `np-builder` in its own worktree,
and join them in a set order (§8.4.4; RUL-p722-1 to RUL-p722-3). The knowledge note
`knowledge/07-software-stack/an-agent-in-its-own-worktree.md` measures what a worktree gives and costs.

## The question

Asked once per plan, before planning, beside the planning model (RUL-p722-1):

- **`/np-plan wp <n>`** asks it in the planning model's `AskUserQuestion` call: "Build in parallel
  lanes where they pay?", with "Lanes where they pay (Recommended)", since the split falls back to
  serial where it does not pay, and "Serial". Under `/np-carry` the main session asks, as
  `np-carry/planner.md` says; a helper asks neither.
- **`/np-chore`** asks it alone, before the change, only where the change touches `src/` or
  `tests/`; any other chore is serial and asks nothing.

"Serial" ends it: no split is drafted, and the plan's `Lanes` row says "serial, by the author".

## Can it be split

Only where every point holds:

1. **Two lanes at most** (RUL-p722-3). Items before the first lane item and after the join run
   serially.
2. **Disjoint files.** No file is written by both lanes. The plan, the stream's page, the hand-off
   note, `changelog.d/`, `knowledge/log.d/`, `pyproject.toml` and `uv.lock` are the join's alone. A
   shared record, such as the traceability matrix, a register or a clause, is one lane's, named in
   the split.
3. **No lane reads the other.** No import, call, fixture or test of one lane uses what the other adds
   or changes. A seam both need, a type, an interface or a registry entry, is a serial item before the
   first lane item.
4. **Checks inside the lane.** Each lane item's done-criterion names test files the lane writes or
   only reads, and runs in its worktree within about 4 minutes. A criterion naming the land's push
   gate is checked at the join's land.
5. **Nothing for the author mid-lane.** No lane item asks the author, hands back a `RUN`, or waits on
   a screen's verdict: a worker can do none of them.

## Does it pay

Estimate each item's agent time from measured comparable packages (§8.3; their plans' **Measured**
lines); a commit gate takes seconds, since it runs no test (RUL-p822-1), and each lane checks its
own test files (*Can it be split*, point 4):

- **serial** = the sum over the items;
- **lanes** = the serial items + the longer lane + about 5 minutes for the workers' start + about 10
  for the join.

Split only where serial − lanes is at least 30 minutes and at least a quarter of serial
(RUL-p722-2). Otherwise the build is serial, and the plan gives both estimates. A chore estimates
from its own pieces, and its PR body says why it split or not.

## What the plan writes

- A row of `### Decisions`: `D<k>. Lanes | serial, or lanes A (items k to l) and B (items m to n),
  joined A then B | the two estimates in minutes, and which point of "Can it be split" fails where
  serial; ruled by the author (RUL-p722-1) and decided by the plan`.
- Each lane item's executor: `**Executor:** np-builder, lane A`. A lane worker is the build's own
  agent and model, so an item `np-plan/wp.md` keeps `main` may go in a lane. After the last lane
  item, a join item: `- [ ] <j>. Join lanes A and B (D<k>); done when both lanes' commits are on
  the branch and it lands. **Executor:** main`.
- In `### Implementation details`, a table: lane, items, the files it writes, its test files.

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
   .claude/workflow/lanes.md, *A lane worker*, then the plan <path>, items <k> to <l>, and build
   them. The base is <sha>.
   ```

   An agent may start in the background anyway (the knowledge note). Then wait for both
   workers' completion notices, ending the turn between them, and touch neither the tree nor the
   branch until both replies are in: the join never starts on one. Answer a stop hook that asks
   meanwhile for an item, a commit or a push by ending the turn again. A worker that ends with
   neither a `LANE` nor a `NO WORKTREE` reply was cut short: once both have ended, run this fan-out
   again from step 1.

   A chore's prompt names, in place of the plan's items, the lane's pieces in order, the files each
   writes and the test files that check it; its PR body records the split.
3. Under `/np-carry`, the `np-builder` that reaches the fan-out hands back `LANES` with the two
   prompts (`helper.md`), its note's **Next** being the join; the main session runs step 2 and a
   fresh `np-builder` joins, given both replies unchanged. A helper resuming from that note without
   the replies, or with one that is neither `LANE` nor `NO WORKTREE`, runs this fan-out again from
   step 1.

Where `Agent` cannot start a worktree, or a worker replies `NO WORKTREE`, the lane items are built
serially, lane A then B, and the join item only ticks.

## A lane worker

You build one lane in your own worktree; read neither `helper.md` nor a skill's `SKILL.md`. Follow
`np-implement/wp.md`'s *How the work lands*, but:

- First check the worktree is your own: `git rev-parse --show-toplevel` is under
  `.claude/worktrees/agent-` and `git branch --show-current` starts `worktree-agent-` (a session's
  own worktree also has `.claude/worktrees/` and `worktree-`). If not, change nothing and reply
  `NO WORKTREE` alone: the checkout is the package's, shared with the other lane.
- Where `git rev-parse HEAD` is not your prompt's base, run `git reset --hard <base>`: nothing of
  yours is there yet, and the join takes `<base>..<your branch>`.
- Run `uv sync --all-extras --frozen` next: a fresh worktree's `.venv` lacks the extras the commit
  gate needs.
- Read the plan's *Implementation details* for your items and its lanes' table, and each clause an
  item cites as the item starts (`uv run .claude/scripts/clause.py <ID>`).
- Write only your lane's files. Tick nothing, update no task, and edit neither the plan, the stream's
  page nor any file the split gives the join: a record an item makes there, a log or changelog note
  or an Outcome, goes in your reply.
- One commit per item under the commit hook, its subject ending `(WP<n> item <k>)`; a chore's takes a
  conventional subject. Never push, land, rebase or merge. Use plain git commands: the worktree's
  guard refuses a compound one.
- An item that needs a file outside your lane, or a choice the plan does not make: commit what
  passes, and stop.
- Reply with `LANE <L>`, your branch, your worktree's path, each commit's short sha and subject, the
  checks you ran, the records for the join, and any item you stopped on and why. Nothing else.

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
