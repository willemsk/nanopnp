---
id: REV-67
title: Public registration functions for backend registries (MOD-11)
area: interface
severity: low
status: deferred
ruling: '§8.2.18 T3; §8.2.46 AV5; §8.2.49 AY2; §8.2.53 BC5; §8.2.62 BL8, BL9: ruled, one registrar; WP6.17, the installed packages'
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

**Proposed** (WP6.09, 26 November 2026; [the kernel's design](../../design/kernel.md), *Installed packages*): one public
registrar handed to each entry point of the group `nanopnp.extensions`, the registries behind it private. The
installed packages' package settles it.

**Ruled** (§8.2.62 BL8, 27 November 2026): one registrar, as proposed; `register_model` and `registered_models` leave
`nanopnp.PUBLIC` for it. WP6.17 builds it, and its plan says whether a script may take the registrar.
