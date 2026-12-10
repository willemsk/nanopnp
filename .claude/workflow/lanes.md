# The lanes of a build

A build may run two groups of its work items at once, each in an `np-builder` in its own worktree,
and join them in a set order (§8.4.4; RUL-p722-1 to RUL-p722-3). The knowledge note
`knowledge/07-software-stack/an-agent-in-its-own-worktree.md` measures what a worktree gives and costs.
This file is the plan's side. The build's, *The fan-out* and *The join*, is `lanes-build.md` beside
it, and a lane worker reads `lane-worker.md`.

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
  agent and model, so an item `np-plan/write.md` keeps `main` may go in a lane. After the last lane
  item, a join item: `- [ ] <j>. Join lanes A and B (D<k>); done when both lanes' commits are on
  the branch and it lands. **Executor:** main`.
- In `### Implementation details`, a table: lane, items, the files it writes, its test files.
