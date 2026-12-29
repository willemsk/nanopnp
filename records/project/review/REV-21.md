---
id: REV-21
title: numerics/linear.py imports scipy inside its functions
area: process
severity: low
status: declined
ruling: §8.2.8 H12
---

# REV-21 — numerics/linear.py imports scipy inside its functions

*Area:* process. *Severity:* low. *Found:* PR #4 (WP3), a convention decision for the author.

**Measured.** `numerics/linear.py` imports `scipy.sparse` and `scipy.sparse.linalg` inside
functions, which `CLAUDE.md`'s import rule did not exempt. `import scipy.sparse` costs about 260 ms.

**Declined.** `CLAUDE.md` exempts `scipy` beside `numpy`, for the same reason.
