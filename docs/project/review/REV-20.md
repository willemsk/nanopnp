---
id: REV-20
title: The desktop shell has no multiprocessing.freeze_support
area: process
severity: low
status: wontfix
ruling: §8.2.18 T1
---

# REV-20 — The desktop shell has no multiprocessing.freeze_support

*Area:* process. *Severity:* low. *Found:* CODE_REVIEW_003 (PR #49), *Leads not investigated*.

**Measured.** No `multiprocessing.freeze_support()` exists in `src/`. It is needed when the frozen
shell spawns children on Windows.

**Resolves it.** Phase 5, which makes the shell the bundle's executable (QR-10).

**Ruled** `wontfix` (§8.2.18 T1): no frozen executable remains once the bundle leaves (§8.2.17 S12).
