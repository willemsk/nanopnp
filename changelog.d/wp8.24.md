WP8.24: the results extended (FR-23, FR-28, FR-32, FR-44; NUM-23, NUM-24, NUM-26; §5.3.5; QR-13; VER-114, new;
WB-26, WB-56; the Phase 8 plan's criterion 18; RUL-8.24-1 to RUL-8.24-3). The
[plan](../docs/plans/phase-8/wp8.24-the-results-extended.md) records the work, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, a map group's *Streamlines* of a vector field, beside its arrows: lines traced by the
  library with a fourth-order Runge–Kutta step in arc length, each checked against two half steps, each line
  carrying an arrowhead at its middle, traced once per map and kept.
- **Added**: in `nanopnp gui`, a cut between two points. A cut along r or z becomes one by its form's *Line*; each
  end's r and z are typed in its form, and the last such cut's ends are dragged on a map. *Cut values* gains the
  average over the section for a cut along r at a fixed z.
- **Added**: a `section` plot group, *Plot over the sections* on a run, a comparison or a set: each quantity's
  average or integral over the pore's cross-section against z, a series per run. With *Current*, it adds the
  current through nine sections strictly between the membrane's faces, by the same exact method as the run's
  current, and states its largest departure from it; a section at or beyond a face has no current, and the plot
  says why.
- **Added**: sets of runs. *Overlay with the shown run* makes a set of the two; a set's form checks its runs in and
  out, at least two. A line or section plot draws a series per run of a set, and the plot against the bias a
  marker per run.
- **Added**: a comparison's fourth drawing, *Relative difference*: the second run less the first over the larger of
  the first's magnitude and a floor, in percent on a diverging bar, the floor a thousandth of the largest magnitude
  unless typed in the form's *Floor*. A comparison's form tables *How their numbers differ*: each number both runs
  record and each species' current, both values, their difference and its share.
- **Added**: measured data. A global group's form, section *Measured data*, sends a CSV, TSV or text file and maps
  its columns by header and unit; the library reads it into SI, refusing a missing column, a cell that is no number
  and a unit of another dimension, each by the column's name, and copies it into the project's `inputs/`. The plot
  draws it as markers with error bars and, with *Residuals*, states under it the simulation less the measurement
  against each line of a sweep: RMSE, MAE, the largest and, with error bars, χ²; a measured point beyond a line's
  solved biases is counted as left out.
- **Added**: *Export* at the end of each plot group's form (a revolution's aside): *Save the figure* as PDF, SVG or
  PNG, 85 or 175 mm wide, a PNG at 300 or 600 dpi, on white, drawn by Matplotlib with each drawn run's manifest, case
  and mesh hashes in the file's metadata; and *Save the data*, a plot as CSV or NPZ and a map as NPZ or as VTU on
  its run's own nodes, in SI under the stored keys. A view keeps *Save PNG* and *Save SVG*.
- **Added**: `nanopnp project figure <project> <group> --out <file> [--width-mm] [--dpi]` and
  `nanopnp project data <project> <group> --out <file>`, the format chosen by the suffix.
- **Added**: to `results.yaml` (`nanopnp/results/v0.9`, each new key with its default, so a file written before
  reads as it did): a cut's `axis: points` with `ends_nm`; a map's `layers.streamlines`, view `relative` and
  `relative_floor`; `set` and `dataset` data entries; the `section` group; a global group's `residuals`; and each
  group's `export`. A set's run with no record and a dataset whose file is lost are each listed by `problems()`.
- **Added**: `Project.results.section_currents`, `add_dataset`, `dataset`, `residuals`, `export_figure` and
  `export_data`; `RunResult.section_currents` and `RunData.section_currents`; `api.results.quantity_differences`;
  `FieldDifference.relative`; `post.streamlines.trace`; `post.sections.section_values` and `section_currents`;
  `post.datasets.read_dataset` and `residuals`; `plot.data.field_streamlines`, `segment_cutline`, `cut_samples`,
  `sweep_lines`, `pore_window` and `difference_grid`; `plot.groups.map_figure`, `plot_figure` and `save_figure`.
- **Added**: to the plugin interface, still version 0, a plot series' `errors` (an error bar's half-length per
  sample) and `joined` (false draws markers alone).
- **Changed (break)**: `nanopnp.gui.web.analysis.pore_window` moves to `nanopnp.plot.data.pore_window`, so that
  the export draws a map's close-up without the workbench. *Migration*: import it from `nanopnp.plot.data`.
