---
id: REV-02
title: cli/errors.py was a re-export nothing imported
area: coupling
severity: low
status: fixed
ruling: '[WP37](../../plans/phase-4/wp37-cycle-cuts-exit-codes-backend-guard.md)'
---

# REV-02 — cli/errors.py was a re-export nothing imported

*Area:* coupling. *Severity:* low. *Found:* WP37's shipping review (PR #80).

**Measured.** WP37 D9 kept `cli/errors.py` as a re-export of `core/errors.py`, and no module of
`src/` or `tests/` imported it, against D10's "no shim at an old path".

**Resolved.** The module is removed; `core/errors.py` is the exit table's one home (IF-01: an
internal path is not API). `CHANGELOG.md` lists the removal.
