---
id: REV-38
title: gmsh.model.remove() can mask the error it follows
area: interface
severity: low
status: fixed
ruling: '[WP39](../../plans/phase-4/wp39-backend-registries.md)'
---

# REV-38 — gmsh.model.remove() can mask the error it follows

*Area:* interface. *Severity:* low. *Found:* PR #47 (WP23), a review finding not fixed.

**Measured.** The cleanup's `gmsh.model.remove()` can raise over the error that triggered it.

**Resolved.** WP39 D11: `_session` runs each cleanup step in sequence; if an exception is active, cleanup failures are logged at WARNING and added via `add_note`, never masking the original exception.
