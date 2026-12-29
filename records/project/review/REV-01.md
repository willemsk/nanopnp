---
id: REV-01
title: TOL_NM's home loaded pydantic and yaml
area: performance
severity: low
status: fixed
ruling: '[WP37](../../plans/phase-4/wp37-cycle-cuts-exit-codes-backend-guard.md)'
---

# REV-01 — TOL_NM's home loaded pydantic and yaml

*Area:* performance. *Severity:* low. *Found:* WP37's shipping review (PR #80).

**Measured.** WP37 D6 moved `TOL_NM` into `geometry/profile.py`, which imports pydantic and yaml
at module scope. A bare `import nanopnp.mesh.primitives` rose from 71 ms on `a346419` to 179 ms,
and `nanopnp.geometry.analyte` to 151 ms (`python -X importtime`, warm cache). The CLI and GUI
entry points were unaffected, because they load pydantic anyway.

**Resolved.** `TOL_NM` lives in `geometry/tolerance.py`, which imports nothing: 62 ms and 54 ms.
