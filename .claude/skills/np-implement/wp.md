# Implement a work package

`/np-implement [wp <n>]` runs between `/np-plan wp <n>` and `/np-ship`. It executes the plan under `docs/plans/`, records what execution taught, and opens the PR. It never chains into `/np-ship` (*Finishing* in `finish.md`).

## Load the brief

1. Locate the package's PR and branch using `.claude/workflow/package.md`, then read the work package's plan in full.
   - Its decisions are binding, subject to the specification; if a decision is wrong, correct it in both the brief and `SPECIFICATION.md`.
   - Its `### Grounding` section records what the codebase held when the plan was written; if a fact is no longer true, update it in the plan within the commit of the item that discovered the change, and if that correction changes a decision, correct the decision as above.
2. Read `knowledge/index.md`, then read the relevant sections of the files that the package touches.
3. Where the plan's `Delivery` row names a stack, read `.claude/workflow/stack.md` and follow it
   beside this file.
4. Read each clause or Appendix A row cited by the plan when the item that cites it starts, not earlier, using `uv run .claude/scripts/clause.py <ID>`.

**The task list** is the list displayed by the app, managed via Claude Code's `TaskCreate`, `TaskUpdate`, and `TaskList` (loaded with `ToolSearch` when deferred):

1. Call `TaskList`. If the task list does not match the plan, delete any stale tasks and create one task per work item (checkpoints included) with the subject `Item <k>: <what it delivers>`, marking ticked items as `completed` and the rest as `pending`.
2. Repeat this at the start, after each compaction, and in a fresh session, because the plan's ticks—not the session's memory—state what is complete (the session-start hook reminds you after a compaction).
3. Start at the first unticked item.

Under `/np-carry`, the main session maintains this task list (RUL-p808-1): a helper skips steps 1 and 2 above, sets its own items' tasks to `in_progress` and `completed` as *How the work lands* says, deletes no tasks (including those for deferred items), and adds tasks only for steps within its own stretch.

**`finish.md`**, beside this file, holds the compaction checkpoint, *Keeping the record straight*, and *Finishing*. Read it when each checkpoint arrives or when the final item is complete, and not before then.

**Sub-agent items** (§8.2.16 R6, R11): Delegate any item whose **Executor** names a sub-agent to a new agent of that type and model by following `sub-agent.md` beside this file. Items marked `main` stay in this session.

**Lane items** (RUL-p722-1): Build any item whose executor names a lane in its lane's worktree concurrently with the other lane, and then join them. Where the first unticked item is a lane item and the join item is unticked, read `.claude/workflow/lanes-build.md` and follow *The fan-out*; if the lanes' replies are already in your prompt or hand-off note, follow *The join* instead. A `/np-carry` helper hands back `LANES` at the fan-out. Any lane item left unticked after the join is built here serially.

## How the work lands

**One commit per work item.** An item is complete when the tests of its done-criterion pass. Where the done-criterion names the land's push gate, the item is complete when the test files it touches pass—together with any `ci` or `tests/gui/` test file its code reaches, which the land leaves to CI (RUL-p822-2, RUL-8.30-4), running any browser test under `NANOPNP_REQUIRE_BROWSER=1` so that it cannot pass by skipping—and the land runs the rest. Use a conventional commit prefix, end the subject with `(WP<n> item <k>)`, and state the requirement identifier in the commit body. Tick the item `[x]` in its own commit so that rebasing moves no ticks, as a tick names no commit (§8.4.4); a checkpoint ticks itself. A later session then resumes from the first unticked item. Set an item's task to `in_progress` when starting it and `completed` when its commit lands; mark a deferred item's task as `deleted` and state the reason in the plan.

Because the gate hook runs lint, formatting, the records check, and types without running tests (RUL-p822-1), run the item's test files yourself (`uv run pytest <files>`) before its commit. The hook refuses a failing commit and remembers a pass so you can split a gated tree into several commits. Run only the browser test files under `tests/gui/` that the item's code reaches, never the whole suite (RUL-p975-1), such as `test_gui_molecular.py` for a change to Molecular's screens, spread across workers as the parallel row of `CLAUDE.md` specifies, using `--dist load` (CI's browser legs use `--dist worksteal`) instead of `--dist loadfile`. Because `--dist loadfile` holds an entire file on one worker, the first shell's single VER-78 file took 493 s under it on the 4-core host compared to 176 s when spread (`docs/project/carry-time.md`). Before a checkpoint's tick or the finish—before handing back `DONE` under `/np-carry`—also run the fast static Tier 1 checks, `uv run pytest tests/tier1/validation/test_error_base.py tests/tier1/architecture/test_layering.py tests/tier1/api/test_public_api.py` (VER-88, VER-61, VER-45). They take under a minute and check every module a stretch may add to, whereas an item's own test files need not include them: WP8.11's land failed at the push gate on VER-88. Wherever this file or `finish.md` says to gate and push, a session run directly lands as `.claude/workflow/core.md` says, whereas a `/np-carry` helper commits and hands back `land: yes` for the main session to land (§8.2.56 BF11).

**A screen or a message.** For an item that changes a screen (`src/nanopnp/gui/`, the front end, or `docs/design/`) or writes a string a user reads, read `screens.md` beside this file first and follow it before committing.

Write the tests for an item alongside the item from the plan's *Verification* rows, as the plan commits no tests. Keep every test in the test scope and name it as `.claude/rules/tests.md` says (§8.2.13 N1):

- Write first the analytic test that localises an error to one term.
- If a tolerance can pass for the wrong reason, or two routes can share a mistake, assert against a third route.

Place any open item, durable finding, or Outcome annotation where the *Records* table in `.claude/workflow/core.md` specifies, in the commit of the item that made it.

## Measurements are deliverables

Run the measurements the plan asks for, including timings, convergence rates, minimum damping, route-agreement figures, and memory at the reference mesh size. Record each number with its mesh, configuration, and stabilisation mode where the plan asks. A `/np-carry` helper hands back `RUN` for any measurement taking over about 4 minutes (`.claude/workflow/helper.md`).
