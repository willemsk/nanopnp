---
id: REV-8.24-1
title: Restoring a solved state for the section currents logs the run's mesh warning again, which the workbench counts as a problem
area: workbench
severity: low
status: open
ruling: none; owned by WP8.24's build or its review; found by WP8.24's item 12
---

# REV-8.24-1: a restored state's warning counted as a new problem

*Area:* workbench. *Severity:* low. *Found:* WP8.24's item 12, whose browser suite under `-n 3` failed
`test_ver112_k_the_tables_are_bottom_tabs_in_analysis_alone_and_another_suite_opens_queue` with the tab
*Problems1* after another test on the same server had drawn a section plot with its current.

`RunResult.section_currents` restores the run's state through `post/export.py:restored`. On the `solved` fixture the
first restore logs `mesh/generate.py:_warn_if_coarse`'s warning, "The wall size 0.2500 nm is coarser than
lambda_D/5", which the run already recorded when it was solved; the workbench's log counts it as a new problem, and
a reset of the shared test server does not clear it. The restore therefore seems to pass through the mesh generator,
so a restore may also cost a remesh on a large case. `RunResult.fields` takes the same path where a run's fields file
is not yet written.

*Recommendation:* find why a restore reaches `generate` rather than reading the stage-6 artefact; if it must, log the
warning only for a run being solved. Until then the browser smoke test draws the section plot without its current.
