---
hide:
  - navigation
  - toc
---

# Voltage and salt

This page shows how the current through a nanopore depends on the applied voltage and on the salt
concentration. Selecting a voltage and a concentration, or a point on one of the curves, displays
the current in that state together with the ion fluxes that produce it and maps of the
concentrations, the potential and the flow.

The pore is ClyA, embedded in a membrane with the same concentration of NaCl on both sides. The
voltage is applied to the trans side, below the membrane, and the cis side above it is grounded. A
negative current therefore means that positive charge flows towards the trans side.

<figure class="np-explainer" markdown="1" data-state="concentration_M=0.15&bias_V=-0.15">

![Current against voltage at four salt concentrations, each a curve through zero that is steeper at a higher concentration](../assets/figures/explainer-voltage-and-salt-light.svg#only-light)
![Current against voltage at four salt concentrations, each a curve through zero that is steeper at a higher concentration](../assets/figures/explainer-voltage-and-salt-dark.svg#only-dark)

The current increases with the salt concentration, and it depends on the direction of the voltage because the two ends of the pore differ. With JavaScript enabled, this figure is interactive.
{ .np-caption }

<!-- explainer:start (uv run docs/scripts/explainers.py pages) -->

**Illustration, not a prediction.** The equations were solved on a mesh of 7,988 triangles. On a mesh of 44,989 triangles the current differs by less than 0.1% in the 2 states compared, 0.15 M at −150 mV and 0.15 M at 150 mV. The results were computed with nanopnp 0.9.1.dev57.

| Voltage | Current at 0.05 M | Current at 0.15 M | Current at 0.5 M | Current at 1 M |
|---|---|---|---|---|
| −150 mV | −116.1 pA | −274.3 pA | −718.9 pA | −1263.8 pA |
| −125 mV | −86.6 pA | −216.3 pA | −587.9 pA | −1044.9 pA |
| −100 mV | −60.8 pA | −162.8 pA | −461.1 pA | −829.1 pA |
| −75 mV | −39.2 pA | −114.0 pA | −338.6 pA | −616.6 pA |
| −50 mV | −21.9 pA | −70.4 pA | −220.7 pA | −407.5 pA |
| −25 mV | −9.0 pA | −32.3 pA | −107.8 pA | −201.9 pA |
| 0 mV | 0.0 pA | 0.0 pA | 0.0 pA | 0.0 pA |
| 25 mV | 6.0 pA | 26.6 pA | 102.5 pA | 198.3 pA |
| 50 mV | 10.0 pA | 48.0 pA | 199.3 pA | 392.7 pA |
| 75 mV | 12.9 pA | 65.0 pA | 290.4 pA | 583.0 pA |
| 100 mV | 15.2 pA | 78.8 pA | 375.7 pA | 769.3 pA |
| 125 mV | 17.3 pA | 90.6 pA | 455.4 pA | 951.4 pA |
| 150 mV | 19.3 pA | 101.1 pA | 529.7 pA | 1129.2 pA |

<!-- explainer:end -->

The numbers of this figure, except those of the maps, are in [its data
file](../explainers/voltage-and-salt.json).

</figure>

## The contributions to the current

The bars divide the current of each ion according to the mechanism that moves it. **Diffusion**
moves ions from regions of high concentration to regions of low concentration, and **migration** is
their drift in the electric field. The **steric flux** drives ions out of crowded regions because of
their finite size, and **advection** is their transport by the moving water. On the page [The
equations at work](equations.md), each part of the model can be switched off to examine its effect
on the current.

## Suggested comparisons

- **[Zero voltage](?voltage-and-salt.bias_V=0).** No current flows without an applied voltage, but
  the concentrations in the pore still differ from those in the reservoirs. The fixed charge of the
  pore attracts one ion species towards the wall and repels the other.
- **[The opposite voltage](?voltage-and-salt.bias_V=0.15).** ClyA is wide at one end and narrow at
  the other, so the currents at 150 mV and −150 mV differ in magnitude as well as in sign.
- **[A low](?voltage-and-salt.concentration_M=0.05&voltage-and-salt.bias_V=-0.15) and
  [a high](?voltage-and-salt.concentration_M=1&voltage-and-salt.bias_V=-0.15) salt concentration.**
  The ions in solution screen the charge of the wall. As the salt concentration increases, the layer
  in which one ion outnumbers the other therefore becomes thinner, which is visible in the maps of
  the ions near the wall and in the middle of the pore.
- **The shares of the two ions.** The proportions in which Na⁺ and Cl⁻ carry the current change with
  the salt concentration. The four concentrations can be compared at a fixed voltage to find where
  the two shares are most nearly equal.

## Accuracy of the results

The results illustrate how the model works and are not predictions of a measurement. The note beside
the current names two meshes. All values on this page were computed on the first, which is coarse.
The second is the finer mesh that `nanopnp` generates by default, and the note states by how much
the current differs on it.

The section **Reproduce this state** below the figure lists the lines of the case file that
correspond to the state shown. [Example 07](../_generated/examples/07-pdb-to-charged-run.md)
describes how to prepare the structure of the pore and run such a case, and [Parameter
sweeps](../guide/sweeps.md) describes how to compute a whole curve at once.
