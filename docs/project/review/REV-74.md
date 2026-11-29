---
id: REV-74
title: An untested raise in the force extension carries a coverage pragma
area: verification
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-74 — An untested raise in the force extension carries a coverage pragma

*Area:* verification. *Severity:* low. *Found:* PR #91 (WP42 review pass).

**Measured.** forces.py `_mean_square` (line 350) refuses a missing boundary under `# pragma: no cover - missing boundary in mesh`; no test reaches it, so the gate that names the boundary is outside the 100 % diff-cover claim (VER-72 f).

**Fixed.** The author ruled the test is written (WP42): `test_num28_check_extension_names_a_boundary_the_mesh_does_not_have` reaches the raise through `check_extension`, and the pragma is gone.
