---
type: Numerical Result
title: Calcium chloride with friction between the ions needs its measured activity
description: What spike 2026-12-fd-15 found when the model with friction between the ions took calcium chloride. The friction turns negative with the steric term's activity, an activity added as a function of the ionic strength is not convex, and both depend on the ions' size.
tags:
- electrolyte
- activity
- friction
sources:
- id: spike
  resource: https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-15-cacl2-friction
  title: Spike 2026-12-fd-15-cacl2-friction
- id: report
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-15-cacl2-friction/report.md
  title: Its report, with every number and its limits
- id: check
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-15-cacl2-friction/check.md
  title: Its independent check
generated:
  by: claude-code/0.11.0
  at: '2026-12-31T00:00:00Z'
---

## Calcium chloride with friction between the ions needs its measured activity

Spike 2026-12-fd-15 took the friction coefficients of CaCl₂ from the tables of Haase and Richter, up to
3 mol/L, and solved a charged and an uncharged cylinder. Nothing was compared with a measured pore. [verified][^spike]

- **The measured activity has to come with the coefficients.** With it, the friction is positive at every row and
  the model solves. With the steric term's activity and ions of 0.5 nm, the friction between the ions is negative
  from 0.9 mol/L. With ions of 0.46 nm or smaller, or an ideal activity, it is not.
- **An activity added to the steric term as a function of the ionic strength is not convex** above
  0.98 mol/L of Ca²⁺, and aborts on the charged pore. One that replaces the steric term is convex and solves (the
  check's, on one mesh; it has no packing limit).
- **Friction raises the current of the charged pore** by 8.7 % at 0.1 mol/L and 0.4 % at 1 mol/L.
- **Without friction the measured activity spoils the salt's diffusion**: the salt's diffusion coefficient falls
  to 0.62 to 0.69 of the measured one.
- **The ions' size, the permittivity, the viscosity, the density and the wall functions are NaCl's**, as
  stand-ins.

[^spike]: [Spike 2026-12-fd-15-cacl2-friction](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-15-cacl2-friction), report and check.
