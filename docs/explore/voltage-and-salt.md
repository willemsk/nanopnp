---
hide:
  - navigation
  - toc
---

# Voltage and salt

This page shows how the current through a nanopore depends on the applied voltage and on the salt
concentration. Select a voltage and a concentration, or a point on a curve, to see the current in
that state, the contributions to it, and maps of the concentrations, the potential and the flow. The
page [The equations at work](equations.md) shows how the current depends on each part of the model.

The pore is ClyA, embedded in a membrane with the same concentration of NaCl on both sides. The
voltage is applied to the trans side, below the membrane, and the cis side above it is grounded. A
negative current means that positive charge flows towards the trans side.

<figure class="np-explainer" markdown="1" data-state="concentration_M=0.15&bias_V=-0.15">

![Current against voltage at four salt concentrations, each a curve through zero that is steeper at a higher concentration](../assets/figures/explainer-voltage-and-salt-light.svg#only-light){ .np-wide }
![Current against voltage at four salt concentrations, each a curve through zero that is steeper at a higher concentration](../assets/figures/explainer-voltage-and-salt-dark.svg#only-dark){ .np-wide }
![Current against voltage at four salt concentrations, each a curve through zero that is steeper at a higher concentration](../assets/figures/explainer-voltage-and-salt-narrow-light.svg#only-light){ .np-narrow }
![Current against voltage at four salt concentrations, each a curve through zero that is steeper at a higher concentration](../assets/figures/explainer-voltage-and-salt-narrow-dark.svg#only-dark){ .np-narrow }

The magnitude of the current increases with the salt concentration. It also depends on the direction of the voltage, because the wall of the pore is charged and one end of the pore is wider than the other. With JavaScript enabled, this figure is interactive.
{ .np-caption }

<!-- explainer:start (uv run docs/scripts/explainers.py pages) -->

**Illustration, not a prediction.** The equations were solved on a mesh of 7,988 triangles. The current was compared with that on a mesh of 44,989 triangles in 2 of the 52 states, 0.15 M at −150 mV and 0.15 M at 150 mV, and differs there by less than 0.1%. The results were computed with nanopnp 0.9.1.dev57.

The table gives the current in pA.

| Voltage | 0.05 M | 0.15 M | 0.5 M | 1 M |
|---|---|---|---|---|
| −150 mV | −116.1 | −274.3 | −718.9 | −1263.8 |
| −125 mV | −86.6 | −216.3 | −587.9 | −1044.9 |
| −100 mV | −60.8 | −162.8 | −461.1 | −829.1 |
| −75 mV | −39.2 | −114.0 | −338.6 | −616.6 |
| −50 mV | −21.9 | −70.4 | −220.7 | −407.5 |
| −25 mV | −9.0 | −32.3 | −107.8 | −201.9 |
| 0 mV | 0.0 | 0.0 | 0.0 | 0.0 |
| 25 mV | 6.0 | 26.6 | 102.5 | 198.3 |
| 50 mV | 10.0 | 48.0 | 199.3 | 392.7 |
| 75 mV | 12.9 | 65.0 | 290.4 | 583.0 |
| 100 mV | 15.2 | 78.8 | 375.7 | 769.3 |
| 125 mV | 17.3 | 90.6 | 455.4 | 951.4 |
| 150 mV | 19.3 | 101.1 | 529.7 | 1129.2 |

<!-- explainer:end -->

The numbers of this figure, except those of the maps, are in [its data
file](../explainers/voltage-and-salt.json).

</figure>

## The contributions to the current

The bars divide the current of each ion according to the mechanism that moves it. **Diffusion**
moves ions from regions of high concentration to regions of low concentration, and **migration** is
their drift in the electric field. The **steric flux** drives ions out of crowded regions because of
their finite size, and **advection** is their transport by the moving water. On the page [The
equations at work](equations.md), most parts of the model can be switched off to examine their
effect on the current.

## Suggested comparisons

- **[Zero voltage](?voltage-and-salt.bias_V=0).** No current flows without an applied voltage, but
  the concentrations in the pore still differ from those in the reservoirs. Negative parts of
  the wall attract Na⁺ and repel Cl⁻, and positive parts do the opposite.
- **[The opposite voltage](?voltage-and-salt.bias_V=0.15).** The wall of ClyA is charged, and the
  pore is wide at one end and narrow at the other. The current therefore depends on the direction of
  the voltage, most strongly at the lowest salt concentration.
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
The second is the finer mesh that `nanopnp` generates by default. The note states by how much the
current differs on it in the states that were compared.

The section **Reproduce this state** below the figure lists the lines of the case file that
correspond to the state shown. [Example 07](../_generated/examples/07-pdb-to-charged-run.md)
describes how to prepare the structure of the pore and run such a case, and [Parameter
sweeps](../guide/sweeps.md) describes how to compute a whole curve at once.
