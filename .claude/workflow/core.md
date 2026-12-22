# The workflow core

Each level of `/np-plan`, `/np-implement`, and `/np-ship` reads this file first, then its own file (§8.4.4). `WP<n>` is written as `WP54` in Phase 4 and as `WP5.01` from Phase 5 onwards (§8.4.4).

## Reading order

Read the plan for the active level first, then read the files listed by that level's file:

- **`/np-plan`:** Read `docs/plans/current.md` first, then read the target stream's position page (`docs/plans/phase-<p>/current.md`).
- **`/np-implement` and `/np-ship`:** Open the stream's position page only to update it. After this file, read `package.md` beside this file: use *The package's PR and branch* to locate the active package, and follow *Streams* for open-stream rules.

## The branch

If you are on `main`, switch to this session's development branch. If no development branch exists, stop and ask before writing anything.

## Normativity

- `SPECIFICATION.md` is normative. A plan points into it and never restates it; wherever they disagree, the plan is wrong.
- Any behaviour that `SPECIFICATION.md` does not permit is a **spec amendment**: decide it immediately and record it in the same commit, including the identifier, the NOTE, and any amended tolerance with its derivation.
- Never diverge silently from the specification, and never slacken a tolerance to fit a computed number (see `.claude/skills/steward/failures.md`, *Tier 2 failures are physics evidence*).
- State every specification rule in the present tense; history belongs in the log, `CHANGELOG.md`, the plans, and §8.2.

## Models and executors

- Each role's model is fixed in `.claude/agents/` (§8.4.5; §8.2.56 BF1, BF9).
- `/np-plan` asks first, then plans on Fable 5.2 at high effort or on Opus 5.6 at `xhigh`, recommending one from the package's signals (§8.4.5; RUL-p927-1) and recording the reason on the plan's status line (RUL-p927-2); under `/np-carry`, a post-draft plan helper runs on the model the author picks for it (Sonnet, Opus, or Fable at high).
- Opus 5.6 at high builds and reviews; no option builds a whole package on Sonnet (RUL-p927-4).
- Opus 5.6 at high runs `/np-carry`'s main session and a standalone `/np-ship`, because each runs the `/code-review` hunt, whose agents take the session's model (RUL-p927-6).
- Sonnet 5.6 at medium runs `np-shipper` (fixing only format and lint on a red CI).
- Because the author chooses each session's model, every pause prompt names the model for the next step.
- Delegate codebase surveys to Sonnet, or to Haiku where `CLAUDE.md`'s *Models* allows; always read what a survey returns before acting on it.
- Keep all physics and numerics decisions in this session.

## Records

| Record | Gets |
|---|---|
| `SPECIFICATION.md` | Normative changes only: amendments, NOTEs, and argued tolerances. |
| `specification/history/` | Each ruling round's record (`np-plan/rulings.md`). |
| `knowledge/` | Durable findings (`CLAUDE.md`, *Durable learnings*). |
| The WP's plan | The current Execution brief, short `> **Outcome — <what changed>.**` annotations linking evidence, and the numbers requested by the plan. |
| `docs/project/review/` | One `REV-<unit>-<k>` file per open item that outlives the session (*Open items* below), and none for a small finding in the change's own code. |

- **Open items** (§8.4.6): An open item outlives the session that found it—a deferral to a later package, a doubt only the author can settle, or a finding requiring more than a small edit. Record each as `docs/project/review/REV-<unit>-<k>.md` (such as `REV-6.17-1`, or `REV-p641-1` for a chore) until the commit that resolves it sets its `status` to `fixed`.
- **Small findings:** A small finding in the change's own code—including a doubt whose fix moves no ruling—receives no `REV` file; the session that finds it must fix it, and no review, ship, or chore is done until it does (§8.2.58 BH1). A small finding that a review makes in older code, which the change neither touched nor broke, is an open item instead (RUL-p988-4). A PR body is never the sole record of an open item.

## Gate and push

- **Main session lands; helpers commit** (§8.2.56 BF11): `/np-carry`'s main session, or a standalone `/np-plan`, `/np-implement`, or `/np-ship` session, runs `just land` and waits for it. Helpers of `/np-carry`, `np-reviewer`, and lane workers commit under the commit hook and never land; a helper hands back `land: yes`, or `land: onto-main` if the branch is behind `main` (`helper.md`). Step 1 of `land.md`, and manual rewrites in step 7, are the committer's responsibility (`land.md`).
- **Running `just land`:** `just land` executes steps 1 to 6 of `land.md` beside this file (and step 7's update first when given `--onto-main`), stopping at the first failure (§8.2.56; `.claude/scripts/land.sh`). Start `uv run just land <log>` with Bash `run_in_background`, then wait in the foreground in the same turn with `until grep -q '^exit ' <log>; do sleep 10; done` (repeating the wait if the 10-minute limit ends it).
- **Outcomes:** Its final lines are `land: pushed <sha>` or `land: failed at <step>`, followed by `exit <status>`. Fix any failure and land again—or under `/np-carry`, assign it to a fresh `np-builder`, or to the one already running (`np-carry/SKILL.md` §4)—and end the turn only on a push. Read step 7 of `land.md` whenever a branch is behind `main`, `main` absorbed its commits in another form, or a land stops on a conflict.

## Finishing

`finish.md` beside this file defines *The author's page*, *The PR contract*, and *Report and stop*. Read it before opening or updating a pull request or writing a level's report.
