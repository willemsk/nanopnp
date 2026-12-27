# Analysis

**Analysis** replaces the project tree with a tree of results, saved beside the project file in
`results.yaml`. Its five branches are:

- **Data:** *Shown run* first, then each study with its runs and sweeps (each sweep lists its
  points), then the runs of any study you deleted, then comparisons of two runs, sets of runs laid over one another, 3D revolutions, and
  measured files. *Shown run* follows the project's newest
  run until you choose one with *Show*; *Follow newest* sets it back. A run whose solve
  departs from the validated defaults carries a mark, and its form opens with one line counting the
  deviations, with a button, *Show list*, that lists them. A run solved before one of its models
  changed carries ↻, and every map, plot, and table that draws it says *Out of date* with the first
  value that changed. The run stays usable and keeps its own values; undo the change and the mark
  goes, or run the study again. A run whose solve has left the store offers *Solve again*.
- **Definitions:** your own constants and expressions, evaluated by the library over a run.
- **Probes and cuts:** points and lines of the `(r, z)` plane. A cut runs along z at a fixed r,
  along r at a fixed z, or between any two points. Place them on a map, then drag them or type their
  coordinates. A probe's label gives the value that map draws there: a *Mirrored* map marks the probe
  on both halves, each with its own run's value, and a *Difference* map gives the difference. A
  *Mirrored* map also draws a cut along z on both halves; place or drag it on either one, and
  `nanopnp` keeps its radius. For a cut along r, *Cut values* also averages each field over the
  cross-section, and *Averaged over* says what that covers: an ion's concentration exists in the
  electrolyte alone, while the potential's average takes in the membrane and protein the section
  crosses.
- **Quantities:** the scalar results shown, checked and ordered.
- **Plot groups:** what the views draw. A *map* shows a field with its layers (surface, contours,
  flow arrows, streamlines, the outline and the mesh) on a linear, logarithmic, or
  symmetric-logarithmic colour scale. A *line* shows quantities along a cut, a *section* plot shows
  each quantity's average or integral over the pore's cross-section against z, a *point* graph shows
  a field at the probes across a sweep, and a *global* plot shows a quantity, such as the current,
  against a swept value.

![A map plot group in the Analysis suite: the tree of results and the group's layers and colour settings beside a map of the potential in r and z, with its contours, the fluid's outline and a colour bar](../img/workbench-analysis.png)

## First plots

When you first open a solved project, Analysis adds default plot groups from what the run's model
solves: maps of the potential, of each ion's concentration and, where flow is solved, of the flow
with its arrows; the potential along the axis; and the current against the bias where a sweep varies
it. Use a node's actions (for example *Plot map*, *Compare with shown*, or *Turn in 3D*) to add
more.

Analysis opens with the tree, the selected node's form, and its views; *Lay out as tiles* (in the
View menu and the command palette) lays out a map, a line, the plot against the bias, and the
quantities two by two, and *Reset layout* returns to the default. Every change to the tree,
including a probe moved and the shown run set, is one step that `Ctrl+Z` undoes. The **Edit** menu
and the notice after an undo name each step by what it did to which node, such as *Probe p1 placed*
or *Shown run follows the newest*.

## Maps

- **Streamlines:** choose a vector field under the map group's *Streamlines*, beside its arrows. The
  library traces the lines across the map's window, each with an arrowhead at its middle, once for
  each run and window; a fine mesh may take a second or more the first time.
- **Colour bar:** its title gives the quantity and the unit of its numbers. The numbers between the bar's
  ends are round values, zero among them, and the line under it gives the lowest and highest value of the
  whole field, also when you zoom in. The potential's bar is centred on zero, so it can reach further
  than the values drawn.
- **Value under the pointer:** rest the pointer on a map, and the line under it gives r, z and the value
  drawn there with its unit, in the units you chose in the settings. It is the solved field's own value,
  not one read from the colours. On a *Mirrored* map each half gives its own run's value, and on a
  difference you read the difference itself. The line says *no value here* where the map draws nothing,
  as in the membrane on a difference.
- **Zoom to:** in a map's strip, *Zoom to* fits the view to the *Whole region* or to the *Pore* of the
  run the map draws. A run on a supplied mesh that names no pore wall lists the whole region alone.
- **3D:** a revolution turns the map about the axis through 270°, its materials parted and each
  given an opacity and colour in the group's form. Drag or use the arrow keys to turn it, `+` and
  `-` to zoom, and `0` to fit.

## Compare runs

- **Two runs:** a comparison draws mirrored (the first run at negative r), side by side on one
  colour scale, as their difference with the fluid's outline, or as their relative difference in
  percent. The relative difference divides by the first run's magnitude, or by a floor where that is
  smaller: a thousandth of its largest magnitude unless you type one in the form's *Floor*. A
  difference is drawn as cells, small over the pore and larger in the reservoirs. Its colours are
  centred on zero, so the middle colour means no change, unless you type a range. A difference
  offers the *Linear* and *Symmetric log* scales; a plain logarithmic scale has no zero to centre on,
  so a plot group set to *Log* draws its difference on *Symmetric log*. Its contours are those of the
  difference, and its arrows and streamlines are the first run's; it has no mesh of its own to draw.
  Choose the drawing in the view's strip or the group's form; the open views redraw at once. The
  comparison's form tables *Numbers*: each number both runs record and each ion's current, with their
  difference and its share of the first run's value.
- **Sets of runs:** *Overlay on shown* on a run's node makes a set of the two; check runs
  in or out in the set's form. A line or section plot of a set draws one series per run, and the plot
  against the bias one marker per run.

## Sections, sweeps, and measured data

- **Sections:** *Plot over sections* plots each quantity's average or integral over the pore's
  cross-section against z. For a current density or a velocity, the integral is labelled as a sum of
  the sampled field, which is not the run's current. Turn on *Current* to add the current through
  nine sections between the membrane's two faces, computed by the same method as the run's reported
  current; the plot states how far they depart from it. A section at or beyond a face has no current,
  because there the method no longer separates the two electrodes, and the plot says so.
- **Measured data:** in a plot against the bias, open *Measured data*, name the bias column, the
  measured column and an optional error column with their units, then send a CSV, TSV, or text file.
  `nanopnp` converts each column into SI units, refuses a unit of the wrong kind by its column's
  name, and copies the file into the project's `inputs/` folder. The measured points are drawn as
  markers with error bars. With *Residuals* on, the plot states the simulation less the measurement
  against each line of a sweep (RMSE, MAE, the largest residual and, with error bars, χ²); measured
  points outside the solved biases are counted as left out. The bias must use the same sign
  convention as the run, the trans side less the cis side.
- **Sweeps:** a map over a sweep keeps one colour scale while you step through the points with the
  scrubber in the view's strip. A plot against the bias joins only the points of one sweep, one line
  per value of its other axes; a study's single runs are shown as unjoined markers. Click a point,
  or choose it with the arrow keys and press `Enter`, to make its run the shown run; the plot's
  readout names the run.
- **Tables:** while Analysis is shown, the bottom panel adds *Probes*, *Quantities*, and *Cut
  values* tabs. Type a probe's r or z in its row and press `Enter` to move it; `Escape` restores the
  value read.

## Export

- **Figures and data:** every plot group except a 3D revolution ends its form with *Export*. *Save
  figure* draws the group with Matplotlib as PDF, SVG, or PNG, 85 mm (one journal column) or
  175 mm (a full page) wide, on white, with each drawn run's manifest, case and mesh hashes in the
  file's metadata. On a map that crosses zero, a positive value takes the colour that the *Charge
  colours* setting gives it, as on the screen. *Save data* saves the plotted numbers in SI: a plot as CSV or NPZ, a map as
  NPZ or as VTU on the run's own mesh. The saved figure resembles the view without matching it
  exactly: it takes the plot group's colour scale and range, but not a range you typed for one view
  alone. The *Save PNG* and *Save SVG* of a plot's own *Export* button save what the browser drew,
  and its *Copy CSV* and *Copy LaTeX* copy the plot's table. *Copy LaTeX* gives a `tabular` for
  pdfLaTeX, with symbols written as LaTeX commands, and needs no package. A name in another script
  than Latin or Greek needs LuaLaTeX or XeLaTeX. The same files come
  from `nanopnp project figure` and `nanopnp project data` ([Figures](../outputs.md#figures)).
- **Python:** *Export* also offers *Copy Python* and *Open in Marimo*, described in
  [Python beside the workbench](python.md).
