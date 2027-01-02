---
hide:
  - navigation
  - toc
---

# Equations and current

This page shows how the current through a nanopore depends on each part of the model. Most parts of
the equations can be switched off, alone or together with others. The figure then shows the
resulting current, the share of each ion in it, and maps of the ion concentrations, the electric
potential and the flow of the water. The page [Voltage and salt](voltage-and-salt.md) shows the full
model at other voltages and salt concentrations.

The pore is ClyA, embedded in a membrane that separates two reservoirs of 0.15&nbsp;M NaCl. The
voltage is applied to the trans side, below the membrane, and the cis side above it is grounded. A
negative current means that positive charge flows towards the trans side.

The figure marks some states without the steric flux as rejected, because their ions would fill more
than all the space at one place. The version of `nanopnp` that computed this page stopped such a run.
The present version continues it, and records
[how densely the ions pack](../guide/concepts.md#verification-gates).

<figure class="np-explainer" markdown="1">

![The current at both voltages with each part of the model switched off in turn, as dots joined to a line at the full model's current](../assets/figures/explainer-equations-light.svg#only-light){ .np-wide }
![The current at both voltages with each part of the model switched off in turn, as dots joined to a line at the full model's current](../assets/figures/explainer-equations-dark.svg#only-dark){ .np-wide }
![The current at both voltages with each part of the model switched off in turn, as dots joined to a line at the full model's current](../assets/figures/explainer-equations-narrow-light.svg#only-light){ .np-narrow }
![The current at both voltages with each part of the model switched off in turn, as dots joined to a line at the full model's current](../assets/figures/explainer-equations-narrow-dark.svg#only-dark){ .np-narrow }

The current through ClyA with the parts of the model switched off in turn, compared with that of the full model. The wall factor of the mobility is switched off together with that of the diffusivity, and the classical model leaves out the steric flux and all the corrections that can be switched. With JavaScript enabled, this figure is interactive.
{ .np-caption }

<!-- explainer:start (uv run docs/scripts/explainers.py pages) -->

**Illustration, not a prediction.** The equations were solved on a mesh of 7,988 triangles. The current was compared with that on a mesh of 44,989 triangles in 24 of the 868 states, and differs there by less than 0.1%. The results were computed with nanopnp 0.9.1.dev57.

The table gives the current in pA.

| Model | −150 mV | 150 mV |
|---|---|---|
| Full model | −274.3 | 101.1 |
| Migration off | 0.0 | 0.0 |
| Diffusivity (salt) off | −271.5 | 103.9 |
| Diffusivity (wall) off | −297.0 | 97.4 |
| Mobility (salt) off | −380.6 | 109.0 |
| Mobility (wall) and Diffusivity (wall) off | −306.5 | 106.2 |
| Permittivity (salt) off | −273.3 | 100.8 |
| Viscosity (salt) off | −274.3 | 101.1 |
| Viscosity (wall) off | −275.6 | 101.0 |
| Steric flux off | −293.5 | 103.8 |
| Momentum off | −271.8 | 101.4 |
| Advection off | −271.8 | 101.4 |
| Classical model | −460.6 | 119.5 |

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

## The parts of the model

The **Poisson** equation relates the electric potential to the fixed charge of the pore and the
charge of the ions. The **Nernst–Planck** equation expresses the conservation of each ion species,
whose flux has four contributions:

- **Diffusion** moves ions from regions of high concentration to regions of low concentration.
- **Migration** is the drift of the charged ions in the electric field.
- The **steric flux** accounts for the finite size of the ions, which drives them out of crowded
  regions.
- **Advection** is the transport of ions by the moving water.

The **momentum** and **velocity continuity** equations describe the flow of the water. Wherever one
ion outnumbers the other, the solution carries a net charge, and the electric field exerts a force
on it that sets the water in motion. Because the two equations are solved together, they are also
switched together.

The **salt** and **wall** buttons stand below the correction factors. Such a factor describes how a
property, for example the mobility of an ion, changes with the salt concentration or close to the
wall of the pore. *Full* denotes the model with all its parts, which the literature calls ePNP-NS.
*Classical* leaves out the steric flux and every correction that has a button, and is therefore
close to the simpler PNP-NS model. The two are not identical, because the correction of the density
of the water remains switched on throughout this page.

The code beside the name of an equation, such as the one beside *Poisson*, links to its definition
in the [specification of the model](../model/index.md).

## Suggested comparisons

- **[Migration switched off](?equations.off=migration).** Without migration, the electric field no
  longer moves the ions. Both reservoirs contain the same salt concentration, so no difference in
  concentration can drive a current by diffusion either, and the current vanishes.
- **[The water at rest](?equations.off=momentum).** With the momentum equation switched off, the
  water does not flow and advection has no effect. The change in the current shows the total effect
  of the flow, and the arrows of the velocity map disappear.
- **[The salt factor of the mobility](?equations.off=mobility-concentration).** The difference from
  the full model is the effect of this single factor. *Classical* shows the effect of the steric flux
  and all the corrections together.
- **[The opposite voltage](?equations.bias_V=0.15).** The wall of ClyA is charged, and the pore is
  wide at one end and narrow at the other. Reversing the voltage therefore changes the magnitude of
  the current as well as its sign.
- **Several parts switched off together.** The individual changes do not necessarily add up, because
  every part acts on the concentrations and the potential that result from the others.

## Accuracy of the results

The results illustrate how the model works and are not predictions of a measurement. The note beside
the current names two meshes. All values on this page were computed on the first, a coarse mesh that
made it feasible to solve every combination of the switches. The second is the finer mesh that
`nanopnp` generates by default. The note states by how much the current differs on it in the states
that were compared.

Some combinations fail one of the checks that the solver applies to its solutions. The page then
names the check and shows no current. If the check failed at a particular position in the pore, the
maps mark it.

The section **Reproduce this state** below the figure lists the lines of the case file that
correspond to the state shown. [Example 07](../_generated/examples/07-pdb-to-charged-run.md)
describes how to prepare the structure of the pore and run such a case.
