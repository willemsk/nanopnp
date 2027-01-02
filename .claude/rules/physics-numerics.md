---
paths:
  - "src/nanopnp/physics/**"
  - "src/nanopnp/numerics/**"
  - "src/nanopnp/solve/**"
  - "src/nanopnp/post/**"
  - "src/nanopnp/materials/**"
  - "src/nanopnp/charge/**"
  - "src/nanopnp/mesh/**"
  - "src/nanopnp/validation/**"
  - "src/nanopnp_dev/**"
  - "data/corrections/**"
  - "tests/tier2/**"
  - "tests/tier3/**"
---

## Physics ground rules

- **Corrections are data, not code.** Fitted parameters live in `data/corrections/*.yaml`; adding a
  new electrolyte must never require editing solver code.
- **Classical PNP-NS is a configuration, not a separate code branch.** Every correction is
  independently switchable, and disabling a correction selects the `none` model rather than a
  separate branch.
- **Deviations from the validated model stay behind an opt-in flag (default off)** until verified
  against COMSOL (for example, the dielectric-gradient body force, mollified distance field, or an
  extra mobility correction).
- **Mean concentration and wall distance definitions.** `⟨c⟩` is the unweighted mean `(1/n)Σcᵢ`, not
  the ionic strength (they coincide only for a symmetric 1:1 salt). Wall distance `d` is the
  distance to the nearest **pore** boundary; the membrane is excluded.
- **Einstein holds only at infinite dilution.** `D_i/μ_i` drifts upward with concentration—to
  `1.21–1.67 × kT/e` for Na⁺ and `1.13–1.28 × kT/e` for Cl⁻ between `0.15 M` and `3 M`. Never assert
  `D_i/μ_i = kT/e` at finite concentration (VER-05, PHY-14). Likewise, Poisson–Boltzmann is not
  equivalent to "PNP at zero bias" (PHY-24).
- **Exact wall-function and steric signs.** The ion wall function is `1 − exp(−6.2(d̄ + 0.01))`
  (plus sign, `6.2 nm⁻¹`); the viscosity wall function uses a minus sign. Steric `β_i` enters the
  flux bracket with `+`, and the entire bracket is negated—flipping the sign diverges.

## Numerics rules

- **Assert rather than hope.** Gate every numerical invariant explicitly: charge conservation,
  packing fraction `< 1` where the model has the steric flux (PHY-06), concentration positivity at
  every Newton iterate, and mesh quality
  (`min SICN > 0.3` and `min gamma > 0.3`, checked independently; `SICN ≤ 0` indicates an inverted
  element, §5.2.2). Any gate failure must abort with a diagnostic naming the gate, quantity, and
  location (QR-12). Never return a plausible wrong number.
- **Axisymmetric quadrature.** Use integration order `≥ 3` on every form containing `1/r` (VER-07);
  order 2 samples `r = 0` and produces `NaN`.
- **Current extraction.** Never compute ionic current from a cross-section integral of the CG flux.
  Use the indicator form or the variational reaction flux, and cross-check both (FR-23, QR-04;
  `knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md`).
- **Check NGSolve traps first.** Read
  `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md` before changing assembly or
  solvers—zero/NaN Jacobians and `Set` silently zeroing fields fail without raising errors.
- **Newton convergence criterion (NUM-16).** Test convergence using the field-wise relative update
  of the undamped Newton direction, or the residual reaching its absolute floor. Never count a
  forced step towards the update criterion, never use a residual-only criterion (it breaks warm
  starts), and never accept a step that increased the residual as converged.
- **Continuation and warm starts.** Reach stiff cases through continuation rather than a cold solve
  (FR-17), and warm-start parameter sweeps from a converged neighbour.
- **Record stabilisation with every result.** COMSOL ran with streamline and crosswind stabilisation
  enabled; results cannot be compared fairly until stabilisation modes match (§6.4, §7.4).
