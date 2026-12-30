---
id: REV-12.01-4
title: "The out-of-date mark does not name a run of an earlier solver"
area: workbench
severity: medium
status: open
ruling: 'none; the rest of finding 2 of the code review of WP12.01, 30 December 2026'
---

# REV-12.01-4: a run of the earlier solver still reads as up to date

*Area:* workbench. *Severity:* medium. *Found:* [the review of WP12.01's build](../../code_reviews/wp12.01-2.md),
finding 2.

A run solved before WP12.01 keeps its case's hash, while an unset `numerics.log_variables` now means logarithms where
the flow is solved. The review fixed `standing`, so that such a run no longer stands for its study. `Project.runs.stale`
still calls it up to date, because §5.3.5 defines the mark by the models' values alone (`api/project/runs/runs.py`). The
workbench and `nanopnp`'s list therefore show no mark on a run whose water flow at 0 mV may be false.

*Recommendation:* have the mark also name a run of an earlier solver, in a chore, because it needs a line of its own in
the workbench and in the command line's list, and a change to §5.3.5.
