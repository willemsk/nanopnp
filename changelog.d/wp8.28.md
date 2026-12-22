WP8.28: Study's runs and setup (FR-25, FR-27, FR-31, FR-32; QR-13, QR-16; VER-121, new; VER-102 (o), VER-103 (z) and (aa),
VER-108 (c) and (h); WB-82, WB-98, WB-102, WB-138, WB-140 to WB-143; the Phase 8 plan's criterion 14; RUL-P8.4-16, RUL-8.28-1
to RUL-8.28-6; REV-8.10-5, REV-8.28-1). The [plan](../docs/plans/phase-8/wp8.28-studys-runs-and-setup.md) records the work, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it closes.

- **Added**: `Project.runs.sweep_points`, a sweep's points as `SweepPoint`, each with its status, its run folder and its
  numbers, read from the sweep's folder, an unreadable member being that point's and no refusal;
  `api.results.manifest_differences`, the paths at which two runs' manifests differ; and `Project.studies.preflight`, a
  `Preflight` of the stages a run would build and reuse, how long they took last time, the values the study sets
  itself and its outputs, no stage being run for it.
- **Added**: in `nanopnp gui`, *Runs* lists each sweep of the study as one row, "Sweep over bias, 22 Dec 13:40", which
  counts its points by state and opens to show them, also after a restart. A box filters the list.
- **Added**: in `nanopnp gui`, a picked sweep's form holds *Cancel sweep…*, which asks first and leaves solved points
  their results, *Retry failed* and *Run the rest*, each naming its count.
- **Added**: in `nanopnp gui`, two tabs behind *Convergence*: *Manifest*, the picked run's manifest with the switches
  away from the validated default first, and *Differences*, each case value, manifest value and number that differs
  between it and the run or point chosen under *Diff with*.
- **Added**: in `nanopnp gui`, *Before the run*, beside the study's column on its map, says whether the study can run, what the run
  builds and reuses, how long that took last time, its outputs, threads and physics, and the values the study sets
  itself, each a link; and *Run all not run* on the project map queues each study that has no run.
- **Added**: in `nanopnp gui`, the right edge of a table's column head sets the column's width, by a drag or by the
  arrow keys; a double click, or Enter, shows the longest text whole and then gives the width back, and *Show the
  table's texts whole* in the *View* menu does so for every column. A width lasts until the page is loaded again.
- **Added**: to the plugin interface, still version 0, a table's `levels`, `opens` and `fold`, rows shown and hidden
  under a row; a scene's `pace_ms`, the least time between two reads; a form note's `quiet`, which a screen reader is
  not told of; `columns` of a `multi`
  field; and a table's `fit`, its columns sharing the view's width.
- **Changed**: a sweep's member that is cancelled leaves the record of its point's earlier solve in place, where it
  wrote *cancelled* over it.
- **Changed**: in `nanopnp gui`, a table of more than 200 rows draws the rows near the visible ones alone, its copy,
  filter, sort and keys acting on all of them.
- **Changed**: in `nanopnp gui`, *Outputs* is a checkbox per output, in two columns where the pane is wide enough.
- **Changed**: in `nanopnp gui`, *Runs* reads a run's record once while its file stands, and its views read a moving
  run at most every 500 ms.
- **Changed**: in `nanopnp gui`, a screen reader is no longer told of each Newton step of the picked run, nor of each
  point of a sweep: the queue's spoken line reads "Queue running" until nothing waits or runs.
- **Fixed**: in `nanopnp gui`, a value the study sets itself no longer widens *Values* past a narrow pane, cutting every
  box in it: each label stands above its box there.
- **Fixed**: in `nanopnp gui`, the tabs of an area too narrow for them scroll sideways, the tab shown brought into sight;
  those past the edge could be neither seen nor pressed.
- **Removed**: the header *The sweep's points* in *Runs*, whose points stand under their sweep's row.
