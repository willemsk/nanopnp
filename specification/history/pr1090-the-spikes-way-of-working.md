---
type: Ruling Record
title: "8.2 p1090: How a spike is run, agreed 26 December 2026"
description: "Records the author's rulings at the chore of pull request 1090: a short experiment that tests what a plan rests on is run by /np-spike in the repository nanopnp-spikes, in one of two sizes, in a session of its own and as one pull request, and nanopnp keeps only its outcome and a link."
---

#### 8.2 p1090: How a spike is run, agreed 26 December 2026

Eight spikes on nanopnp's future directions ran from 22 to 25 December 2026 on branches of this repository. Their
folders then moved to a repository of their own, `willemsk/nanopnp-spikes`. The author asked on 26 December
2026: "Is the way-of-working for the spikes recording somewhere in the docs/workflow? How do you suggest we approach
that?" The session found the folders' layout in that repository's README, and the process only in one sentence of the
future-directions overview, in each brief's own rules and in the conversation. It suggested a skill here for the
process, a `CLAUDE.md` there for a session that runs a spike, and three changes from the first eight: working in the
spikes' repository from the start, keeping the documents only there, and making no group report unless asked.

The author chose to discuss it first. The session put seven questions in two `AskUserQuestion` calls, and the author
took the recommendation on the first six. After a summary of the whole, the author answered: "Write it, open both PRs".
The other pull request, in `willemsk/nanopnp-spikes`, carries the `CLAUDE.md` and the template for the two sizes.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1090-1 | **Two sizes** (*the recommendation*). Chosen over the full process for every spike and over a light one with extras on request | Full: a reviewed brief, and a check of the method, the numbers and the conclusions, for a result that decides a plan. Light: a one-page brief that the author approves, no review of it, and a check that recomputes the scores. The size is asked before the brief's approval, because it decides whether the brief is reviewed | §8.4.4; `.claude/skills/np-spike/SKILL.md`; in this pull request |
| RUL-p1090-2 | *Its bar on a coordinating session that another one started is lifted by RUL-p1284-7.* **A session of its own** (*the recommendation*). Chosen over a helper in the author's session and a session that the author starts | The spike's cloud session works in `willemsk/nanopnp-spikes` and sees the brief and that repository's rules. The session that the author talks to starts it, passes on its questions and arranges the check. A child session's authority is fixed when it starts, and it may answer a question to the author by itself ([26. What a Claude Code helper can do](../../knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md)), so it asks by message, and the author's answer reaches it as a ruling committed on its branch | §8.4.4; `.claude/skills/np-spike/SKILL.md`; in this pull request |
| RUL-p1090-3 | **The outcome and a link** (*the recommendation*). Chosen over a copy of the report and over copies of every document, as for the first eight | The plan that asked for the spike gains one row: the question, the verdict, the main number with its limit, and a link. The spikes' repository must be public for others to open the link | §8.4.4; `.claude/skills/np-spike/SKILL.md`; in this pull request |
| RUL-p1090-4 | **Rebuild it** (*the recommendation*). Chosen over deciding for each spike, and over writing a spike's code to be merged | A spike's code stays in the spike. A work package plans and builds the feature with its own tests and clauses, and uses the spike's stored results as a reference | §8.4.4; `.claude/skills/np-spike/SKILL.md`; in this pull request |
| RUL-p1090-5 | **"You decide, I may propose"** (*the recommendation*). Chosen over spikes only at the author's request, and over a required spike for a risky plan | A planning session offers a spike where a decision rests on something that nothing has measured, and says what the plan would do for each answer. Nothing starts before the author approves it | §8.4.4; `np-plan/wp.md`; `np-plan/rulings.md`; in this pull request |
| RUL-p1090-6 | **One pull request per spike** (*the recommendation*). Chosen over pushing to `main` there, and over one pull request for the brief and one for the result | The approved brief is the branch's first commit, so the history shows that the marks came before the results. The author confirms the verdict by merging | §8.4.4; `.claude/skills/np-spike/SKILL.md`; in this pull request |
| RUL-p1090-7 | **"Ask me for each spike"**. Chosen over models fixed by the size (*the recommendation*) and over Opus 5.6 for everything | The skill recommends a model and an effort for the run, the review and the check, and the author chooses them for each spike | §8.4.5; `.claude/skills/np-spike/SKILL.md`; in this pull request |
