---
type: Numerical Result
title: A finite difference of an atomic charge
description: Why the derivative of a solved quantity with respect to one atom's charge needs no moving mesh, what one adjoint map of the charged ClyA pore costs, and the three traps a central difference of a charge runs into, as spike 2026-12-fd-10 measured them.
tags:
- numerics
- charge
- adjoint
sources:
- id: spike-10
  resource: https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-10-charge-sensitivity
  title: Spike 2026-12-fd-10, the charge-sensitivity map
- id: spike-10-report
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-10-charge-sensitivity/report.md
  title: Its report, with every number and its limits
- id: protonation
  resource: src/nanopnp/charge/protonation/base.py
  title: The net charge's tolerance
- id: newton
  resource: src/nanopnp/numerics/newton.py
  title: The damped Newton's initial damping
generated:
  by: claude-code/0.8.0-alpha.10
  at: '2026-12-27T00:00:00Z'
---

## A finite difference of an atomic charge

Spike 2026-12-fd-10 built the derivative of the current, of the cation's transport number and of the
flow with respect to each of the 53,760 charged atoms of ClyA (PDB 2WCD, the fragment of spike
2026-12-fd-8), and checked it against the program's own solves. Four of its findings outlive it.
[verified][^spike]

### The outline does not move with the charge

The pore's outline comes from the atoms' positions and radii and never from their charges, so no
mesh, no geometry and no boundary depends on `q_a`. The deposited fixed charge is therefore exactly
linear in each atomic charge — measured per atom to 1.2 × 10⁻¹⁵ of the largest coefficient — and the
derivative of a solved quantity `J` is

`dJ/dq_a = λᵀ (∂R/∂ρ) b_a`,

with `λ` the adjoint of `J` and `b_a` the density that one unit of charge on atom `a` deposits. One
adjoint solve per quantity gives every atom's number; no shape derivative and no remeshing is
involved. A map of the whole structure agrees with central differences of the program's own solves
to 1.8 × 10⁻⁸ of the gradient's size in 52 of 54 tested directions.

### What a map costs

The Jacobian, its factorisation and `∂R/∂ρ` are built once and shared between quantities, so each
further quantity adds only its own adjoint solve and its pass over the atoms. On the pore's working
mesh (14,011 elements) one warm Newton solve took 28.4 core-seconds and the maps cost 7.0 s for the
current, 10.1 s for the transport number, 2.8 s for the flow and 7.0 s for the indicator route's
current, over a shared projection of 3.6 s: **0.83 of a solve for the first three and 1.07 for all
four.** On the fine mesh (44,989 elements) the same four come to 0.68 of a solve, because the solve
grows faster than the adjoint. A single map of a single quantity, which is what a cost mark usually
times, is 0.37 of a solve and understates the work by more than half.

### Three traps of the difference quotient

- **The pipeline refuses a fractional net charge.** `Q_NET_TOLERANCE_E` in
  `src/nanopnp/charge/protonation/base.py` is 10⁻⁶ e, and a structure whose net charge is not that close
  to a whole number is rejected. Perturbing one residue by a fraction of an elementary charge
  therefore needs the tolerance raised in the process, which no case file can do; the spike patched
  it from a script of its own and recorded the patch in its manifest. A script now has to patch the name in
  two modules: `charge/protonation/registration.py`, which checks the charge, and `base.py`, whose value
  goes into the stage's key.
- **The damped Newton returns a fifth of a small difference.** `initial_damping` is 0.2
  (`src/nanopnp/numerics/newton.py`), so the first step takes a fifth of its increment. When the
  perturbation's response is already inside `rtol`, the solve stops there and the difference between
  the two states is a fifth of the true one. A finite difference of a charge needs `rtol` well below
  the response it measures; the spike ran every solve at 10⁻¹¹ and checked the diagnostic again at
  10⁻¹³.
- **A weak direction cannot be resolved by halving the step.** The central difference of the
  reaction-flux current carries a truncation that falls as `f²` while the solves' own noise, about
  10⁻¹² of the current, grows as `1/f` in the quotient, so its error settles at a few 10⁻⁶ of the
  gradient wherever the gradient nearly vanishes. Halving twice more does not help. Fitting
  `c(f) = g₀ + a f² + b f⁴` to the quotients by least squares, weighted by `f²`, removes both leading
  terms and brings the measured disagreement at two such residues from 5.1 × 10⁻⁶ to 3.6 × 10⁻⁷. The
  indicator route is a thousand times quieter in the same comparison, so a derivative checked through
  it needs no extrapolation.

[^spike]: Spike 2026-12-fd-10, merged 27 December 2026, 4.76 core-hours; its numbers are
    `results/marks.json` and `results/map-base.json` of the spike's folder, and an independent check
    in the same folder reproduced them from a clone of its own.
