---
type: Numerical Result
title: A pH buffer's equilibrium guard does not protect a wall site's pH
description: Where spike 2026-12-fd-14 found the reduction of a buffer to equilibrium wrong although Spike 7's guard admits it, namely a wall site's pH, for buffers of several protons and for a one-proton buffer whose acid is an anion.
tags:
- electrolyte
- buffers
- reactions
sources:
- id: spike
  resource: https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-14-polyprotic-buffers
  title: Spike 2026-12-fd-14-polyprotic-buffers
- id: report
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-14-polyprotic-buffers/report.md
  title: Its report, with every number and its limits
- id: check
  resource: https://github.com/willemsk/nanopnp-spikes/blob/main/spikes/spike-2026-12-fd-14-polyprotic-buffers/check.md
  title: Its independent check
generated:
  by: claude-code/0.11.0
  at: '2026-12-31T00:00:00Z'
---

## A pH buffer's equilibrium guard does not protect a wall site's pH

Spike 7's guard offers the reduction of a buffer to equilibrium where the free protons' transport is small
against that of the buffer's acids, read at the reservoir. Spike 2026-12-fd-14 set the reduction against reacting
species for citrate, phosphate and Bis-Tris propane in a charged cylinder of 2 nm radius, with assumed rates.
[verified][^spike]

- **The guard does not carry over to several protons.** It admitted 48 scored points, and 22 disagreed.
- **The fluxes agree and a wall site's pH does not.** At those points the conserved fluxes differ by at most
  2.3 %. On the fluxes alone, only 4 of 78 points disagreed.
- **A wall that repels the buffer is one cause.** An anionic buffer is pushed away from a negative wall, the free
  proton supplies part of what a site takes there, and a guard read at the reservoir does not see it.
- **So the guard fails for one proton too, when the acid is an anion.** The check solved phosphate as H₂PO₄⁻ and
  HPO₄²⁻ alone, and the guard wrongly admitted 7 of 8 points. The check's script is not in the spike's
  repository, so this cannot be reproduced from it. It touches the one-proton guard that Phase 13's reactions
  (`FR-51`) rest on.
- **The site's rates are assumed**, and they decide how many points disagree. That the guard fails held at every
  value the check tried.

[^spike]: [Spike 2026-12-fd-14-polyprotic-buffers](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-14-polyprotic-buffers), report and check.
