# Meso

The **Meso** suite averages the structure around the pore axis: it computes the density, traces the
pore's outline, and maps the fixed charge. **Density**, **Outline**, and **Charge map** share a
synchronised three-view layout: a cutaway 3D *Structure*, a full-height `(r, z)` *Map*, and a
*Residues* table (collapsing into tabs below 640 px). Each tool's form holds the molecular model's
*Layers*, the same list that Molecular's **View** sets ([Layers](molecular.md#layers)).

![The Charge map tool of the Meso suite on the ClyA pore: the conservation checks and charges beside the molecule in 3D, the residues table, and a map of areal charge density in r and z with the two worst planes marked](../img/workbench-meso.png)

## Density

Click the density map, or place a probe on it, to list the five nearest residues, each with its
distance in kernel widths.

## Outline

**Outline** lets you choose, drag, insert, or delete contour vertices via mouse or keyboard, run
*Measure* to check geometric gates and see which residues cross the pore wall, and save edits as a
new continuum model. To work on several vertices at once, Shift-click a second vertex to select the
run between them, press `Shift+[` or `Shift+]` to extend the run by one, or Shift-drag a box on
empty canvas; the arrow keys then move every selected vertex together. The map's toolbar holds the
vertex tools as icons, each named when you point at it: *Insert vertex*, *Delete vertex*, *Select
all*, *Smooth*, *Snap to isolevel*, *Align r*, *Align z*, *Paste vertices*, *Undo*, and *Redo*. Each
press is one step of the same history as `Ctrl+Z`. *Zoom to* fits the map to the pore's constriction
or to a failed check, and the map draws the isolevel's contour each time you change the isolevel.
The *Vertices* table, a tab beside *Residues*, lists every vertex's r and z in nm: type a value into
a cell, copy the rows with *Copy CSV* under *Export*, or paste rows of r and z (or of the vertex's
number, r, and z) with `Ctrl+V` to replace the selected run, or the whole outline when nothing is
selected. Rows that all carry the vertex's number are placed in that order, so a copy of the table
sorted by r or z pastes back as the outline it came from.

## Charge map

**Charge map** displays full conservation metrics, adjustable colour-bar percentiles, a 3D charge
overlay over the structure, and a *One subunit* wedge toggle. A probe placed on its map (click, or
press `P` and the arrow keys) shows the deposited charge density at that point in e nm⁻³, and
*Residues at the probe* lists the five residues contributing most to it, each with its density and
its share, until you press *Clear probe*. Its *Layer* choice adds *Dielectric on the mesh*, each
mesh element's mean solid fraction from 0 to 1, with the dielectric's source and each material's
mean. The layer is held until the charge has a solid fraction, for example once you set the
continuum model's *Dielectric transition width* above zero ([Optional interface
switches](../charge.md#the-two-fr-15-switches)).
