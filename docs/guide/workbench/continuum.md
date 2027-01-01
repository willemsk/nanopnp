# Continuum

The **Continuum** suite defines the 2D-axisymmetric simulation domain (membrane, reservoirs, and
idealised pore geometry) and generates the finite-element mesh. **Region**, **Mesh**, and **Exposed
values** each show build-status badges and live progress bars.

![The Mesh tool of the Continuum suite: the mesher, size scale and mesh parts with the quality check passed, beside the mesh of the ClyA pore in its membrane, coloured by protein, membrane and electrolyte, and the plot of mesh quality](../img/workbench-continuum.png)

## Region

In **Region**, drag interactive handles—or step them with `[`, `]`, and arrow keys (0.01 nm per
step, or 0.1 nm with `Shift`)—to adjust membrane thickness, membrane z-centre, reservoir radius, or
idealised pore radius with debounced automatic rebuilds. Each handle displays its position and
parameter value (for example, *"Cis face at z = 1.4 nm: thickness 2.8 nm"*).

Use *Zoom to* on the map toolbar to frame either the full domain or the pore interior. Clicking a
domain surfaces its parameters first under its name, domain labels remain visible while zooming and
panning, and idealised pores label both *Cis* and *Trans* reservoirs on the map and in the legend.

## Mesh

**Mesh** colours triangles by material, SICN (Signed Inverse Condition Number), or gamma quality
metric ([The quality check](../meshes.md#the-quality-gate)), and provides element probes alongside
per-region sizing controls in a collapsible *Mesh parts* table (grouped into domain, boundary, and
global sections).

- **Quality histograms:** *Mesh quality* opens beneath the mesh and plots SICN and gamma
  distributions regardless of the active colouring; clicking any histogram bar highlights its
  elements on the mesh.
- **Worst elements:** Lists the ten lowest-quality triangles, with *Zoom to* entries to inspect
  each one directly.
- **Display and mesher:** Toggle element edges with *Edges* on the map toolbar. The optional `gmsh`
  mesher appears only when the `gmsh` extra is installed.
