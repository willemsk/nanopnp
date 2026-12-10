# The manager's summary

The last report of `review.md`'s *The review*, and of a `/np-carry` plan helper's `DONE` (`write.md`'s
*Finishing*).

The final report, in the chat, for the person who approves the plan and does not read code. Plain words.
Name a file, command or identifier only where the reader acts on it or will meet it, and say what it
is. About 1,000 words; never drop a decision, ruling or risk to meet the count.

1. **Title and one line.** `# <the level and n> for approval: <name>`, then what the plan delivers in one
   sentence. Then the cost in sessions, agent hours and your touches (§8.3), the release it lands in,
   and the decisions still open to the author.
2. **What you get.** What the reader will be able to do or will notice when the work lands.
3. **What it builds on.** What must be in place first, and what the plan satisfies or closes, in words,
   with the identifier in brackets.
4. **The decisions.** One short paragraph each, in plain words: what was chosen and why, and whether
   you ruled it or the plan decided it. Mark in bold each one that changes what an existing user sees.
5. **The rulings and the specification.** Each ruling taken in this round, in the author's terms, and
   each clause the plan amends.
6. **What the checks changed.** What reading the code and the review moved in the plan, one line each.
7. **How the work runs.** For `wp`, the model that planned it, then the items in groups, with the
   pauses and what goes to a sub-agent;
   for `phase` and `amend`, the package sequence, the provisional ones and what each waits on; for
   `project`, the phases with their releases.
8. **How we'll know it works.** Each verification row or completion criterion in one plain sentence.
9. **What it does not do.** Each deferral and who takes it.
10. **Risks.** A table `Risk | Guard`: each risk and how it would be noticed.
11. **What I need from you.** Approve, by merging the plan's pull request for `wp`, or name the
    decision to change; what the author must supply, and by when; the next command and the model it
    runs on.
