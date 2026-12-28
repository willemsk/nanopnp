---
hide:
  - navigation
  - toc
---

# Voltage and salt

Move the voltage, choose a salt concentration, or press a point of a curve, and see how the current
through the pore, the flows behind it and the maps follow.

The pore is ClyA in a membrane, with the same concentration of NaCl on both sides. The voltage is
that of the trans side, below the membrane, while the cis side above it is grounded. A negative
current means that positive charge flows towards trans.

<figure class="np-explainer" markdown="1" data-state="concentration_M=0.15&bias_V=-0.15">

![Current against voltage at four salt concentrations, each a curve through zero that is steeper at a higher concentration](../assets/figures/explainer-voltage-and-salt-light.svg#only-light)
![Current against voltage at four salt concentrations, each a curve through zero that is steeper at a higher concentration](../assets/figures/explainer-voltage-and-salt-dark.svg#only-dark)

More salt carries more current, and the two directions differ because the pore's two ends do. With JavaScript, you can move along the curves here yourself.
{ .np-caption }

<!-- explainer:start (uv run docs/scripts/explainers.py pages) -->

**Illustration, not a prediction.** Solved on a mesh of 7,988 triangles. On 44,989 triangles the current moves by less than 0.1% in the 2 states checked, 0.15 M at −150 mV and 0.15 M at 150 mV. Computed with nanopnp 0.9.1.dev57.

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

## What the parts mean

The bars split each ion's current by what moves the ion. **Diffusion** carries ions from where they
are crowded to where they are few, **migration** is their drift in the electric field, the **steric
flux** pushes them out of crowded places, and **advection** carries them along with the water. [The
equations at work](equations.md) lets you switch parts of the model off.

## Things to try

- **[Set the voltage to zero](?voltage-and-salt.bias_V=0).** No current flows, yet the maps are not
  empty. The pore's fixed charge still gathers one kind of ion along the wall and pushes the other
  away.
- **[Turn the voltage round](?voltage-and-salt.bias_V=0.15).** ClyA is wide at one end and narrow at
  the other, so the current at 150 mV is not that at −150 mV with its sign changed.
- **Compare [little salt](?voltage-and-salt.concentration_M=0.05&voltage-and-salt.bias_V=-0.15) with
  [much salt](?voltage-and-salt.concentration_M=1&voltage-and-salt.bias_V=-0.15).** Salt screens the
  wall's charge, so the layer in which one ion outnumbers the other grows thinner as you add it.
  Compare the maps of the ions near the wall and in the middle of the pore.
- **Watch the two ions.** At which salt do Na⁺ and Cl⁻ share the current most evenly?

## How far to trust the numbers

They illustrate how the model works, and predict no measurement. The note beside the current names
two meshes. Every number comes from the first, a coarse one. The second is the finer mesh that
`nanopnp` makes by default, and the note says how far it moves the current.

To run a state yourself, open **Reproduce this state** under the figure. It gives the lines to
change in the case file. [Example 07](../_generated/examples/07-pdb-to-charged-run.md) shows how to
prepare the pore's structure and run such a case. To run a whole curve at once, see [Parameter
sweeps](../guide/sweeps.md).
