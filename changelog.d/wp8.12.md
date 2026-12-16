WP8.12: the tree of results, the Analysis suite in the rebuilt workbench (FR-32; §5.3.3; §5.3.5; QR-13, QR-16;
VER-112, new; VER-103 (m); ADR-004's *Plugins*; WB-21, WB-54 to WB-63, WB-103, WB-107, WB-113 to WB-118;
RUL-P8.3-4; RUL-8.12-1 to RUL-8.12-10, RUL-8.12-12 to RUL-8.12-15; REV-268, REV-273's point 1, REV-275's point 2,
REV-7.18-1, REV-8.09-1, REV-8.12-1, REV-8.12-2, REV-8.12-3, REV-8.12-5, REV-8.12-6, REV-267 and REV-8.12-4 in
part). The [plan](../docs/plans/phase-8/wp8.12-the-tree-of-results.md) records the work,
[the design round](../docs/design/reviews/2026-12-15-analysis.md) its layout, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, the Analysis suite. A tree of results takes the project tree's place while Analysis is
  shown: *Data* (*Shown run*, each study with its runs and its sweeps' points, comparisons and revolutions),
  *Definitions*, *Probes and cuts*, *Quantities* and *Plot groups*. A plot group is a map with its layers (surface,
  contours, arrows, outline, mesh) on a linear, log or symmetric-log scale, a line along a cut on the axis or across
  it, a point graph of a field at the probes over a sweep, or a quantity against a swept value. Two runs draw mirrored,
  side by side on one bar, or as their difference with the outline on; a map over a sweep keeps one scale while its
  scrubber steps through the points; a revolution turns the map through 270° in a 3D view, each material with its
  opacity and colour. Each view's strip chooses the run, the sweep's point and the two runs' drawing, and the open
  views redraw at once. Analysis opens with the tree, the form and one view; *Lay out as tiles* lays out four views.
- **Added**: *Probes*, *Quantities* and *Cut values* as bottom-panel tabs while Analysis is shown; a probe's r and z
  are typed in its row. *Result* on an ended run's queue line, *Show result* in Study's *Runs* and a point picked on
  the current against the bias each show that run in Analysis, the plot's readout naming it; *Follow newest* sets the
  shown run back to the project's newest. A run's deviations from the validated defaults are a mark on its node and
  one line heading its form; a run whose solve left the store offers *Solve again*.
- **Added**: a solved project's results file gets default plot groups once, from what the run's model declares: maps
  of the potential, of each ion's concentration and of the flow with its arrows, the potential along the axis, and
  the current against the bias where a sweep varies it. Every edit of the tree, a probe moved and the shown run set
  among them, is one step of the undo history, which the *Edit* menu and the undo's notice name by what it did to
  which node, such as *Probe p1 placed*.
- **Added**: to `results.yaml` (`nanopnp/results/v0.9`, each new key with its default), `line`, `point` and `global`
  plot groups beside `map`, a map's `layers`, `scale`, `materials` and `boundary`, and `defaults_written`; a run entry
  naming no study follows the project's newest run. `Project.results.fields`, `scale_of`, `defaults` and `mesh`;
  `api.results.differences`; `plot.data.field_arrows`, `revolved` and `cell_materials`; `post.fields.fluid_box_nm`.
- **Added**: to the plugin interface, still version 0: `workbench.trees.register` (a suite's own tree, its nodes,
  actions and `layOut()`); a plot's `picks` with a pick write that may answer `{said}`; `views:revolved`; a table's
  editable number cells (`edits=`, `edit=`); scenes' `choosers`; `context.named(words)`, which names the undo step
  a write makes; and the commands `app:reopen-views`, `app:toggle-rail` and `app:toggle-properties`, the last two
  taking `{folded, px}`.
- **Changed**: in `nanopnp gui`, a map drawn on one side of the axis starts at r = 0 at the plot's left edge and uses
  the rest of the width to the right, in every suite; the difference of two runs is sampled on in r to where both
  fluids end. A map plot group's icon is a square shaded in bands.
- **Changed**: in `nanopnp gui`, every number is written with the true minus sign (−) and, where no SI prefix fits,
  a raised power of ten, `1.02 × 10⁻¹⁶` rather than `1.02e-16`; a number box shows its minus so and accepts either
  minus as typed. The catalogue labels a concentration with its ion's charge raised, *Na⁺ concentration*.
- **Changed**: a field is named in a map, a cut and a table by the run's `physics.names`, else the catalogue's label,
  the first run's over two runs; a run is named by its label, else its study with its bias or sweep values, and its
  time where names tie.
- **Fixed**: a moved project's run writes its fields from the project's own store, not the one its record names. A
  moved or exported project's run reads the inputs copied into it: the export writes the copy's `case.yaml`, and the
  case its manifest embeds, naming the copy's inputs, the manifest's hash unchanged.
- **Fixed**: an exported project's sweep reads the copy's runs: the export names each member's run folder at its
  place in the copy, in its member record and its sweep's dataset, and a moved project's sweep reads its own runs.
- **Fixed**: a comparison saved as `shown` no longer takes the id of Analysis's shown run: it is read in as
  `shown-comparison`, and a results file's entry `shown` that is no run is renamed so at its read, each rename said
  in the log.
