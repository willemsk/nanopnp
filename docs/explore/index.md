# Explore the model

These pages let you operate the model that `nanopnp` solves. Switch off a part of its equations, or
move the voltage and the salt, and see what happens to the current through a real pore and to the
ions, the potential and the water inside it. You need no Python and no installation.

<div class="grid cards" markdown>

-   :material-function-variant:{ .lg .middle } **[The equations at work](equations.md)**

    ---

    The model's full equations, with a button on each part that can be switched. Switch off the ions'
drift, the flowing water or a single correction, and compare the current with the full model's.

-   :material-chart-line:{ .lg .middle } **[Voltage and salt](voltage-and-salt.md)**

    ---

    The full model from −150 to 150 mV at four salt concentrations. Follow the current along its
curve, and watch the pore fill with ions as the salt changes.

</div>

## What you are looking at

![The pore in its membrane between the cis and the trans reservoir, not to scale, beside a close view of the pore's outline](../assets/figures/axisymmetric-domain-light.svg#only-light)
![The pore in its membrane between the cis and the trans reservoir, not to scale, beside a close view of the pore's outline](../assets/figures/axisymmetric-domain-dark.svg#only-dark)

The pore joins two reservoirs of salt water, and every map shows a cut along its axis, with cis above and trans below ([boundaries](../_generated/model/specification/04-physics.md#411-domains-and-boundaries)).
{ .np-caption }

Both pages show one pore under the same conditions:

- **The pore** is ClyA, a ring of twelve proteins, taken from entry 2WCD of the Protein Data Bank.
  Its wide mouth opens to the cis side, and its narrow end crosses the membrane to the trans side.
- **The salt** is NaCl, at the same concentration in both reservoirs.
- **The voltage** is applied to the trans side, and the cis side is grounded at 0 mV.
- **The current** is negative when positive charge flows towards trans. Na⁺ moving to trans and Cl⁻
  moving to cis both count as negative, so the two add up.

## What the numbers are worth

The numbers are an illustration, not a prediction. Each one comes from a complete solve with
`nanopnp`, made in advance on a coarse mesh so that many states could be computed. Beside the
current, each page names the version and the size of that mesh, and how far a second, finer one moves
the current. The second is the mesh that `nanopnp` makes by default.

A state that has no result says so. The solver refuses a solution that fails one of its checks, such
as more ions at one place than the space there can hold, and the page then shows the reason in place
of a number.

To solve a pore of your own, start with the [examples](../examples/index.md). [Example
07](../_generated/examples/07-pdb-to-charged-run.md) takes this same pore from its structure to a
current.
