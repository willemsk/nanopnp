---
id: REV-32
title: Old store entries are neither migrated nor removed
area: interface
severity: low
status: fixed
ruling: §8.2.18 T2
---

# REV-32 — Old store entries are neither migrated nor removed

*Area:* interface. *Severity:* low. *Found:* PR #38 (WP17).

**Measured.** Entries written under an earlier schema stay in the store, unread and unremoved.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** (§8.2.18 T2): owned by the project-folder package: the library lists entries of an older schema and removes them on request.

**Placed** (§8.2.31 AG1, 3 November 2026): WP5.08, the frame and the project folder, in its library step.

**Fixed** in WP5.08: `Store.stale` lists each entry of an older version of a schema a stage writes now, never a newer one, and `Store.remove` deletes them; `nanopnp store prune [--remove]` prints the count and size. The workbench offers it in a later package.
