---
type: Numerical Result
title: A charge that follows the local pH, on ClyA
description: What spike 2026-12-fd-12 found when ClyA's titratable charge followed the local pH inside the solve, how large the choice of join to PROPKA's pKa values is against that effect, and what the charge stage has to hand to the solve.
tags:
- charge
- protonation
- electrolyte
sources:
- id: spike
  resource: https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-12-local-ph-charge
  title: Spike 2026-12-fd-12-local-ph-charge
- id: report
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-12-local-ph-charge/report.md
  title: Its report, with every number and its limits
- id: check
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-12-local-ph-charge/check.md
  title: Its independent check
generated:
  by: claude-code/0.11.0
  at: '2026-12-31T00:00:00Z'
---

## A charge that follows the local pH, on ClyA

Spike 2026-12-fd-12 regulated each titratable group of ClyA (PDB 2WCD, a fragment that lacks each chain's
first seven residues) by the pH at its charge, at 18 states of pH 7.5, 6 and 5, 0.05 to 1 M NaCl and ±100 mV,
with a 15 mM buffer at equilibrium. It compares models with each other and nothing with a measurement. [verified][^spike]

- **The solve takes it.** Newton converged at all 18 states from the fixed-charge solution in 5 to 7 iterations,
  a step costing at most 1.23 times one of a fixed charge. Classes of pKa 0.25 wide serve as well as 0.02 wide.
- **Regulation matters at low salt.** Against each group's average charge at the reservoir's pH, the cation's
  share of the salt's current moved by up to 0.055 (limit 0.015) at 2 of 18 states, both at 0.05 M. This holds
  with the reference state of PROPKA's coupling in 0.15 M; with it in 0.05 M, all four states the check solved
  at 0.05 M exceeded the limits.
- **The join to PROPKA's pKa is the larger uncertainty.** How the pH dependence is divided between PROPKA and the
  continuum moved the current by up to 45 %, and nothing in the spike says which division is right.
- **An equilibrium buffer overstates it for MES and acetate.** At that state, in the check's own solves at finite, assumed
  rates, the shift was −0.027 where the equilibrium buffer gave −0.055. These solves are not in the
  spike's stored results.
- **A group reads its own charge.** One elementary charge on a group moves the pH that it reads by 0.14 to 0.27
  units, since in two dimensions a group is a ring (`CON-04`).

The requirement is `FR-52`. [Where a buffer in a pore is at equilibrium](../02-electrokinetics-background/the-buffer-guard-and-a-walls-site.md)
says where the buffer's reduction stops holding.

[^spike]: [Spike 2026-12-fd-12-local-ph-charge](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-12-local-ph-charge), report and check.
