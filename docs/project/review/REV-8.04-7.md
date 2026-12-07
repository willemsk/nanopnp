---
id: REV-8.04-7
title: A write from a tab whose project is out of date still acts on the project another tab opened
area: interface
severity: medium
status: open
ruling: none; found by np-reviewer at WP8.04's review, left to the author
---

# REV-8.04-7: A stale tab's project-scoped write acts on the other tab's project

`src/nanopnp/gui/workbench/frame.py:191`. The review fixed the workspace save: each save sends the root of the
project the page laid out, and `save_workspace` refuses a save for any other project. A reset, a project setting, an
import or an open-item write from a tab whose project is out of date still acts on the project another tab opened.

*Recommendation:* the page sends its root with each `frame` write that acts on the project, and `_project(context)`
refuses a mismatch. `open-project`, `new-project` and user settings stay unchecked.
