WP8.29: the sweep's generators and the cluster script (FR-24, FR-25, FR-31, FR-39; CON-07; QR-13, QR-16; VER-123, new;
VER-108 (g); WB-46, WB-82, WB-119, WB-144, WB-145; the Phase 8 plan's criteria 14 and 18; RUL-P8.4-12, RUL-8.29-1 to
RUL-8.29-7). The [plan](../docs/plans/phase-8/wp8.29-the-sweeps-generators-and-the-cluster-script.md) records the work,
and [the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it closes.

- **Added**: to the sweep file, `generate:` in place of an axis's `values:`, a recipe of linear, logarithmic or
  symmetric steps. An axis with a recipe and no `origin:` starts at its value nearest zero.
- **Added**: to the sweep file, `sample:`, a Latin hypercube or Sobol sample over ranges, drawn again identically from
  its seed. Each of its points is solved from scratch, all in one wave. The plan and the dataset record the sample.
- **Added**: to the sweep file, `csv:`, the points of a CSV read each time the sweep is planned, and
  `nanopnp sweep import`, which writes the sweep with those points copied in. A project lists, embeds and exports a
  linked CSV.
- **Added**: `nanopnp sweep plan` prints how each axis is made and where it starts, and about how long the sweep will
  take from the times that earlier runs recorded; with `--json`, as `axes`, `workers` and `estimate`.
- **Added**: `nanopnp sweep script`, which writes a script that runs a planned sweep wave by wave and collects its
  dataset, as Slurm job arrays or as one shell script.
- **Added**: `nanopnp sweep run --runs`, the folder that keeps the points' run folders, such as a project's `runs/`.
- **Added**: to the run record, `built_seconds` of each stage taken from the store: the time that building it took in the
  run the record writes over, so that a study run again keeps the basis of its time estimates. A record without the key
  reads as before.
- **Added**: in `nanopnp gui`, *Sweep* makes an axis's values by linear, logarithmic or symmetric steps, shows and sets
  each axis's origin, draws a sample, and imports a CSV of points, linked or copied in. *Plan* says how many points run
  at once and about how long they take, *Points* where each point starts, and *Write cluster script* writes the script
  into the sweep's folder. Its explanations stand behind an (i) symbol by each name, and its names above their boxes
  while the pane is narrow. A sweep set up in the form holds at most 10,000 points.
- **Added**: to the plugin interface, still version 0, a form's table names a field that has no column by the field's own
  label.
- **Changed**: in `nanopnp gui`, a sweep file that does not load says why in *Sweep*, where the form read as one with no
  axis.
- **Changed**: *Before the run* times a run by when its stages were last built, also after the study was run again.
- **Removed**: `examples/05-clya-reference/render_slurm.py`, whose work `nanopnp sweep script` does.
