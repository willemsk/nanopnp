---
id: REV-55
title: Per-stage mkdtemp fallbacks
area: interface
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-55 — Per-stage mkdtemp fallbacks

*Area:* interface. *Severity:* low. *Found:* PR #43 (CR-1 to CR-17), left as they were.

**Measured.** Some stages fall back to `mkdtemp` for scratch rather than the store's workspace.

**Resolved.** WP46 D4: the ten per-stage fallbacks and their `WORKSPACE_DIRNAME` copies are removed; `pipeline/run.py`'s store scratch, `cli/export.py`'s staging and the shell's probe stay.
