---
id: REV-36
title: The gmsh session stops a caller's logger
area: interface
severity: low
status: fixed
ruling: '[WP39](../../plans/phase-4/wp39-backend-registries.md)'
---

# REV-36 — The gmsh session stops a caller's logger

*Area:* interface. *Severity:* low. *Found:* PR #47 (WP23), a review finding not fixed.

**Measured.** `_session` calls `gmsh.logger.stop()` in a session it borrowed. No caller in the
repository holds a logger.

**Resolved.** WP39 D11: a borrowed session leaves the caller's logger untouched; `start()` and `stop()` are only called for sessions owned by nanopnp.
