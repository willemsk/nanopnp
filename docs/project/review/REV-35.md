---
id: REV-35
title: _second_crossings loops in Python
area: performance
severity: low
status: post-1.0
ruling: §8.2.9 I3
---

# REV-35 — _second_crossings loops in Python

*Area:* performance. *Severity:* low. *Found:* PR #46 (WP22).

**Measured.** The second-crossing search iterates in Python where it could be vectorised.

**Post-1.0.** A saving no gate needs (§8.2.9 I3).
