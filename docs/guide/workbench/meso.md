# Meso

The **Meso** suite averages the atomic structure around the pore axis, the approximation that
reduces it to the 2D-axisymmetric `(r, z)` model: it computes the density, extracts and refines the
pore outline, and inspects the deposited fixed-charge distribution. **Density**, **Outline**, and
**Charge map** share a synchronised three-panel layout: a cutaway 3D *Structure*, a full-height
`(r, z)` *Map*, and a *Residues* table (stacking into tabs below 640 px). All three tools share the
molecular model's *Layers* list ([Layers](molecular.md#layers)).

![The Charge map tool of the Meso suite on the ClyA pore: the conservation checks and charges beside the molecule in 3D, the residues table, and a map of areal charge density in r and z with the two worst planes marked](../img/workbench-meso.png)

## Density

Click anywhere on the `(r, z)` density map—or place a probe—to list the five nearest protein
residues along with their distance in Gaussian kernel widths.

## Outline

**Outline** lets you inspect and refine the extracted pore contour before meshing:

- **Spline:** Turn on *Spline* to draw a smooth curve through the smoothed outline in place of the
  simplification, which gives much gentler corners
  ([contour extraction](../geometry.md#stage-4-contour-extraction)). It is off by default, and a run
  with it on records it as a deviation from the validated model. It needs *Smoothing* set to
  `taubin` and the default *Tolerance*. While it is on, *Tolerance* is disabled.
- **Direct vertex editing:** Select, drag, insert, or delete vertices with the mouse or keyboard.
  Select a contiguous run of vertices by Shift-clicking a second vertex, extending with `Shift+[` /
  `Shift+]`, or Shift-dragging a box on empty canvas; arrow keys move all selected vertices
  together.
- **Toolbar actions:** Hover any icon on the map toolbar for its label: *Insert vertex*, *Delete
  vertex*, *Select all*, *Smooth* (Taubin smoothing on the selection), *Snap to isolevel*, *Align
  r*, *Align z*, *Paste vertices*, *Undo*, and *Redo* (integrated with `Ctrl+Z`). *Zoom to* frames
  the pore constriction or any failed geometric check. Changing the isolevel immediately draws
  the contour line at the new level, and the map's key names the level of a built outline.
- **Tabular & spreadsheet editing:** Open the *Vertices* tab beside *Residues* to edit `(r, z)`
  coordinates in nanometres directly, export via *Export → Copy CSV*, or paste two-column (`r, z`)
  or three-column (`index, r, z`) rows with `Ctrl+V` to replace the selected run (or the full
  outline if nothing is selected). Three-column pastes restore original vertex order even if the
  table was sorted.
- **Gate check & saving:** Click *Measure* to verify all geometric gates and see which residues
  cross the pore wall, then save your edits as a new continuum model.

## Charge map

**Charge map** displays the full charge-conservation report, adjustable colour-bar percentiles, a
3D charge overlay on the structure, and a *One subunit* wedge toggle. The map also shows the pore's
outline over the charge:

- **Charge probe:** Click the map (or press `P` and use arrow keys) to read the deposited volume
  charge density at that point, in e nm⁻³ or, with SI units chosen in
  [Settings](../workbench.md#settings), C m⁻³. *Residues at the probe* lists the five
  highest-contributing residues with their signed densities and fractional shares until you click
  *Clear probe*.
- **Dielectric layer:** Select *Dielectric on the mesh* in *Layer* to view each mesh element's mean
  solid fraction `χ ∈ [0, 1]` along with per-material averages. This layer is enabled once the
  charge stage has a solid-fraction field (for example, after setting a nonzero *Dielectric
  transition width* on the continuum model; see
  [Optional interface switches](../charge.md#the-two-fr-15-switches)).
