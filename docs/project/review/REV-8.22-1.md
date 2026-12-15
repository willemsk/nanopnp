---
id: REV-8.22-1
title: The history's cost in time and memory
area: interface
severity: low
status: open
ruling: 'found by the review of WP8.22 (finding 6, a nit), left to the author because one step per write and the 1,000-step limit are the plan''s ruled design (D1, D8); the reviewer recommends a follow-up that also bounds the history by bytes and skips the reading for writes that can never make a step'
---

# REV-8.22-1: The history's cost in time and memory

*Area:* interface. *Severity:* low. *Found:* WP8.22's package review, finding 6
([the report](../../code_reviews/wp8.22-2.md)).

Each recorded write reads every tracked file twice under the project's lock (`src/nanopnp/gui/workbench/history.py`,
`Recording`), and a step keeps whole files' bytes, so 1,000 steps over a large `results.yaml` hold much memory. It is a
cost, not a wrong answer. D1 and D8 of [the plan](../../plans/phase-8/wp8.22-undo-and-redo.md) rule one step per write
and a limit of 1,000 steps.

*Recommendation:* a follow-up bounds the history by bytes as well as by steps, and skips the reading for the frame's
window-only writes (`open-item`, `save-workspace`, `setting`), which can never make a step.
