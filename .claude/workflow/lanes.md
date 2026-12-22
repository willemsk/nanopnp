# The lanes of a build

A build may run two groups of its work items concurrently—each in an `np-builder` inside its own worktree—and join them in a fixed order (§8.4.4; RUL-p722-1 to RUL-p722-3). The knowledge note `knowledge/07-software-stack/an-agent-in-its-own-worktree.md` measures what a worktree gives and costs. This file covers the planning side; the build side (*The fan-out* and *The join*) is in `lanes-build.md` beside it, and lane workers read `lane-worker.md`.

## The question

Ask once per plan, before planning begins, alongside the planning model question (RUL-p722-1):

- **`/np-plan wp <n>`:** Ask this in the planning model's `AskUserQuestion` call: "Build in parallel lanes where they pay?", offering "Lanes where they pay (Recommended)" (because the split falls back to serial where it does not pay) and "Serial". Under `/np-carry`, the main session asks as `np-carry/planner.md` specifies; a helper asks neither question.
- **`/np-chore`:** Ask this question before making the change, and only when the change touches `src/` or `tests/`; every other chore runs serially and does not ask it. Where the change also has more than one separable part, ask it in one call with the question in `stack.md` beside this file.

Choosing "Serial" ends the matter: draft no split, and set the plan's `Lanes` row to "serial, by the author".

## Can it be split

Split a build into lanes only when every condition below holds:

1. **Two lanes at most (RUL-p722-3):** Items before the first lane item and items after the join run serially.
2. **Disjoint files:** No file is written by both lanes. The plan, the stream's position page, the hand-off note, `changelog.d/`, `knowledge/log.d/`, `pyproject.toml`, and `uv.lock` belong exclusively to the join. Any shared record—such as the traceability matrix, a register, or a specification clause—is assigned to one lane and named in the split.
3. **No lane reads the other:** No import, call, fixture, or test in one lane depends on anything added or changed by the other lane. Any seam that both lanes need—such as a type, an interface, or a registry entry—must be built in a serial item before the first lane item.
4. **Checks inside the lane:** Each lane item's done-criterion names test files that the lane writes or only reads, and those tests run inside its worktree within about 4 minutes. Any criterion that names the land's push gate is checked at the join's land instead.
5. **Nothing for the author mid-lane:** No lane item asks the author a question, hands back a `RUN`, or waits on a screen verdict, because a lane worker can do none of those.

## Does it pay

Estimate each item's agent time from measured comparable packages (§8.3; see their plans' **Measured** lines). Because a commit gate runs no tests and takes only seconds (RUL-p822-1), each lane checks only its own test files (*Can it be split*, point 4):

- **serial** equals the sum over all items.
- **lanes** equals the serial items plus the longer lane, plus about 5 minutes for starting the workers and about 10 minutes for the join.

Split only when `serial − lanes` is at least 30 minutes and at least one-quarter of `serial` (RUL-p722-2). Otherwise, keep the build serial and record both estimates in the plan. A chore estimates from its own pieces and explains in its PR body why it did or did not split.

## What the plan writes

- Add a row in `### Decisions`: `D<k>. Lanes | serial, or lanes A (items k to l) and B (items m to n), joined A then B | the two estimates in minutes, and which point of "Can it be split" fails where serial; ruled by the author (RUL-p722-1) and decided by the plan`.
- Set each lane item's executor to `**Executor:** np-builder, lane A` (or `lane B`). Because a lane worker uses the build's own agent and model, an item that `np-plan/write.md` keeps on `main` may go in a lane. After the last lane item, add a join item: `- [ ] <j>. Join lanes A and B (D<k>); done when both lanes' commits are on the branch and it lands. **Executor:** main`.
- Add a table in `### Implementation details` listing each lane, its items, the files it writes, and its test files.
