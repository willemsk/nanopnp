# WP8.17 hand-off

**Step.** Plan: reviewed, fixed, and brought in line with the workflow that `main` now carries (pull request 1078).
The author's approval, by merging pull request 1079, is next.

**Done.** `e78ef8b docs: WP8.17 implementation plan, the standing rule on a part's review`.

**Measured.** The plan holds 7,736 words: 3,439 outside *Grounding* and *Implementation details*, 2,508 in the
grounding and 1,789 in the details.

**Decided.** The plan's own steps for reviewing a part are gone: [the plan](wp8.17-the-guided-route-and-the-full-guide.md)'s
D11 points to `.claude/workflow/stack.md`, which the build follows at items 8 and 16. RUL-8.17-1 is superseded by
RUL-p1078-1. No new review of the plan runs, and the pull request's review box stays ticked.

**Open.** None.

**Next.**

1. The main session lands the two commits and asks the author to merge pull request 1079.
2. Once the author has merged the plan, `/np-implement 8.17` starts at item 1. Before items 2, 11 and 14, read
   `.claude/rules/tests.md` on the recorded answers: each changes what the server serves.
