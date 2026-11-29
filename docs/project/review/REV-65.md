---
id: REV-65
title: The Windows bundle exposes no mesh command
area: interface
severity: low
status: wontfix
ruling: §8.2.18 T1
---

# REV-65 — The Windows bundle exposes no mesh command

*Area:* interface. *Severity:* low. *Found:* PR #34 (WP16), open question 2; verified open at
`5559c7e`.

**Measured.** The bundle carries no `nanopnp mesh`; WP16 left it a GUI item unless the author ruled
otherwise.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** `wontfix` (§8.2.18 T1): no bundle; the command line installs with the package everywhere.
