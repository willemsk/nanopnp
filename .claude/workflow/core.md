# The workflow core

Each level of `/np-plan`, `/np-implement` and `/np-ship` reads this file, then its own (§8.4.4).

## Reading order

Read the plan of the level, then what the level's file lists. `/np-plan` reads
`docs/plans/current.md` first, then the position page of the stream it plans for,
`docs/plans/phase-<p>/current.md`; `/np-implement` and `/np-ship` open the stream's page when they
update it.

## The branch

On `main`, switch to this session's development branch. With none, stop and ask before you write.

## The package's PR and branch

`/np-implement` and `/np-ship` work on the head of the package's PR, never inferred from
`git branch --show-current`. `WP<n>` reads `WP54` in Phase 4 and `WP5.01` from Phase 5 (§8.4.4).

A package has two pull requests (§8.4.4). The plan's, `docs: plan WP<n>: <title>`, with no em dash,
carries the plan, its new requirement identifiers and its ruling record; the author approves the plan
by merging it. The package's, `feat: WP<n> — <what it delivers>`, carries the build from `main` and is
the one the steps below find.

1. Find the PR among the open PRs against `main`. With `wp <n>`, a match is a title that has `WP<n>`
   and an em dash after it; with none, a title that names a package.
   - One match: take it. Several: ask.
   - None, and the plan is on `main`: `/np-implement` works on the session's branch, on the package
     the stream's `current.md` names next if `wp <n>` is absent. Where that branch still holds the
     merged plan's commits, restart it from `origin/main` (`git checkout -B <branch> origin/main`)
     and land its first commit with `--lease <the sha last pushed>` (step 7 of *Gate and push*).
   - None, and the plan's PR is open: the plan waits for the author's merge. Stop and say so.
   - None otherwise: ask for the PR or branch.
2. Run `git fetch origin <head>`. If a local `<head>` has commits that `origin/<head>` lacks, check it
   out, keep them, and gate and push them; otherwise run `git checkout -B <head> origin/<head>`.
   Never reset a branch that holds unpushed commits. Read the plan from this tree.
3. The command authorises pushes to that head, whatever a session instruction says about its own
   branch. If the harness refuses the push, stop and say so.

## Streams

§8.4.4 rules the streams: up to three, each one phase, built one package at a time, with one close
open at a time. `docs/plans/current.md` holds one line per open stream, its phase, its series and a
link to its page: a phase plan adds the line, and its close removes it. The line holds no state and
no next step, which change with each package and are on the stream's page, and no package but the
close edits it, however many streams are open. A close that leaves no stream open puts
`No stream is open.` and the next step in its place, and the next phase plan replaces that line. While
more than one stream is open:

- `/np-implement`, `/np-ship` and `/np-carry` take `wp <n>`. Without it, ask which package.
- Edit only your stream's position page, `docs/plans/phase-<p>/current.md`.
- What your package needs from another stream is named in your phase plan. Where it is not merged,
  the package waits for it, or the phase plan is amended (`/np-plan amend`).
- A branch behind `main` is brought up to date by `just land <log> --onto-main` (*Gate and push*,
  step 7), which renumbers each requirement identifier the branch adds under a number `main` already
  holds. A review item, a review report and a ruling record are named after their unit and need
  none.

## Normativity

`SPECIFICATION.md` is normative. The plan points into it and never restates it; where they disagree,
the plan is wrong. Behaviour the specification does not permit is a **spec amendment**: decide it now
and write it in the same commit, with the identifier, the NOTE, and an amended tolerance with its
derivation. Never diverge quietly, and never slacken a tolerance to fit a number (the steward's
*Tier 2 failures*). State each rule in the present tense; history goes in the log, `CHANGELOG.md`,
the plans and §8.2.

## Models and executors

Fable 5.2 at high effort plans, or Opus 5.5 at `xhigh` where the author picks it at the plan's
start, and under `/np-carry` a later plan helper on Sonnet, Opus or Fable at high, as the author
picks for it; Opus 5.5 at high builds and reviews; Sonnet 5.5 at medium ships and runs `/np-carry`'s main
session (`CLAUDE.md`, *Models*; §8.4.5; §8.2.56 BF1, BF9). The author picks a session's model, so each
pause's prompt names the model of the next step. A survey goes to Sonnet, or to Haiku where *Models* allows; read what it
returns before you use it. Physics and numerics decisions stay in this session.

## Records

| Record | Gets |
|---|---|
| `SPECIFICATION.md` | Normative changes only: amendments, NOTEs, argued tolerances |
| `specification/history/` | A ruling round's record (`np-plan/rulings.md`) |
| `knowledge/` | Durable findings (`CLAUDE.md`, *Durable learnings*) |
| The WP's plan | The current Execution brief; short `> **Outcome — <what changed>.**` annotations that link the evidence; the numbers the plan asks for |
| `docs/project/review/` | A `REV-<unit>-<k>` file for each item left open that outlives the session (`CLAUDE.md`, *Open items*); none for a small finding |

## Gate and push

**A main session lands; a helper commits** (§8.2.56 BF11). `/np-carry`'s main session, or the
session that runs `/np-plan`, `/np-implement` or `/np-ship` itself, runs `just land` and waits on it.
A helper of `/np-carry`, the reviewer and a worker commit under the commit hook and land nothing: a
helper hands back with `land: yes`, or `land: onto-main` where the branch is behind `main`
(`helper.md`). Step 1 and a rewrite by hand of step 7 are the committer's.

**`just land` runs steps 1 to 6**, with `--onto-main` step 7's update first, and stops at the first
failure (§8.2.56; `.claude/scripts/land.sh`).
Start it with Bash `run_in_background`, `uv run just land <log>`, then wait in the same turn, in the
foreground, `until grep -q '^exit ' <log>; do sleep 10; done`, waiting again if the 10-minute limit
ends the wait. Its last lines are `land: pushed <sha>` or `land: failed at <step>`, and `exit <status>`.
Fix a failure and run it again, or under `/np-carry` give it to a fresh `np-builder`; end the turn
only on a push. The steps it runs, which a session runs by hand where `land` cannot:

1. `uv run .claude/scripts/decisions.py --check` passes: each ruling has its one `holds-now.yaml`
   entry and each review item's file parses. The decisions pages, the review register and the
   indexes of the plans and reviews are built with the site and never committed; `uv run just
   records` writes them for a local read (§8.2.67 BQ6).
2. `git status` is clean.
3. If the change touches a documentation source, run `uv run just docs` first; it writes the
   navigation to the ignored `mkdocs.generated.yml` and leaves the tree clean. The sources are `SPECIFICATION.md`, `specification/`,
   `knowledge/`, `CHANGELOG.md`, `examples/*/README.md`, `data/corrections/`, `docs/` outside `plans/`
   and `code_reviews/`, `mkdocs.yml`, and docstrings in `src/`.
4. Rebase on an existing `origin/<head>`, unless step 7 rewrote the branch on `main`.
5. Run the push gate and push only a tree it passed (§8.4.2; §7.6). A pass of the commit hook never
   stands in for it.
   1. Start it with Bash `run_in_background`:
      `.claude/hooks/gate.sh run > <log> 2>&1; echo "exit $?" >> <log>`, or `uv run just gate <log>`.
   2. Wait in the same turn, in the foreground: `until grep -q '^exit ' <log>; do sleep 10; done`.
      If the 10-minute limit ends the wait, wait again.
   3. Push when the log ends in `exit 0`, and end the turn only then: a turn that ends on an
      unpushed commit trips the environment's stop hook.
6. Run `git push -u origin <branch>`. On a network failure, retry after 2, 4, 8 and 16 s.
7. `main` keeps a linear history, and takes a pull request only when it is up to date with it
   (§8.4.4). Bring a branch up to it with `uv run just land <log> --onto-main`, the log first, never a
   merge: it rebases on `origin/main`, keeps both sides of a Markdown or YAML record where both only
   added lines, takes `main`'s `uv.lock` and locks again, renumbers each requirement identifier `main`
   took (`duplicates.py --renumber`), and pushes with a lease. It stops on any other conflict, naming
   its paths: resolve it by hand, then land with `--lease <the sha last pushed>`; a conflict resolved
   by hand in code is reviewed on its own diff at medium effort. Where the branch carries commits that
   `main` took in another form, as a plan's PR merged before its build, rebuild it on `origin/main`
   from its own new commits (`git cherry-pick`) and land it with
   `uv run just land <log> --lease <the sha last pushed>`, on the package's own branch only. A tick
   names no commit (§8.4.4), so a rewrite moves none. A commit an Outcome or a review report names is
   the pull request's own, kept by `refs/pull/<n>/head`, and a merge's rewrite of it is not corrected
   (RUL-P6.19-4).

## Finishing

`finish.md` beside this file holds *The author's page*, *The PR contract* and *Report and stop*. Read
it before you open or update a pull request or write a level's report.
