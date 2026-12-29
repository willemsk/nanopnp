---
id: REV-67
title: Public registration functions for backend registries (MOD-11)
area: interface
severity: low
status: fixed
ruling: '[WP6.17](../../plans/phase-6/wp6.17-the-installed-packages.md): one registrar, `nanopnp.Registrar`, the registries private (§8.2.62 BL8)'
---

# REV-67 — Public registration functions for backend registries (MOD-11)

*Area:* interface. *Severity:* low. *Found:* WP39 (PR #84); verified open at `WP39`.

**Measured.** WP39 added six internal registration functions across `mesh/meshers.py` and
`numerics/linear.py` (`register_mesher`, `registered_meshers`, `create_mesher`, `register_solver`,
`registered_solvers`, `create_solver`), matching `physics/stabilisation.py`. None are exposed in
`PUBLIC` (D12).

**Deferred.** Phase 5, evaluated with `MOD-11` and the extension point public surface ruling (§8.2.8 H2).

**Ruled** (§8.2.18 T3): with the composer phase and MOD-11.

**Placed** (§8.2.46 AV5, 20 November 2026): the composer's phase, with MOD-11.

**Placed** (§8.2.49 AY2, 22 November 2026): Phase 8, the composer.

**Placed** (§8.2.53 BC5, 24 November 2026): Phase 6's installed packages, after the kernel: an installed package declares its terms, corrections, shapes or solvers, and that package settles which registering names are public.

**Proposed** (WP6.09, 26 November 2026; [the kernel's design](../../../docs/design/kernel.md), *Installed packages*): one public
registrar handed to each entry point of the group `nanopnp.extensions`, the registries behind it private. The
installed packages' package settles it.

**Ruled** (§8.2.62 BL8, 27 November 2026): one registrar, as proposed; `register_model` and `registered_models` leave
`nanopnp.PUBLIC` for it. WP6.17 builds it, and its plan says whether a script may take the registrar.

**Fixed** (WP6.17, 30 November 2026; [the plan](../../plans/phase-6/wp6.17-the-installed-packages.md), D1): `nanopnp.Registrar`
is the one public type, handed to each entry point of the group `nanopnp.extensions`, with a door for each registry
a case key selects; `register_model` and `registered_models` left `nanopnp.PUBLIC`, and every registering function
stays internal. A script takes no registrar (RUL-6.17-1). A door for a shape, a charge form or a stage is
REV-6.17-1.
