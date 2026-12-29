---
id: REV-33
title: writable_formats assumes the extra's floor
area: interface
severity: low
status: declined
ruling: §8.2.9 I3
---

# REV-33 — writable_formats assumes the extra's floor

*Area:* interface. *Severity:* low. *Found:* PR #38 (WP17), a review finding not applied.

**Measured.** `density/grid.py`'s `writable_formats()` reports `mrc` writable wherever
GridDataFormats imports, which holds only at the extra's floor, 1.2, and above.

**Declined.** The extra's floor is GridDataFormats 1.2, at which `mrc` is writable, so the report holds wherever the extra is installed (§8.2.9 I3).
