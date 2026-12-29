---
type: Ruling Record
title: "8.2 p683: The model of a plan's later helper, agreed 1 December 2026"
description: "Records the author's ruling at the chore of pull request 683: under /np-carry the planning model runs a plan's helpers until its draft is committed, and each later plan helper runs on Sonnet 5.5, Opus 5.5 or Fable 5.2 at high effort, as the author picks just before it starts, on the main session's recommendation; and, at the chore's review, that the helper that writes the plan from its draft is recommended on Opus 5.5, and Sonnet 5.5 only for a change to a plan already written."
---

#### 8.2 p683: The model of a plan's later helper, agreed 1 December 2026

The author's ruling on 1 December 2026, given as the statement of `/np-chore` on branch
`claude/pensive-keller-4x2d89`, in the author's words: "When planning with `/np-carry`, the
orchestrator sends the potential questions back to a new agent, as designed. However, if Fable is
doing the planning, this is very inefficient token-wise, as even small adjustments results in the new
Fable agent investigating the repo fully again. I'm thinking about potential solutions: primary plan
is done by the model of choice, as it is now, but follow-up planning adjustments are done with Fable,
Opus, or Sonnet. The user would be offered the choice before launching the agent, with your
recommendation based on your estimation of the complexity of the task." The efforts, the grounds of
the recommendation and the rule that a later helper surveys again only what is left open were decided
by the chore; its review set the draft's commit as the end of the primary plan, so that a helper that
grounds or drafts after a `WORKER` stays on the planning model.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p683-1 | **Under `/np-carry`, the planning model runs a plan's helpers until its draft is committed; each later plan helper runs on the model the author picks for it.** §8.2.56 BF9 had every `np-planner` of the plan stage on the planning model, Fable 5.2 at high or Opus 5.5 at `xhigh`, and a fresh helper on that model read the repository again for an adjustment as small as recording an answer | Before each `np-planner` after the draft's commit (`docs: WP<n> plan draft`), after an `ASK`, a `WORKER`, a `RUN`, a failed land, a resumption from the plan's note, or a change asked on the plan's PR, the main session asks the author one question: Sonnet 5.5, Opus 5.5 or Fable 5.2, each at high, its recommendation first, judged from the hand-back, the note and the answers, or the author's words on the plan's PR, alone. The helper that writes the plan runs its self-check on the model picked for it. A later helper goes on from the note and the draft and surveys again only what the note leaves open or an answer moves. The plan's status line names each helper's model. BF9 stands for the helpers before the draft, the first that surveys, grounds and drafts among them, and for `/np-plan` run in its own session | §8.4.5; §8.4.4's status line; `CLAUDE.md`, *Models*; `.claude/workflow/core.md`; `/np-carry` §3 and §4; `np-planner`; `np-plan`'s `SKILL.md` and `wp.md`, in this commit. Amends BF9 for a plan's later helpers |
| RUL-p683-2 | *Added 1 December 2026, at the chore's review.* **The helper that writes the plan from its draft is recommended on Opus 5.5 at high; Sonnet 5.5 is recommended only for a change to a plan already written.** The chore had recommended Sonnet whenever the author took each recommended option, though that helper writes the work items, the `### Implementation details` the builder follows and the self-check. The review ([pr683](../../records/code_reviews/pr683.md), finding 6) put it to the author as cost against quality: Opus for that write (*the recommendation*) or Sonnet where all was agreed. The author chose "Opus for that write (Recommended)" | `/np-carry` §3's table: the Opus row names the helper that writes the plan from its draft, the author having taken each recommended option and the note's **Next** naming no new survey, which stays Fable's; the Sonnet row a change to a written plan, its wording, a count or one decision's text. The author still picks each helper's model | `/np-carry` §3, in this commit |
