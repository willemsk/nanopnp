---
id: REV-42
title: pnp carries inert flow keys
area: interface
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-42 — pnp carries inert flow keys

*Area:* interface. *Severity:* low. *Found:* PR #53 (WP26).

**Measured.** The `pnp` model accepts `variable_density` and `inertia` as given, though without flow
they do nothing.

**Resolved.** WP42 D5: `pnp` model restricts `variable_density` and `inertia` switch sets to `(False,)`; schema moves to `nanopnp/case/v0.6`.
