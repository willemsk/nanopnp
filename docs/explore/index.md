# Explore the model

The interactive pages in this section show results of the model that `nanopnp` solves. Parts of its
equations can be switched off, and the voltage and the salt concentration can be varied, to examine
their effect on the current through a real pore and on the ions, the potential and the water inside
it. The pages run in the browser and require neither Python nor an installation.

<div class="grid cards" markdown>

-   :material-function-variant:{ .lg .middle } **[The equations at work](equations.md)**

    ---

    The complete equations of the model, in which each part that can be switched has a button. The
page compares the current without migration, without the flow of the water or without a single
correction with that of the full model.

-   :material-chart-line:{ .lg .middle } **[Voltage and salt](voltage-and-salt.md)**

    ---

    The full model from −150 to 150 mV at four salt concentrations. The page shows the
current–voltage curves together with the distribution of the ions in the pore at each point.

</div>

## The system

![The pore in its membrane between the cis and the trans reservoir, not to scale, beside a close view of the pore's outline](../assets/figures/axisymmetric-domain-light.svg#only-light)
![The pore in its membrane between the cis and the trans reservoir, not to scale, beside a close view of the pore's outline](../assets/figures/axisymmetric-domain-dark.svg#only-dark)

The pore connects two reservoirs of salt solution. Every map shows a section through the axis of the pore, with the cis side above and the trans side below ([boundaries](../_generated/model/specification/04-physics.md#411-domains-and-boundaries)).
{ .np-caption }

Both pages describe the same pore under the same conditions:

- **The pore** is ClyA, a ring of twelve proteins, with the structure of entry 2WCD of the Protein
  Data Bank. Its wide opening faces the cis side, and its narrow end crosses the membrane to the
  trans side.
- **The salt** is NaCl, at the same concentration in both reservoirs.
- **The voltage** is applied to the trans side, and the cis side is grounded at 0 mV.
- **The current** is negative when positive charge flows towards the trans side. Na⁺ ions that move
  towards trans and Cl⁻ ions that move towards cis both contribute a negative current, so their
  contributions add.

## Accuracy of the results

The results illustrate how the model works and are not predictions of a measurement. Each one comes
from a complete solution of the equations with `nanopnp`, computed in advance on a coarse mesh so
that many states could be included. Beside the current, each page states the version of `nanopnp`,
the size of the mesh, and by how much the current differs on a second, finer mesh, which is the one
that `nanopnp` generates by default.

Some states have no result, because the solver rejects a solution that fails one of its checks. An
example is a solution in which the ions at one position would occupy more space than is available.
The page then gives the reason in place of a current.

The [examples](../examples/index.md) describe how to solve a different pore. [Example
07](../_generated/examples/07-pdb-to-charged-run.md) takes the pore shown here from its structure to
a current.
