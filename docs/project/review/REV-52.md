---
id: REV-52
title: deviations and SolveReporting are off the stage protocol
area: interface
severity: low
status: fixed
ruling: §8.2.18 T2
---

# REV-52 — deviations and SolveReporting are off the stage protocol

*Area:* interface. *Severity:* low. *Found:* PR #79 (WP36).

**Measured.** The protocol declares `name`, `describe`, `key` and `run`; `deviations` and
`SolveReporting` stay conventions of some stages.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** (§8.2.18 T2): owned by the first shell package, library first: `deviations` and `SolveReporting` join the stage protocol as optional members.

**Placed** (§8.2.31 AG1, 3 November 2026): WP5.08, the frame, library step first.

**Fixed** in WP5.08: `ContributesDeviations` joins `SolveReporting` and `Forecastable` as a runtime-checkable optional member of `core.stages`, the walk tests each by `isinstance`, and VER-64 checks each member's signature.
