---
hide:
  - navigation
  - toc
---

# The equations at work

How much does each part of the model matter? Switch off one part of its equations, or several, and
see what is left of the current through a pore, of each ion's share in it, and of the maps of ions,
potential and water.

The pore is ClyA in a membrane, with 0.15 M NaCl on both sides. The voltage is that of the trans
side, below the membrane, while the cis side above it is grounded. A negative current means that
positive charge flows towards trans.

<figure class="np-explainer" markdown="1">

![The current at both voltages with each part of the model switched off in turn, as dots joined to a line at the full model's current](../assets/figures/explainer-equations-light.svg#only-light)
![The current at both voltages with each part of the model switched off in turn, as dots joined to a line at the full model's current](../assets/figures/explainer-equations-dark.svg#only-dark)

What each part of the model is worth: the current through ClyA with that part switched off, beside the full model's. With JavaScript, you can switch the parts here yourself.
{ .np-caption }

<!-- explainer:start (uv run docs/scripts/explainers.py pages) -->

**Illustration, not a prediction.** Solved on a mesh of 7,988 triangles. On 44,989 triangles the current moves by less than 0.1% in the 24 states checked. Computed with nanopnp 0.9.1.dev57.

| Model | Current at −150 mV | Current at 150 mV |
|---|---|---|
| Full model | −274.3 pA | 101.1 pA |
| Migration off | 0.0 pA | 0.0 pA |
| Diffusivity (salt) off | −271.5 pA | 103.9 pA |
| Diffusivity (wall) off | −297.0 pA | 97.4 pA |
| Mobility (salt) off | −380.6 pA | 109.0 pA |
| Mobility (wall) and Diffusivity (wall) off | −306.5 pA | 106.2 pA |
| Permittivity (salt) off | −273.3 pA | 100.8 pA |
| Viscosity (salt) off | −274.3 pA | 101.1 pA |
| Viscosity (wall) off | −275.6 pA | 101.0 pA |
| Steric flux off | −293.5 pA | 103.8 pA |
| Momentum off | −271.8 pA | 101.4 pA |
| Advection off | −271.8 pA | 101.4 pA |
| Classical model | −460.6 pA | 119.5 pA |

<!-- explainer:end -->

The equations in the specification: Poisson
[PHY-03](../_generated/model/specification/04-physics.md#42-governing-equations), Nernst–Planck
[PHY-04](../_generated/model/specification/04-physics.md#42-governing-equations), Momentum
[PHY-07](../_generated/model/specification/04-physics.md#42-governing-equations), Body force
[PHY-08](../_generated/model/specification/04-physics.md#42-governing-equations), Velocity
continuity and Variable density
[NUM-04](../_generated/model/specification/06-numerics.md#62-axisymmetric-weak-forms), and
Corrections [PHY-10](../_generated/model/specification/04-physics.md#43-empirical-corrections).
The numbers of this figure, except those of the maps, are in [its data
file](../explainers/equations.json).

</figure>

## What the parts mean

The **Poisson** equation gives the electric potential of the pore's fixed charge and the ions. The
**Nernst–Planck** equation keeps count of each ion, and has four ways to move it:

- **Diffusion** carries ions from where they are crowded to where they are few.
- **Migration** is the drift of a charged ion in the electric field.
- **Steric flux** pushes ions out of crowded places, because each takes up room.
- **Advection** carries ions along with the moving water.

The **Momentum** and **Velocity continuity** equations describe the water, which the field drags
along wherever one ion outnumbers the other. They go off and on together.

A **salt** or **wall** button stands under a correction factor. It accounts for a property, such as
an ion's mobility, that changes in concentrated salt or close to the pore's wall. *Full* is the
model with every part on, called ePNP-NS in the literature. *Classical* leaves out the steric flux
and every correction with a button, which comes close to the simpler PNP-NS model. It is
not quite that model, because this page keeps the correction of the water's density on throughout.

The code beside an equation's name, such as the one beside *Poisson*, leads to its definition in the
[model's specification](../model/index.md).

## Things to try

- **[Switch off migration](?equations.off=migration).** Without the field's pull the current
  vanishes. Both reservoirs hold the same salt, so diffusion alone has nowhere to carry the ions.
- **[Stop the water](?equations.off=momentum).** How much of the current did the moving water carry?
  Look at the arrows of the velocity map before and after.
- **[Switch off the mobility's salt factor](?equations.off=mobility-concentration)**, and then
  compare with *Classical*. How much of the difference between the two models is this one factor?
- **[Turn the voltage round](?equations.bias_V=0.15).** ClyA is wide at one end and narrow at the
  other, so the current does not simply change its sign.
- **Switch off two or three parts together.** The changes do not have to add up, because each part
  acts on the ions and the potential that the others leave.

## How far to trust the numbers

They illustrate how the model works, and predict no measurement. The note beside the current names
two meshes. Every number comes from the first, a coarse one, so that each combination of the switches
could be tried. The second is the finer mesh that `nanopnp` makes by default, and the note says how
far it moves the current.

Where a combination fails one of the solver's checks, the page says which check and shows no number.
If the check failed at one place in the pore, the maps mark it.

To run a state yourself, open **Reproduce this state** under the figure. It gives the lines to
change in the case file. [Example 07](../_generated/examples/07-pdb-to-charged-run.md) shows how to
prepare the pore's structure and run such a case.
