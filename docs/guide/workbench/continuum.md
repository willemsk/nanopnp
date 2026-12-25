# Continuum

The **Continuum** suite sets the region the equations are solved in and the mesh that covers it.
**Region**, **Mesh**, and **Exposed values** display build status badges and progress bars.

![The Mesh tool of the Continuum suite: the mesher, size scale and mesh parts with the quality gate passed, beside the mesh of the ClyA pore in its membrane, coloured by protein, membrane and electrolyte, and the plot of mesh quality](../img/workbench-continuum.png)

## Region

In **Region**, drag interactive handles—or step them via `[`, `]` and arrow keys (0.01 nm per step,
0.1 nm with `Shift`)—to adjust membrane thickness, membrane centre, reservoir radius, or idealised
pore radius, with automatic debounced rebuilds. Each handle's label names its place and the value it
sets, such as "Cis face at z = 1.40 nm: thickness 2.80 nm". *Zoom to* on the map's toolbar fits the
whole region or the pore, and picking a domain lists its own values first under its name. Each
domain's name stays in view as you zoom and pan, and the region of an idealised pore names its *Cis*
and *Trans* reservoirs, on the map and in its key.

## Mesh

**Mesh** colours elements by material, SICN, or gamma, and provides element probes and per-part
sizing controls in one *Mesh parts* table whose domain, boundary, and global groups fold. *Mesh
quality* opens under the mesh and plots SICN and gamma histograms whatever the colouring; picking a
bar outlines its elements. *Worst elements* lists the ten elements of lowest quality, and *Zoom to*
fits the map to each of them. The *Edges* switch on the map's toolbar hides or draws the elements'
edges. The mesher `gmsh` is offered only when its optional extra is installed.
