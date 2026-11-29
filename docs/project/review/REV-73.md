---
id: REV-73
title: Cross-leaf inertness is not checked
area: physics
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-73 — Cross-leaf inertness is not checked

*Area:* physics. *Severity:* low. *Found:* PR #85 (WP42).

**Measured.** VER-71 probes single leaves from each model's base, but does not probe leaves rendered inert by another leaf's value (such as `variable_density` beside a `none` density correction, `dielectric_gradient_forces` beside no permittivity concentration fit, or wall distance with every wall part off).

**Fixed.** The author ruled both are refused (WP42, "Refuse both in checks.py"). `_check_switch_partners` (`pipeline/checks.py`) refuses `physics.variable_density: false` where the density correction applies no fit that varies the density, and `physics.dielectric_gradient_forces: true` where the permittivity correction applies no concentration fit, naming the leaf and its partner; SPECIFICATION PHY-22's NOTE states both. The wall-distance pair was already refused by PHY-22 (every wall part off) and is tested with the other two in `test_case_leaves.py`. The "Phase 5 (§8.2.9 I3)" cite in the earlier text was wrong (that row covers REV-23 to REV-65).
