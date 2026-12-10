# The workflow core

Each level of `/np-plan`, `/np-implement` and `/np-ship` reads this file, then its own (§8.4.4).
`WP<n>` reads `WP54` in Phase 4 and `WP5.01` from Phase 5 (§8.4.4).

## Reading order

Read the plan of the level, then what the level's file lists. `/np-plan` reads
`docs/plans/current.md` first, then the position page of the stream it plans for,
`docs/plans/phase-<p>/current.md`; `/np-implement` and `/np-ship` open the stream's page only to
update it. `/np-implement`, `/np-ship` and `/np-carry` then read `package.md` beside this file: *The
package's PR and branch* finds the package they work on, and *Streams* rules the open streams.

## The branch

On `main`, switch to this session's development branch. With none, stop and ask before you write.

## Normativity

`SPECIFICATION.md` is normative. The plan points into it and never restates it; where they disagree,
the plan is wrong. Behaviour the specification does not permit is a **spec amendment**: decide it now
and write it in the same commit, with the identifier, the NOTE, and an amended tolerance with its
derivation. Never diverge quietly, and never slacken a tolerance to fit a number (the steward's
`failures.md`, *Tier 2 failures*). State each rule in the present tense; history goes in the log, `CHANGELOG.md`,
the plans and §8.2.

## Models and executors

Each role's model is fixed in `.claude/agents/` (§8.4.5; §8.2.56 BF1, BF9). `/np-plan` asks first, and
plans on Fable 5.2 at high effort, or on Opus 5.5 at xhigh when Fable's quota is spent; under
`/np-carry`, a later plan helper runs on the model the author picks for it, Sonnet, Opus or Fable at
high. Opus 5.5 at high builds and reviews; Sonnet 5.5 at medium ships, fixing a red CI's format and
lint alone, and runs `/np-carry`'s main session. The author picks a session's
model, so each pause's prompt names the model of the next step. A survey goes to Sonnet, or to Haiku
where `CLAUDE.md`'s *Models* allows; read what it returns before you use it. Physics and numerics decisions stay
in this session.

## Records

| Record | Gets |
|---|---|
| `SPECIFICATION.md` | Normative changes only: amendments, NOTEs, argued tolerances |
| `specification/history/` | A ruling round's record (`np-plan/rulings.md`) |
| `knowledge/` | Durable findings (`CLAUDE.md`, *Durable learnings*) |
| The WP's plan | The current Execution brief; short `> **Outcome — <what changed>.**` annotations that link the evidence; the numbers the plan asks for |
| `docs/project/review/` | A `REV-<unit>-<k>` file for each item left open that outlives the session (*Open items* below); none for a small finding |

**Open items** (§8.4.6) outlive the session that found them: a deferral to a later package, a doubt
only the author can settle, or a finding whose fix is more than a small edit. Each is a file
`docs/project/review/REV-<unit>-<k>.md` (`REV-6.17-1`, `REV-p641-1` for a chore) until the commit
that resolves it sets its `status` to `fixed`. A small finding, a doubt among them whose fix moves
no ruling, gets no item: the session that finds it fixes it, and a review, a ship or a chore is not
done until it does (§8.2.58 BH1). A PR body is never the only record of an open item.

## Gate and push

**A main session lands; a helper commits** (§8.2.56 BF11). `/np-carry`'s main session, or the
session that runs `/np-plan`, `/np-implement` or `/np-ship` itself, runs `just land` and waits on it.
A helper of `/np-carry`, the reviewer and a worker commit under the commit hook and land nothing: a
helper hands back `land: yes`, or `land: onto-main` where the branch is behind `main`
(`helper.md`). Step 1, and step 7's rewrite by hand, are the committer's (`land.md`).

**`just land` runs steps 1 to 6** of `land.md`, beside this file, with `--onto-main` step 7's update
first, and stops at the first failure (§8.2.56; `.claude/scripts/land.sh`). Start it with Bash `run_in_background`,
`uv run just land <log>`, then wait in the same turn, in the foreground,
`until grep -q '^exit ' <log>; do sleep 10; done`, again if the 10-minute limit ends the wait. Its
last lines are `land: pushed <sha>` or `land: failed at <step>`, and `exit <status>`. Fix a failure
and land again, or under `/np-carry` give it to a fresh `np-builder`; end the turn only on a push.
Where `land` cannot run, a session runs the steps by hand, as `land.md` says. Read its step 7 where a
branch is behind `main`, where `main` took its commits in another form, or where a land stops on a
conflict.

## Finishing

`finish.md` beside this file holds *The author's page*, *The PR contract* and *Report and stop*. Read
it before you open or update a pull request or write a level's report.
