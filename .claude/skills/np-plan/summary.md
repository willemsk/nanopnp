# The manager's summary

This is the final report produced by *The review* in `review.md`, and by a `/np-carry` plan helper's
`DONE` hand-back (*Finishing* in `write.md`).

Deliver this report in the chat using plain language for a reviewer who approves the plan without
reading code. Name a file, command, or identifier only where the reader must act on it or will
encounter it, and explain what it is. Aim for about 1,000 words, but never omit a decision, ruling,
or risk to meet that target.

1. **Title and one line.** Start with `# <the level and n> for approval: <name>`, followed by a
   one-sentence summary of what the plan delivers. Then state the estimated cost in sessions, agent
   hours, and author touches (§8.3), the release it lands in, and any decisions still open to the
   author.
2. **What you get.** Explain what the reader will be able to do or will notice once the work lands.
3. **What it builds on.** State what must already be in place first, and describe in plain words
   what the plan satisfies or closes, placing each identifier in brackets.
4. **The decisions.** Write one short plain-language paragraph per decision explaining what was
   chosen, why it was chosen, and whether the author ruled it or the plan decided it. Mark in bold
   any decision that changes what an existing user sees.
5. **The rulings and the specification.** State each ruling taken in this round using the author's
   terms, and list each clause that the plan amends.
6. **What the checks changed.** List, in one line each, what reading the code and running the review
   changed in the plan.
7. **How the work runs.** For `wp`, state the model that planned it and list the work items in
   groups, noting the pauses and which items go to a sub-agent. For `phase` and `amend`, give the
   package sequence, identify any provisional packages, and state what each waits on. For `project`,
   list the phases and their target releases.
8. **How we'll know it works.** Summarise each verification row or completion criterion in one plain
   sentence.
9. **What it does not do.** List each deferral and who is responsible for taking it.
10. **Risks.** Provide a `Risk | Guard` table listing each risk and how it would be detected.
11. **What I need from you.** Ask the author to approve the plan—by merging the plan's pull request
    for `wp`—or name any decision to change. State what the author must supply and by when, along
    with the next command and the model it runs on.
