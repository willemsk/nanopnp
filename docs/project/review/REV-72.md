---
id: REV-72
title: A supplied field's rule order travels beside its source as a second argument
area: coupling
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-72 — A supplied field's rule order travels beside its source as a second argument

*Area:* coupling. *Severity:* low. *Found:* PR #89 (WP41), the `/wp-ship` review at `d704e84`.

**Measured.** WP41 D2 threads `fixed_charge_rule_order` beside `fixed_charge` through
`single_rung`, `default_ladder`, `CoupledModel` and `PoissonModel`. PHY-19's one-rule NOTE then
holds only where every caller passes both: a caller passing `fixed_charge=field.assemble(scales)`
alone silently returns to NGSolve's order-3 estimate. `test_charge_quadrature.py` checks the call
sites in `physics/models.py`, not their callers.

**Fixed.** The author left the choice to the maintainers (WP42), and the charge object now carries its rule. `FixedCharge` (`numerics/measures.py`) is a density and a required `rule_order` (`None` being NGSolve's estimate, written out at the call site); `ChargeField` and `DepositedCharge` return it from `fixed_charge_C_m3()` and `assemble(scales)`, `default_ladder(fixed_charge_field=)` ramps it with `scaled()`, and the models' `fixed_charge_rule_order` argument is gone. A bare density is refused with a `TypeError` by both models that take one, since `Expression` is `Any` and the type checker cannot. The tier-2 benchmarks that pass an analytic or deposited density say `None` themselves. The first ruled fix (raise on a missing order) would have refused deposited charges and those benchmarks, whose estimate is deliberate.
