---
type: Ruling Record
title: "8.2 p1078: Each part of a stack reviewed as it is built, agreed 25 December 2026"
description: "Records the author's rulings at the chore of pull request 1078, taken from how WP8.16 ran: each part of a stack is reviewed as soon as it is built, the author is asked once per review about what it leaves open, the /code-review hunt reports minor findings and reads exact commits, a long measuring run may share the machine, and each part's description shows the stack's progress."
---

#### 8.2 p1078: Each part of a stack reviewed as it is built, agreed 25 December 2026

The author's statement on 25 December 2026, given to `/np-chore`: "Analyse the workflow in session "NanoPnP work package
8.16", and discuss with me which changes we can make permanently. One that comes to mind is the review of each PR in
the stack as soon as its CI turns green." The chore read the transcript of WP8.16's `/np-carry` session from 10:02 UTC on
24 December to its merge, and compared its times with WP8.15's:

- **Reviews beside the build.** On the author's question, "Can we already begin reviewing the first 3 parts, such that we
  gain time?", parts 1 to 3 were reviewed from 15:26 to 17:51 while part 4 was built. Part 1 had then waited 2.5 hours.
  From the opening of the last part's pull request to all parts being ready took 1 h 25 min for four parts, against
  2 h 26 min for WP8.15's three, which were reviewed after the build. Neither time was controlled for the size of the change.
- **The price of it.** Each of the three moves of a part onto its reviewed base met a conflict, and together they
  took 42 minutes.
- **What the reviews left open.** The reviews of parts 1 to 3 left eight findings, which the workflow would have filed. The
  author pulled in all eight, over four messages. One of them, a finer grid for a difference of two runs, brought two of the three
  problems that the hunt then found in part 4.
- **The hunt's minor findings.** The hunt on part 1 found seven problems and passed on two, because `/code-review` leaves
  out nits and findings in older code by default. One of the five, a swept variable that takes its unit from its name, was found again
  by part 3's review. Three are still in the code (REV-p1078-1).
- **Where the hunt ran.** The hunt on part 1 ran inside the main session and took its context from 150,000 to
  348,000 tokens. The other three ran as forks and added at most 5,000 each. Part 1's named a branch and the
  others exact commits, but the plan's review named a branch too and ran as a fork, so the cause is not known.
- **The measuring run.** The run over every screen took 64 minutes beside two reviews and two lands. Of its failures,
  one came from the busy machine, and the others from the page or from the measuring scripts.
- **The ticks.** The author asked "Are items 17 through 22 done? Because they are not ticked here", because each
  branch ticks its own items and those below it.

The chore put six changes to the author in one message, each with its evidence and its risk, and said what it would leave
as it is: making the parts ready one after another, and the builders' own surveys. The author answered: "build all six as one chore".

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1078-1 | **Each part of a stack is reviewed as soon as it is built** (*the recommendation*, from the author's own proposal). A draft's CI runs no test, so the review waits for the early run and not for the draft's own checks | Under `/np-carry`, the hunt and the early run start when a part's pull request opens, and `np-reviewer` once the run has passed. One builder and one reviewer run at once. Fixes move up between two builders. The parts stay drafts until all are reviewed. The ship's checks and its digest cover the whole stack, as WP8.16's did. This amends RUL-p821-1 for that one run, and RUL-p817-1, RUL-p817-2 and RUL-p988-2 for a stack | §8.4.4; `stack.md`, *Reviewing each part as it is built*; `np-carry/SKILL.md` §4 and §5; `core.md`, in this pull request |
| RUL-p1078-2 | **The author is asked once per review what to do with the findings it leaves open** (*the recommendation*) | The question ends the report of a lower part's review, in the chat, so that the build does not wait for the answer. A finding to fix becomes an item of the top part, before that part's own review. This amends BF5 for a stack's lower parts | §8.4.4; `stack.md`, *What a review leaves open*; `author.md`; `np-ship/SKILL.md` §4, in this pull request |
| RUL-p1078-3 | **The hunt reports its minor findings and those in older code** (*the recommendation*) | Its command takes `--include-nits` and `--include-pre-existing`. The reviewer judges a longer list. BH1 and RUL-p988-4 already say what happens to each kind. This and RUL-p1078-4 amend BK2's command | §8.4.4; `np-ship/SKILL.md` §4; `np-chore/SKILL.md`; `np-reviewer.md`, in this pull request |
| RUL-p1078-4 | **The hunt is given exact commits, not a branch** (*the recommendation*). The proposal gave the main session's context as the reason, and said that this was not proven; the plan's review, read afterwards, speaks against it | What the hunt reads cannot change under it, and a part is read against the part below. Whether it runs as a fork stays open | §8.4.4; `np-ship/SKILL.md` §4; `np-chore/SKILL.md`; `stack.md`, in this pull request |
| RUL-p1078-5 | **A long run that measures no time or memory may run beside other work** (*the recommendation*) | It gets a worktree of its own, and a failure is measured again alone before any code changes for it. A helper's `RUN` says which kind it is, and one that does not say runs alone, after every other agent has ended | §8.4.4; `np-carry/SKILL.md` §4 and §5; `helper.md`, in this pull request |
| RUL-p1078-6 | **Every part's description shows the progress of the whole stack** (*the recommendation*) | Each line of the chain gives the part's items and its state, and the main session keeps it current | §8.4.4; `stack.md`, *The description*, in this pull request |
| RUL-p1078-7 | **A plan's review reports its minor findings and those in older text too** (*the recommendation*). Asked on 25 December 2026, once the hunt on this chore had found the gap, whether to add it here, the author chose "Add to plan reviews" | Both commands take the two options of RUL-p1078-3. The one that also fixes leaves older text alone, because RUL-p988-4 records such a finding. A plan with only such findings now needs a fixer, where its review said "no findings" before | §8.4.4; `np-plan/review.md`; `np-carry/SKILL.md` §4; `np-carry/planner.md`, in this pull request |
