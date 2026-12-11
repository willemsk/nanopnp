# Implement a work package

`/np-implement [wp <n>]` runs between `/np-plan wp <n>` and `/np-ship`. It executes the plan under
`docs/plans/`, records what the execution taught, and opens the PR. It chains into `/np-ship` only
when the author sets `NANOPNP_AUTO_SHIP=1` and the session runs on the ship's model (`finish.md`,
*Finishing*).

## Load the brief

1. Find the package's PR and branch (the core). Then read the WP's plan whole.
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

**Sub-agent items** (§8.2.16 R6, R11). If an item's **Executor** names a sub-agent, give the item to a
new agent of that type and model (Agent tool). Give it:

- the item's text and its done-criterion;
- the plan's *Implementation details* for the item;
- the clauses the item cites;
- this file's *How the work lands*.

Items marked `main` stay in this session.

- The worker edits, runs the item's checks and commits. It replies with the commit and the checks it
  ran, and nothing more. This session ticks the item.
- Before the next item, run the item's check again yourself. If it fails, revert the commit and give
  the item to a new worker once, then to the next model.
- Do not read the worker's files into this session.

**Lane items** (RUL-p722-1). An item whose executor names a lane is built in its lane's worktree, at
once with the other lane's, and joined: where the first unticked item is a lane item and the join
item is unticked, read `.claude/workflow/lanes.md` and follow its *The fan-out*, or, where the lanes'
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
before its commit. It refuses a failing commit and remembers a pass, so you can split a gated tree into
several commits. Where this file or
`finish.md` says to gate and push, a session run directly lands as the core says; a helper of
`/np-carry` commits and hands back with `land: yes`, and the main session lands (§8.2.56 BF11).

An item that changes a screen (`src/nanopnp/gui/`, the front end, `docs/design/`) runs `/np-gui render
<target>` and reads each changed screen before its commit; before it builds the screen it reads the
`impeccable:impeccable` craft floor, where the host has the plugin (`/np-gui`). A page error or a failed check stops the
item.

**A screen or a message.** Before the commit of an item that writes a string a user reads or a screen,
check it against the standing rules (`docs/design/workbench.md`):

- no requirement, ruling or finding identifier or section number in the string; the identifier goes
  to the error's `rule`, a comment at the line or the documentation (WB-80);
- plain words, no Python repr of a list or a mapping, a constraint as a short formula (WB-81);
- a form's row on one line with its unit and reset icon, its words across the panel (WB-82);
- a child row set in under its parent with a guide line (WB-83); a long name in a table on one line,
  whole in its tooltip (WB-84); a key on a plot of two series or more (WB-85); a title on its
  content's left edge (WB-86).

Write the tests of an item with the item, from the plan's *Verification* rows. The plan commits no
tests. Each test is in the test scope and is named as `CLAUDE.md`'s *Testing* says (§8.2.13 N1).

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
