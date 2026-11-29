---
id: REV-50
title: _inner_wall_nm re-implements innermost_crossings
area: process
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-50 — _inner_wall_nm re-implements innermost_crossings

*Area:* process. *Severity:* low. *Found:* PR #72 (WP34), a review finding not acted on.

**Measured.** `_inner_wall_nm` repeats the logic of `innermost_crossings`.

**Resolved.** WP46 item 9: `tests/tier2/test_axis_weight_order.py` samples the wall through `innermost_crossings`, the top plane taken 1e-9 nm inside the half-open rule; the old loop and the helper agree to 4.4e-16 nm at the 2,840 other samples.
