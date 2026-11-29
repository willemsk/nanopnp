---
id: REV-79
title: The exclusion shell raises a bare ValueError for a NaN ring coordinate
area: numerics
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-79 — The exclusion shell raises a bare ValueError for a NaN ring coordinate

*Area:* numerics. *Severity:* low. *Found:* PR #91 (WP42 review pass).

**Measured.** `geometry/region.py` rewrote its gate to `if not lowest >= h_c_nm`; with NaN `lowest`, `near` is empty and `near[:, 1].min()` raises `zero-size array to reduction operation minimum`, not a `RegionGateError` naming the gate, quantity and location (QR-12).

**Fixed.** Fixed by a finiteness check at the top of `exclusion_shell` (WP42) rather than a guard on the empty ring: the inner path is not reachable from a profile, because a NaN vertex is stopped earlier, by GEOS (`Points of LinearRing do not form a closed linestring`) or by the edge-distance gate. The check raises `RegionGateError` naming the vertex, for all of them (`test_ver59_a_non_finite_profile_coordinate_is_refused_naming_its_vertex`).
