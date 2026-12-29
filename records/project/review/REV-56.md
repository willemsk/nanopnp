---
id: REV-56
title: The geometry editor's simplicity check runs on the Qt thread
area: performance
severity: low
status: wontfix
ruling: §8.2.18 T1
---

# REV-56 — The geometry editor's simplicity check runs on the Qt thread

*Area:* performance. *Severity:* low. *Found:* CODE_REVIEW_003 (PR #49), *Leads not investigated*.

**Measured.** `gui/widgets/geometry.py`'s O(n²) `_check_simple` re-runs on every `_show_row`, 0.63 s
at 600 vertices. *Seed from refusal* and a rebuild drop unsaved edits without confirmation.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** `wontfix` for the Qt code (§8.2.18 T1). The workbench's Contour tool checks its edits off the interface's thread and asks before discarding one.

**Done** (WP5.17, item 9): the workbench's part. *Pore geometry* measures and seeds an edit in a child process
(`AssessProcess`) and asks before an unsaved edit goes.
