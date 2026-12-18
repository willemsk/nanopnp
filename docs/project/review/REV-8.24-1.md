---
id: REV-8.24-1
title: The browser suite's section smoke test with its current on leaves a problem, cause not found
area: workbench
severity: low
status: open
ruling: none; owned by WP8.24's build or its review; found by WP8.24's item 12
---

# REV-8.24-1: a problem left by the section current in the browser suite

*Area:* workbench. *Severity:* low. *Found:* WP8.24's item 12, whose browser suite under `-n 3` failed
`test_ver112_k_the_tables_are_bottom_tabs_in_analysis_alone_and_another_suite_opens_queue` with the tab
*Problems1* after another test on the same server had drawn a section plot with its current.

*The first diagnosis does not hold* ([the review](../../code_reviews/wp8.24-2.md), finding 8). The item blamed a
restore for logging `mesh/generate.py:_warn_if_coarse`'s warning again. That warning is logged once, by
`mesh/stage.py:_generate`, while `boot("solved")` solves the run. `RunResult.section_currents` reads the stage-6 mesh
through `deployed_mesh`; probed in the booting process and in a fresh one, it logged nothing, left
`Project.problems()` empty and changed no project file but the store's `last-read` marks. The Problems list comes
only from `project.problems()` and `builds.refusals`, never from a log record, so no warning can become *Problems1*.
What caused it is not found, and finding it needs a browser.

*Recommendation:* on one shared server, run the section smoke test with `current` on and then `test_ver112_k_...`,
and read the problem's item and message from `frame/problems`. Turn the smoke test's `current` back on once the cause
is fixed.
