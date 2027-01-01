---
name: np-implement
description: Implement a planned nanopnp work package, keep the specification, knowledge base and plan in step, then gate, push and open its PR. Use when asked to implement or build a work package, execute its plan, or on /np-implement.
argument-hint: "[wp n]"
---

# Implement: `$ARGUMENTS`

`/np-implement [wp <n>]` runs between `/np-plan wp <n>` and `/np-ship`. It executes the plan under `records/plans/`, records what execution taught, and opens the PR.

If `$ARGUMENTS` is neither empty nor of the form `wp <n>` (such as `54` or `5.01`), print `Usage: /np-implement [wp n]` and stop. Otherwise, read the core at `${CLAUDE_SKILL_DIR}/../../workflow/core.md`.

## Load the brief

1. Find the package's PR and branch (*The package's PR and branch* in the core), then read its plan in full.
   - Its decisions are binding, subject to the specification. If one is wrong, correct it in both the brief and `SPECIFICATION.md`.
   - Its `### Grounding` holds what the code did when the plan was written. If a fact is no longer true, update it in the commit of the item that found out, and correct any decision it changes.
2. Read `knowledge/index.md`, then the relevant sections of the files that the package touches.
3. Where the plan's `Delivery` row names a stack, follow `.claude/workflow/stack.md` as well as this file.
4. Read each clause or Appendix A row that the plan cites when the item citing it starts, not earlier (`uv run .claude/scripts/clause.py <ID>`).

**The task list** is the app's, through `TaskCreate`, `TaskUpdate`, and `TaskList` (loaded with `ToolSearch` when deferred). At the start, after each compaction, and in a fresh session, call `TaskList` and match it to the plan's ticks, which alone state what is complete: delete stale tasks, and keep one task per work item, checkpoints included, with the subject `Item <k>: <what it delivers>`. Then start at the first unticked item. A `/np-carry` helper only sets its own items' tasks (`helper.md`; RUL-p808-1).

**The stretch's model.** The plan's `Builders` row names the model for each stretch (*Models by scope* in the core). Where the next item turns out to need Opus and this session runs on Sonnet, stop before it: change the `Builders` row so that the rest of the stretch is on Opus, commit that with what is done, and say so. Never change a stretch from Opus to Sonnet. A `/np-carry` helper writes the stop in its note's **Next** and hands back `DONE` with `land: yes`, and the main session starts the next builder on Opus; otherwise, ask the author to switch models.

**Items that leave this session.** An item marked `main` stays here.

- **A sub-agent item** (§8.2.16 R6, R11): Start a new agent of the type and model its **Executor** names, with the item's text and done-criterion, its *Implementation details*, the clauses it cites, and *How the work lands* below. It edits, runs the item's checks, commits, and replies with only the commit and the checks. Run the checks again yourself, without reading its files into this session, and tick the item in a commit of your own. If they fail, revert the commit and retry once with a new worker before going to the next model.
- **A lane item** (RUL-p722-1): Where the first unticked item is a lane item and the join item is unticked, follow *The fan-out* in `.claude/workflow/lanes.md`, or *The join* if the lanes' replies are already in your prompt or hand-off note. Build any lane item left unticked after the join here, serially.

## How the work lands

**One commit per work item.** Use a conventional commit prefix, end the subject with `(WP<n> item <k>)`, and put the requirement identifier in the body. Tick the item `[x]` in that same commit (RUL-p988-6); a tick names no commit, so a rebase moves none (§8.4.4). Set its task to `in_progress` at the start and `completed` at the commit. Mark a deferred item's task `deleted`, with the reason in the plan.

**Before the commit, run the item's test files yourself** (`uv run pytest <files>`), because the commit hook runs lint, formatting, the records check, and types, but no test (RUL-p822-1). The item is complete when the tests of its done-criterion pass. Where that names the land's push gate, run the test files the item touches and any `ci` or `tests/gui/` file its code reaches, which the land leaves to CI (RUL-p822-2, RUL-8.30-4); the land runs the rest. The hook remembers a pass, so a gated tree can be split into several commits.

- **Browser tests:** Run only the files under `tests/gui/` that the item's code reaches, never the whole suite (RUL-p975-1), such as `test_gui_molecular.py` for a change to Molecular's screens. Run them with `NANOPNP_REQUIRE_BROWSER=1`, so that they cannot pass by skipping, in parallel as `CLAUDE.md` says but with `--dist load` in place of `--dist loadfile`, which holds a whole file on one worker: one VER-78 file took 493 s under it and 176 s when spread (`docs/project/carry-time.md`).
- **Component tests:** For a change to a screen, also run the files of `web/tests/` that draw it, with `uv run just web-test <files>`, the paths relative to `web/`. Place a new GUI test as `.claude/rules/tests.md` says (*Where a GUI test goes*).
- **Before a checkpoint's tick, the finish, or a `DONE`:** Also run the static Tier 1 checks, which take under a minute and check every module a stretch may add to (VER-88, VER-61, VER-45): `uv run pytest tests/tier1/validation/test_error_base.py tests/tier1/architecture/test_layering.py tests/tier1/api/test_public_api.py`.

**Tests** are written with their item, from the plan's *Verification* rows, within the test scope and named as `.claude/rules/tests.md` says (§8.2.13 N1). Write first the analytic test that localises an error to one term. If a tolerance can pass for the wrong reason, or two routes can share a mistake, assert against a third route.

**A screen or a message.** Before an item that changes a screen (`src/nanopnp/gui/`, the front end, `docs/design/`, or `records/design/`) or writes a string a user reads, read `screens.md` beside this file.

**Records.** An open item, a durable finding, or an Outcome annotation goes where the *Records* table in the core says, in the commit of the item that made it.

**Measurements are deliverables.** Run those the plan asks for, including timings, convergence rates, minimum damping, route agreement, and memory at the reference mesh size, and record each with its mesh, configuration, and stabilisation mode.

## The compaction checkpoint

A checkpoint is a work item (§8.2.16 R11). Where it closes a part of a stack, also follow *`/np-implement`* in `.claude/workflow/stack.md`. Under `/np-carry`, commit its tick with the hand-off note and hand back `DONE` with `land: yes` (§8.2.56 BF11). Otherwise:

1. Tick it, commit, and land.
2. Print a prompt in a `text` block with `/compact`, the package, the next item's number, any values later items need that the plan and `git log` do not hold, the next stretch's model from the plan's `Builders` row, and "resume with `/np-implement wp <n>`".
3. End the turn, so that the author can compact and resume.

## Finishing

For a stack, this section runs on the top part (`.claude/workflow/stack.md`). First bring the records up to date:

- **The WP plan:** Set its line to `**Status: delivered, <date>.**`, and beneath it write a delivered summary of about 150 words: scope, identifiers, live inherited constraints, and links to evidence.
- **The phase plan:** Replace the `### WP<n>` section with a single line holding *Delivered <date>.*, the link to the WP plan, and `Live:` with the constraints for later packages (§8.4.4), and move `WP<n>` to the delivered list in the roll-up of its **Status** line.
- **The stream's position page:** Update `records/plans/phase-<p>/current.md` in place, within the word target of the *Handoff Rules* in `records/plans/current.md`.
- **A standalone package** has neither a phase plan nor a position page, so its own plan's status and summary are enough (*Standalone packages* in the core).
- **The notes:** Put the changelog entry in `changelog.d/wp<n>.md` and each knowledge-log line in `knowledge/log.d/<date>-wp<n>.md`, and change neither `CHANGELOG.md` nor `knowledge/log.md` (`changelog.d/README.md`, `knowledge/log.d/README.md`).

Then confirm that every item is ticked, or deferred with a reason in the plan and a review item; that every in-scope `VER-` or `VAL-` identifier the plan claims has a passing test (N3), and every other claimed identifier is verified against the code and reported in the PR; and that every change to the specification, the knowledge base, and the Outcome annotations is committed.

Land the branch, and open or reuse the PR as `.claude/workflow/pr.md` says; it is a draft, and under **Verification** it states that the review awaits `/np-ship`. A `/np-carry` helper writes the PR for the main session to open (`helper.md`) and returns `DONE` with `land: yes`.

Report the PR link, the identifiers discharged, and the tag the repository assigns on merge, counted in merge order from the last version tag, so a package merged earlier takes it (or that it gets none; §8.4.1), and say that the package is ready for `/np-ship`. Start no review and watch no CI. Then pause (§8.2.33 AI4):

1. Print a prompt in a `text` block with `/compact`, the package, the PR, its head, every decision this session took that the plan does not hold, any values the review needs that the plan and `git log` do not hold, the ship's model (Sonnet 5.6 at high effort), and "resume with `/np-ship wp <n>`".
2. End the turn: `/np-ship` never chains automatically (RUL-p821-5). The author resumes here, switching models first if this session runs on another, or starts `/np-ship` in a fresh session.
