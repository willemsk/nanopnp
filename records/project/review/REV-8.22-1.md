---
id: REV-8.22-1
title: The history's cost in time and memory
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 14, as recommended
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

*Fixed:* WP8.19's item 14. The history keeps at most 10⁹ bytes of files beside its 1,000 steps, the oldest going first
and the newest always kept (RUL-8.19-7), and the writes of the window's own keys (the layout, a setting, the item
open) read no tracked file.
