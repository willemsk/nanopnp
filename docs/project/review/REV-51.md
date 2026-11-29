---
id: REV-51
title: A redundant reopen and resolve in WP34's walk
area: performance
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-51 — A redundant reopen and resolve in WP34's walk

*Area:* performance. *Severity:* low. *Found:* PR #72 (WP34), a review finding not acted on.

**Measured.** A case is reopened and resolved where the resolved case is already at hand.

**Resolved.** WP46 D6: `ReopenedRun` carries its `ResolvedCase`, and the CLI's identity reads it instead of resolving the case again.
