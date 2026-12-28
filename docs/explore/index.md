# Explore the model

The interactive pages in this section show results of the model that `nanopnp` solves, for a real
pore. Switch off parts of its equations, or vary the voltage and the salt concentration, and see how
the current changes, together with the ions, the electric potential and the flow of the water inside
the pore. The pages run in the browser and require neither Python nor an installation.

<div class="grid cards" markdown>

-   :material-function-variant:{ .lg .middle } **[Equations and current](equations.md)**

    ---

    The complete equations of the model, in which each part that can be switched has a button.
Switch off migration, the flow of the water or one of the corrections, and compare the current with
that of the full model.

-   :material-chart-line:{ .lg .middle } **[Voltage and salt](voltage-and-salt.md)**

    ---

    The full model from −150 to 150&nbsp;mV at four salt concentrations. The page shows the
current–voltage curves together with the distribution of the ions in the pore at each point.

</div>

## The system

![A section through the pore in its membrane, with the cis side above, grounded, the trans side below, where the voltage is applied, Na⁺ and Cl⁻ ions on both sides, and an arrow for a positive current from trans to cis](../assets/figures/pore-in-membrane-light.svg#only-light)
![A section through the pore in its membrane, with the cis side above, grounded, the trans side below, where the voltage is applied, Na⁺ and Cl⁻ ions on both sides, and an arrow for a positive current from trans to cis](../assets/figures/pore-in-membrane-dark.svg#only-dark)
{ .np-figure }

The pore connects two reservoirs of salt solution. Every map shows such a section through the axis of the pore, with the cis side above and the trans side below.
{ .np-caption }

Both pages use the same pore and the same conventions:

- **The pore** is ClyA, a ring of twelve proteins, with the structure of entry 2WCD of the Protein
  Data Bank. Its wide opening faces the cis side, and its narrow end crosses the membrane to the
  trans side.
- **The salt** is NaCl, at the same concentration in both reservoirs.
- **The voltage** is applied to the trans side, and the cis side is grounded at 0&nbsp;mV.
- **The current** is negative when positive charge flows towards the trans side. Na⁺ ions that move
  towards trans and Cl⁻ ions that move towards cis both contribute a negative current, so their
  contributions add.

The [figure of the full domain](../guide/meshes.md#region-and-boundary-names) gives its dimensions, and the
[specification](../_generated/model/specification/04-physics.md#411-domains-and-boundaries) states
the condition at each of its boundaries.

## Accuracy of the results

The results illustrate how the model works and are not predictions of a measurement. Each one comes
from a complete solution of the equations with `nanopnp`, computed in advance on a coarse mesh so
that many states could be included. Beside the current, each page states the version of `nanopnp`,
the size of the mesh, and by how much the current differs on a second, finer mesh in the states that
were compared. The second mesh is the one that `nanopnp` generates by default.

Some states have no result, because the solver rejects a solution that fails one of its checks. An
example is a solution in which the ions at one position would occupy more space than is available.
The page then gives the reason in place of a current.

The [examples](../examples/index.md) describe how to solve a different pore. [Example
07](../_generated/examples/07-pdb-to-charged-run.md) takes the pore shown here from its structure to
a current.
