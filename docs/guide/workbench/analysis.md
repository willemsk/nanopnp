# Analysis

**Analysis** replaces the project tree with a results tree stored in `results.yaml` beside the
project file. Its five branches organise every post-processing object:

- **Data:** *Shown run* (tracks the newest solved run until you pin one with *Show*; click *Follow
  newest* to resume tracking), studies with their runs and expandable sweeps, runs from deleted
  studies, two-run comparisons, run overlay sets, 3D revolutions, and imported measured datasets.
  A run with settings switched away from the validated defaults carries a badge, and its form counts
  the changed settings with a *Show list* button. Out-of-date runs show `↻` and banner every view
  with the first changed field (undoing the edit clears the badge). Runs whose solved artefacts were
  pruned from the store offer *Solve again*.
- **Definitions:** Unit-checked custom constants and algebraic expressions evaluated over runs.
- **Probes and cuts:** Point probes and line cuts (axial along `z`, radial along `r`, or between
  any two `(r, z)` points) placed on a map and adjusted by dragging or typing coordinates.
    - Probe labels show the active map's value (both halves on *Mirrored* maps; the difference on
      *Difference* maps).
    - Axial cuts mirror automatically on *Mirrored* maps, preserving radius when dragged on either
      side.
    - Radial cuts report cross-sectional averages in *Cut values*, with *Averaged over* indicating
      the domain (electrolyte only for ion concentrations; electrolyte plus crossed solids for
      potential).
- **Quantities:** Ordered checklist of scalar outputs to display.
- **Plot groups:** Configured visualisations—2D *maps* (surface, contours, flow arrows,
  streamlines, pore outline, mesh on linear, log, or symmetric-log scales), 1D *line* plots along
  cuts, *section* plots of cross-sectional averages/integrals vs `z`, *point* plots tracking probes
  across a sweep, and *global* plots of scalar quantities against a swept parameter.

![A map plot group in the Analysis suite: the tree of results and the group's layers and colour settings beside a map of the potential in r and z, with its contours, the fluid's outline and a colour bar](../img/workbench-analysis.png)

## Default plots and layouts

The first time you open **Analysis** after a run has solved, it adds default plot groups matching
that run's physics: maps of electrostatic potential, each ion concentration, and (when flow is
active) velocity with arrows; potential along the symmetry axis; and current vs bias for bias
sweeps. Use any node's menu (such as *Plot map*, *Compare with shown*, or *Turn in 3D*) to add more.

**Analysis** opens on the plot group selected in the tree, or on the first one. When you close every
view, the view area shows a button that opens the first plot group again. A plot group that draws one run has
*Open in Runs* in its form, which shows that run's study in **Study**.

Use *View → Lay out as tiles* (or the command palette) for a 2×2 grid of map, cutline, I–V plot,
and quantities, and *Reset layout* to return to the default arrangement. Every results-tree change
(including moving probes or switching *Shown run*) is undoable with `Ctrl+Z`, with descriptive
labels in the **Edit** menu and undo notices.

## Maps and 3D revolutions

- **Streamlines:** Select a vector field under *Streamlines* beside flow arrows; streamlines are
  traced across the current view window with midpoint arrowheads and cached per run and window
  (fine meshes may take a second on first trace).
- **Colour bar:** Displays the quantity and unit in its title, clean round tick values (including
  zero), and the global field minimum/maximum below the bar even when zoomed in. A scale whose
  values cross zero is centred on zero.
- **Hover readout:** Pointing anywhere on a map displays `r`, `z`, and the solved field's value
  there (not one read from the colours) in your chosen display units (each half's value on
  *Mirrored* maps, the difference on difference maps, or *no value here* outside the field domain).
- **Zoom to:** Fits either *Whole region* or *Pore* on the map toolbar (external meshes without a
  `wall` boundary offer *Whole region* only).
- **3D revolution:** Revolves a 2D field 270° around the pore axis with separate per-material
  opacity and colour controls. Drag or press arrow keys to rotate, `+`/`−` to zoom, and `0` to
  reset.

## Compare runs

- **Two-run comparisons:** Switch views in the toolbar or form between *Mirrored* (first run at
  negative `r`), *Side by side* (shared colour scale), *Difference*, and *Relative difference* (%).
    - Relative difference divides by the first run's magnitude, floored at 0.1% of its peak magnitude
      unless overridden in *Floor*.
    - Difference maps are drawn on non-uniform cells (fine over the pore, coarser in the reservoirs)
      on *Linear* or *Symmetric log* scales, with colours centred on zero unless you type a range
      (groups set to *Log* switch to *Symmetric log* for differences). Contours reflect the
      difference; arrows and streamlines come from the first run; mesh overlay is omitted.
    - Select the comparison under *Data* to open the *Numbers* table. It lists each scalar quantity
      and ion current that differs between the two runs, with both values, the difference (second
      minus first), and that difference as a percentage of the first value. Equal values are left
      out. The comparison's form lists the case values that differ.
- **Run overlay sets:** Click *Overlay on shown* on a run node to create a multi-run set and toggle
  members in its form. Line and section plots draw one series per run; global plots draw one marker
  per run.

## Sections, sweeps, and measured data

- **Sections:** *Plot over sections* plots cross-sectional averages or integrals vs `z`. A
  current-density or velocity integral is labelled *section sum of samples*: it is not the run's
  current. Enable *Current* to add the current through nine sections between the membrane faces,
  computed like the run's reported current, with the plot stating how far they depart from it. A
  section at or beyond a face has no current
  ([The current through a section](../outputs.md#the-current-through-a-section)).
- **Measured data:** On a bias plot, open *Measured data*, map bias, measured value, and optional
  error columns with units, and upload a CSV, TSV, or text file (copied into `inputs/` and
  converted to SI; the bias is the *trans* side's less the *cis* side's). With *Residuals* on, the
  plot states simulation less measurement as RMSE, MAE, largest residual and, with an error column,
  χ²; measured points beyond the solved biases are counted and left out (see
  [Measured data](../outputs.md#measured-data)).
- **Sweeps:** Maps over a sweep lock a shared colour scale while you scrub points in the toolbar.
  Bias plots connect points belonging to the same sweep (one curve per combination of other axes)
  and draw standalone runs as unjoined markers. Click a point—or select with arrow keys and
  `Enter`—to make that run the *Shown run*.
- **Bottom-panel tables:** **Analysis** adds *Probes*, *Quantities*, and *Cut values* tabs to the
  bottom panel. Edit probe `(r, z)` cells inline with `Enter` (`Escape` cancels).

## Export

- **Journal figures and data:** Every plot group except 3D revolutions provides an *Export*
  section. *Save figure* renders via Matplotlib to PDF, SVG, or PNG (85 mm single-column or 175 mm
  full-page on white, embedding run manifest/case/mesh hashes in file metadata, using your *Charge
  colours* setting for positive values on zero-crossing maps, and following the plot group's saved
  colour scale/range rather than one-off view overrides). *Save data* writes SI arrays as CSV/NPZ
  (plots) or NPZ/VTU (maps). See [A project's plot groups](../outputs.md#a-projects-plot-groups)
  for CLI and Python equivalents.
- **Quick view exports:** Each plot's toolbar *Export* menu provides *Save PNG* / *Save SVG* of
  the live browser view and *Copy CSV* / *Copy LaTeX* (a dependency-free `tabular` for pdfLaTeX;
  non-Latin/Greek scripts require LuaLaTeX or XeLaTeX).
- **Python & marimo:** Use *Copy Python* or *Open in Marimo* under *Export* to continue in code
  ([Python beside the workbench](python.md)).
