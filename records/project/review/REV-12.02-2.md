---
id: REV-12.02-2
title: "A run from before WP12.01 is reported as not reproduced on its keys alone"
area: software
severity: low
status: open
ruling: 'none; older code, left by the code review of WP12.02, 31 December 2026'
---

# REV-12.02-2: a case that states the old logarithm default still reads as a drift

*Area:* software. *Severity:* low. *Found:* [the review of WP12.02's build](../../code_reviews/wp12.02-2.md), by reading;
not run.

A study's or a sweep's run from before WP12.01 states `numerics.log_variables: false` in its case, which its hash left
out. `_restated` (`api/reproduce.py`) excuses the stated `density_continuity: false` only, so the keys of the case, the
quantities and the report of such a run can read as drifts although the numbers agree.

*Recommendation:* have `_restated` leave out that key as well, or say in the changelog that such runs are not reproduced.
