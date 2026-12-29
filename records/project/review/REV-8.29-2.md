---
id: REV-8.29-2
title: The warning of an axis that no warm start crosses is written in solver words
area: interface
severity: low
status: fixed
ruling: none; WP8.19's item 5, as recommended
---

# REV-8.29-2: the warning of an axis that no warm start crosses is written in solver words

*Area:* interface. *Severity:* low. *Found:* WP8.29's review of part 2
([the report](../../code_reviews/wp8.29-3.md)), by reading, in older words.

A sweep's plan warns where an axis varies what a warm start cannot cross (`_warnings`, `src/nanopnp/sweep/plan.py`).
The warning speaks of coefficient vectors, function spaces and Newton. The command line has always printed it, and since
that review's fix Sweep's *Plan* lists it too, so a user of the workbench reads it for an axis of models.

*Recommendation:* say in plain words that each value of the axis is solved from scratch, and how many points that makes
the slow ones.

*Fixed:* WP8.19's item 5. The warning says that each value of the axis is solved from scratch, and how many points of the
sweep start with no neighbour.
