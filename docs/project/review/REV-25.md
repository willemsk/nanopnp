---
id: REV-25
title: A post stage run without a solve writes scratch to the default store
area: interface
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-25 — A post stage run without a solve writes scratch to the default store

*Area:* interface. *Severity:* low. *Found:* PR #24 (WP10).

**Measured.** A library caller invoking `QoIStage` or `ReportStage` with no upstream `solve` sends
its scratch to the process-default store root.

**Resolved.** WP46 D4: `io/workspace.py` `scratch_directory` refuses a stage constructed without `workspace`, naming the argument; the stage writes into the workspace it was given.
