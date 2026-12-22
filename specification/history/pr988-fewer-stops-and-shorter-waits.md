---
type: Ruling Record
title: "8.2 p988: Fewer stops and shorter waits in the workflow, agreed 22 December 2026"
description: "Records the author's rulings at the chore of pull request 988, which measured what the workflow costs on the current models: no agent waits past its prompt cache, the next builder starts while a land runs, a plan's word counts are targets, a review's small finding in older code is a review item, and the instruction files are merged."
---

#### 8.2 p988: Fewer stops and shorter waits in the workflow, agreed 22 December 2026

The author's statement on 22 December 2026, given to `/np-chore`: "Review the current workflows, skills, and `.md` agent
files. The goal is to improve efficiency (speed, token usage) by simplifying and removing redundancies (now that we moved
from 5.5 to 5.6 and increased model baseline intelligence)". The chore read the transcripts of three recent
sessions, WP8.31's `/np-carry` and the chores of pull requests 975 and 986, and priced their tokens at the public list prices:

- WP8.31 took 219 minutes, 14 helpers and about $57. It waited 43 minutes on its lands, no helper running meanwhile.
- The session of pull request 975 cost about $115. Nine waits of 5.6 to 10 minutes in its builders outlasted the 5-minute
  prompt cache, and re-reading the context afterwards cost about $19.
- One low-severity doubt that WP8.31's review left, in code the package had not changed, took four more helpers and
  about 28 minutes.
- Seven rulings of Phase 8 (RUL-8.14-3, RUL-8.24-1, RUL-8.26-1, RUL-8.27-1, RUL-8.30-3, RUL-8.31-4 and RUL-8.32-6) each
  kept a plan whole over its word caps.
- By path, a planner's instructions fill 14 files, a builder's 11 and a shipper's 8. The rules on
  models, on small findings and on who lands are each stated in ten to twelve files.

The questions were put with `AskUserQuestion` in two rounds, each option with its cost and its risk. RUL-p988-1 and 2 were
first told to the author as settled unless objected to, and were named in the last question, on which the author chose
"Build both parts" (*the recommendation*). The chore arrives as a stack of two pull requests, as the author chose: the
first makes RUL-p988-1 to 4, the second RUL-p988-5. The author also asked for a trial of `np-reviewer` at medium effort;
it changes no setting without a ruling.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p988-1 | **No agent waits longer than about four minutes at a time.** Named in the go-ahead as "a 4-minute limit on waits" | The rule stood in `helper.md` alone, which a builder that fixes a red CI and a lane worker do not read. It is now in the agent files of `np-builder` and `np-reviewer`: where an agent hands back no `RUN`, a longer command runs in the background and is waited on in steps | §8.4.4; `.claude/agents/np-builder.md`, `np-reviewer.md`, in this pull request |
| RUL-p988-2 | **The next builder starts while a land runs.** Named in the go-ahead as "builders that start while the previous work lands" | This makes the overlap that RUL-p827-1 ruled; that ruling's light gate stays open. Only a plain land between two builders, or a builder and its worker, overlaps: a review, the ship, a `RUN`, a part of a stack, and a land that rewrites commits wait as before. A failed land reaches the builder then running | §8.4.4; `np-carry/SKILL.md` §3 to §5, `helper.md`, `handbacks.md`, `core.md`, in this pull request |
| RUL-p988-3 | **"Stop only the word limit".** Chosen over the recommendation, which also stopped the questions on lanes and on the fixer's model, and over keeping every question | A plan's word counts and its six decisions are targets. A plan that needs more is kept whole and says why in its report, without a ruling, and a package is split for its scope. The author is still asked about lanes and the fixer's model. This amends the 10% of AI15 for a plan's words; an In brief's 250 words keep it | §8.4.4; `np-plan/{wp,phase,self-check,review}.md`, in this pull request |
| RUL-p988-4 | **"Record it for later"** (*the recommendation*), over "Keep fixing it in the session". Asked: BF5 records what a review leaves to the author, BH1 fixes every small finding in the session, and in WP8.31 the second won over the first | A small finding that a review makes in code the change neither touched nor broke is a review item. One in the change's own code is still fixed on the spot | §8.4.4; §8.4.6; `np-reviewer.md`, `np-shipper.md`, `core.md`, `np-ship/wp.md`, `np-chore/SKILL.md`, `np-plan/review.md`, `np-gui/review.md`, in this pull request |
| RUL-p988-5 | **"Redesign the files".** Chosen over giving each rule one home without merging files (*the recommendation*), and over correcting the faults alone | The small instruction files are merged, so that each kind of session reads a few files in place of eight to fourteen, each rule has one home, and §8.4.4 and §8.4.5 state the rules and point to the files for the steps. No rule changes its meaning | §8.4.4; §8.4.5; `.claude/workflow/`; `.claude/skills/np-{plan,implement,ship,carry}/`, in the stack's second pull request |

**Where each instruction file went** (RUL-p988-5). A dated record that names a file on the left means the file on the right:

| Before | Now |
|---|---|
| `.claude/workflow/core.md`, `package.md` | `core.md`, which also holds *Waiting on a pull request*, before in `np-carry/SKILL.md`, `np-ship/wp.md` and `np-chore/SKILL.md` |
| `.claude/workflow/finish.md`, `in-brief.md`, `pr-template.md` | `pr.md`; the rule of `finish.md` on what a review leaves is in `np-ship/SKILL.md` §4 |
| `.claude/workflow/author.md`; `np-plan/summary.md` | `author.md` |
| `.claude/workflow/helper.md`; the block and its kinds in `handbacks.md` | `helper.md` |
| What the main session does with each kind, and *A failed land*, in `handbacks.md`; `np-carry/SKILL.md` | `np-carry/SKILL.md` §4 |
| `.claude/workflow/lanes.md`, `lanes-build.md` | `lanes.md` |
| `np-plan/wp.md`, `write.md`, `self-check.md` | `np-plan/wp.md` |
| `np-plan/round.md`, `rulings.md` | `np-plan/rulings.md` |
| `np-plan/phase.md`, `amend.md` | `np-plan/phase.md` |
| `np-implement/SKILL.md`, `wp.md`, `finish.md`, `sub-agent.md` | `np-implement/SKILL.md` |
| `np-ship/SKILL.md`, `wp.md`, `merged.md` | `np-ship/SKILL.md`, with the same section numbers and `merged.md` as its §7 |
| `lane-worker.md`, `stack.md` and `land.md`; `np-plan/project.md` and `review.md`; `np-implement/screens.md`; `np-ship/phase.md`; `np-carry/planner.md` | Unmoved |
