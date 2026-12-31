---
type: Numerical Result
title: Reactions at real rates, and rest at a sharp rim
description: What spike 2026-12-fd-13 found on solving mass-action reactions inside the model of one free energy with ion friction. Newton does not notice them, rates must be written in activities, and a reaction's affinity at rest does not converge at a pore's sharp rims.
tags:
- numerics
- reactions
- electrolyte
sources:
- id: spike
  resource: https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-13-real-rate-reactions
  title: Spike 2026-12-fd-13-real-rate-reactions
- id: report
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-13-real-rate-reactions/report.md
  title: Its report, with every number and its limits
- id: check
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-13-real-rate-reactions/check.md
  title: Its independent check
generated:
  by: claude-code/0.11.0
  at: '2026-12-31T00:00:00Z'
---

## Reactions at real rates, and rest at a sharp rim

Spike 2026-12-fd-13 solved a one-proton buffer, further species, the friction between Na⁺ and Cl⁻ and four
reactions as one system, on a cylinder and on ClyA, between equal reservoirs. [verified][^spike]

- **Newton does not notice the reactions**, up to 10⁴ times the published rates, and a step costs 1.07 times one
  without them. Equal iteration counts say little, because the damping starts at 0.2; the check's cold solves at
  10⁶ times the rates are the stronger evidence.
- **Rates are written in activities.** Written in concentrations, the fluid is not at equilibrium at rest (an
  affinity up to 0.28 RT), while the currents under bias hardly move.
- **A gate on the largest affinity at rest over the whole fluid trips on a sharp rim.** At the pore's rims one
  reaction's affinity is 0.40 RT on the working mesh and grows as the mesh is refined, with or without the other
  reactions, while it falls with the mesh in the lumen's core. The check reads it as the field's singularity at
  a sharp edge, which the spike did not test.

[^spike]: [Spike 2026-12-fd-13-real-rate-reactions](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-13-real-rate-reactions), report and check.
