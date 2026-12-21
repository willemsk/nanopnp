---
type: Ruling Record
title: "8.2 p950: The workflow on Opus 5.6 and Sonnet 5.6, and a session may start a chore, agreed 21 December 2026"
description: "Records the author's rulings at the chore of pull request 950: every role that ran on Opus 5.5 or Sonnet 5.5 runs on Opus 5.6 or Sonnet 5.6, and /np-chore and /np-adopt no longer carry disable-model-invocation, so a session acting for the author may start them."
---

#### 8.2 p950: The workflow on Opus 5.6 and Sonnet 5.6, and a session may start a chore, agreed 21 December 2026

On 21 December 2026 the author said that Opus 5.6 and Sonnet 5.6 had just been released and asked for the workflow's
models to move to them. A session asked to do it as a chore could not start `/np-chore`, which carried
`disable-model-invocation` (§8.2.57 BG6), and handed back. The author then ran `/np-chore` with the words "bump workflow
model names Opus 5.5 → Opus 5.6 and Sonnet 5.5 → Sonnet 5.6 Also remove the restriction on model invocation for parts of
the workflow." The two skills that carried the restriction were `np-chore` and `np-adopt`; the session lifted it on both.
The instruction named both changes. The review found that a session could then start a take-over, which runs a
contributor's tests on the push gate and pushes a branch; the session put it to the author in one `AskUserQuestion`
call offering a take only on the author's own word (recommended), a take any session acting for the author may decide,
and a review item for later. The author took the recommendation.

The Claude API skill bundled with Claude Code 2.1.354 lists `claude-opus-5-6` and `claude-sonnet-5-6` as current models,
and gives `medium` as the default effort of both, where Sonnet 5.5's was `high`.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p950-1 | **Every role that ran on Opus 5.5 runs on Opus 5.6, and every role that ran on Sonnet 5.5 runs on Sonnet 5.6**, at the same effort. Fable 5.2 and Haiku 5.5 stay. WP6.04's three blind designers keep the models its plan named. Every agent still names its effort, because both new models default to `medium` | Agent files that name `opus` or `sonnet` by alias need no change; the knowledge base's probes of Opus 5.5 and Sonnet 5.5 stay as the records they are | §8.4.5; §8.4.4's chore bullet; §8.3's note on Fable's cost; in this pull request |
| RUL-p950-2 | *Its take is narrowed by RUL-p950-3.* **`/np-chore` and `/np-adopt` drop `disable-model-invocation`**, so a session acting for the author, such as a parent session that asks a child for a chore, may start them through the Skill tool. Each skill's description still limits it to a request that names a chore, or an outside pull request to review or take, and never to one mentioned in passing. This sets aside the consequence of §8.2.57 BG6 that only the author starts a chore | A session started by another can carry a chore to its draft and ready pull request without the author typing the command; the author still merges | §8.4.4's chore bullet and outside door; in this pull request |
| RUL-p950-3 | **A session starts `/np-adopt <pr> take` only when it passes on the author's own message that names the pull request and says to take it** (*the recommendation*); a review, which edits nothing, it may start when asked by name (RUL-p950-2) | A take-over, which runs the contributor's tests on the push gate and pushes a branch, still waits for the author's word | §8.4.4's outside door; `np-adopt`'s description; in this pull request |
