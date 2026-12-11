# Implement a work package

`/np-implement [wp <n>]` runs between `/np-plan wp <n>` and `/np-ship`. It executes the plan under
`docs/plans/`, records what the execution taught, and opens the PR. It never chains into
`/np-ship` (`finish.md`, *Finishing*).

## Load the brief

1. Find the package's PR and branch (`.claude/workflow/package.md`). Then read the WP's plan whole.
   - Its decisions are binding, subject to the specification. If a decision is wrong, correct it in the
     brief and in the specification.
   - Its `### Grounding` is what the code held when the plan was written. If a fact is no longer true,
     correct it in the plan, in the commit of the item that found it. If the correction changes a
     decision, the decision is wrong: correct it as above.
2. Read `knowledge/index.md`, then the sections of the files that the package touches.
3. Read a clause or an Appendix A row that the plan cites when the item that cites it starts, not
   before (`uv run .claude/scripts/clause.py <ID>`).

**The task list** is the one the app shows: Claude Code's `TaskCreate`, `TaskUpdate` and `TaskList`,
loaded with `ToolSearch` where they are deferred.

1. Call `TaskList`. If the list does not match the plan, delete the stale tasks and create one task per
   work item, checkpoints included, with the subject `Item <k>: <what it delivers>`. A ticked item is
   `completed`, the rest `pending`.
2. Do this at the start, after each compaction and in a fresh session: the plan's ticks, not the
   session's memory, say what is done. The session-start hook reminds you after a compaction.
3. Start at the first unticked item.

Under `/np-carry` the main session keeps this list (RUL-p808-1): a helper skips this list's steps 1
and 2, sets its own items' tasks `in_progress` and `completed` as *How the work lands* says, deletes
no task, a deferred item's included, and adds a task only for a step of its stretch.

**`finish.md`**, beside this file, holds the compaction checkpoint, *Keeping the record straight* and
*Finishing*. Read it when each checkpoint comes, or when the last item is done, and not before then.

**Sub-agent items** (§8.2.16 R6, R11). An item whose **Executor** names a sub-agent goes to a new agent
of that type and model, as `sub-agent.md` beside this file says. Items marked `main` stay in this
session.

**Lane items** (RUL-p722-1). An item whose executor names a lane is built in its lane's worktree, at
once with the other lane's, and joined: where the first unticked item is a lane item and the join
item is unticked, read `.claude/workflow/lanes-build.md` and follow its *The fan-out*, or, where the lanes'
replies are in your prompt or your hand-off note, its *The join*. A helper of `/np-carry` hands back
`LANES` at the fan-out. A lane item left unticked after the join is
built here, serially.

## How the work lands

**One commit per work item.** An item is done when the tests of its done-criterion pass; where it
names the land's push gate, when the test files the item touches pass, with any `ci` test file its code
reaches, which the land leaves to CI (RUL-p822-2), a browser test under `NANOPNP_REQUIRE_BROWSER=1`
so that it cannot pass by skipping, and the land runs the rest. Use a
conventional prefix, end the subject with `(WP<n> item <k>)`, and put the requirement identifier in
the body. Tick the item `[x]` in its own commit: a tick names no commit, so a rebase moves none
(§8.4.4). A checkpoint ticks itself. A later
session then resumes from the first unticked item. Set an item's task `in_progress` when you start it
and `completed` when its commit lands; a deferred item's task is `deleted`, its reason in the plan. The gate hook runs lint, format, the records'
check and types and no test (RUL-p822-1): run the item's test files yourself (`uv run pytest <files>`)
before its commit. The hook refuses a failing commit and remembers a pass, so you can split a gated
tree into several commits. Run `tests/tier1/test_gui_screens.py`, `test_gui_molecular.py`,
`test_gui_frame.py` and `test_gui_continuum.py` spread over the workers, as `CLAUDE.md`'s parallel
row says but with `--dist load`: CI's `--dist loadfile` holds a whole file on one worker, so
`test_gui_screens.py` took 493 s under it on the 4-core host and 176 s spread
(`docs/project/carry-time.md`). Another browser file keeps `loadfile`: `test_gui_views_map.py`'s
fixture reads a file an earlier test of it writes. Where this file or
`finish.md` says to gate and push, a session run directly lands as the core says; a helper of
`/np-carry` commits and hands back with `land: yes`, and the main session lands (§8.2.56 BF11).

**A screen or a message.** An item that changes a screen (`src/nanopnp/gui/`, the front end,
`docs/design/`), or writes a string a user reads, first reads `screens.md` beside this file, and
follows it before its commit.

Write the tests of an item with the item, from the plan's *Verification* rows. The plan commits no
tests. Each test is in the test scope and is named as `.claude/rules/tests.md` says (§8.2.13 N1).

- Write first the analytic test that localises an error to one term.
- If a tolerance can pass for the wrong reason, or two routes can share a mistake, assert against a
  third route.

An open item, a durable finding and an Outcome annotation go where the core's *Records* table says,
in the commit of the item that made them.

## Measurements are deliverables

Run the measurements the plan asks for: timings, convergence rates, minimum damping, route-agreement
figures, memory at the reference mesh size. Record each number with its mesh, configuration and
stabilisation mode, where the plan asks. A helper hands back `RUN` for one that takes over about 4
minutes (`.claude/workflow/helper.md`).
