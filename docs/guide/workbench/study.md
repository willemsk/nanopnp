# Study

The **Study** suite combines a molecular, continuum, and physics model into a runnable study,
executes single solves or parameter sweeps, and tracks solver convergence. Under each study, the
tree lists **Overview**, **Study setup**, **Sweep**, and **Runs** (badged with the latest status:
*no run*, *waiting*, *running*, *solved*, *stopped*, *blocked*, *failed*, or *out of date*).
*Blocked* means a check refused the run, *failed* that it broke off, and *out of date* that a model
or parameter set changed after the newest run was solved (the tooltip names the first change). Click
`+` beside the project name—or run *New study* from the command palette—to create a study.

![The Runs tool of the Study suite: the selected run's state beside a convergence plot of residual and update against Newton step, the table of continuation steps, and the list of runs with bias, current and conductance, a sweep as one row under them](../img/workbench-study.png)

## Tools

- **Overview:** Summarises the three linked models (with *Open* shortcuts to each suite), effective
  parameters with units and sources, rendered boundary-condition equations, and a *Case* table
  (toggle *Show the whole case* to include defaults).
- **Study setup:** Pairs the three models (each with *Change…*), selects requested outputs and the
  continuation strategy, overrides exposed values under *Values* (or any case field under *More
  values*), and defines unit-checked expressions under *New variable*.
    - Selecting a single-step physics model (such as `pnp` or `pb`) sets continuation to `none`
      automatically; choosing a model that admits the ladder again (`epnp-ns` or `pnp-ns`) leaves it
      off and shows a note with *Turn the ladder on* to restore it.
    - Beside the study's project-map column, **Before the run** previews what *Run study* will do
      without running anything: validation status (linking directly to any blocking field), which
      stages will compute vs reuse cached artefacts, previous stage durations (historical records,
      not predictions), requested outputs, thread count, and active physics.
- **Sweep:** Configures parameter axes, previews the point grid and estimated runtime, and inspects
  all points in the *Points* table ([Setting up a sweep](#setting-up-a-sweep)).
- **Runs:** Launches solves through the queue and displays three coordinated panels (stacking into
  tabs below 640 px): live *Convergence* plots per continuation step, a *Continuation steps* table
  (*More columns* jumps to off-screen columns), and a *Runs* list showing bias, current, and
  conductance (with *Manifest* and *Differences* tabs behind *Convergence*; see
  [below](#sweeps-manifests-and-differences-in-runs)).
    - Click any row in *Runs* or the bottom queue to inspect its convergence history; click *Show
      result* (or *Result* in the queue) to open it in **Analysis**. Out-of-date runs show *solved ↻*
      with a tooltip naming the first changed parameter.
    - Cancelling a run stops at the next Newton-step checkpoint (force-terminating after 5 seconds as
      *Stopped*).
    - If validation blocks the study, *Run study* stays disabled with a diagnostic and link to the
      offending field (or external model file path); fix multiple issues one by one. *Run sweep*
      remains enabled if the sweep itself overrides the blocked field.

## Running all studies at once

Open the project map (click the project name) and click *Run remaining* beside *New study* to
queue every unrun study that passes validation (skipping studies already waiting, running, or
blocked).

## Setting up a sweep {#setting-up-a-sweep}

Under *Add axis*, select an exposed value, study variable, or whole model to vary, then choose how
axes combine under *Sweep type* (hover or focus any `ⓘ` icon for inline help):

- **Every combination:** Cartesian product across all axes. Enter values manually or generate
  *Linear* or *Logarithmic* steps between two ends, or *Symmetric* steps on both sides of zero.
  *Origin* is the value the sweep starts from; choose the easiest to solve (usually the smallest
  bias).
- **Stepped list:** Takes the first value of every row for the first point, the second for the
  second, and so on (a row with one value keeps it).
- **Sample:** Draws random points between each axis's *Minimum* and *Maximum* using Latin hypercube
  or Sobol sampling (numeric fields only). Identical seeds reproduce identical points; click *New
  seed* to change the draw.

Form-configured sweeps support up to 10,000 points.

To load a pre-built table of points, choose *Stepped list*, open *Points from a CSV*, and click
*Import points…* ([Points from a CSV file](../sweeps.md#points-from-a-csv-file)). Rows are copied
into the sweep for editing by default; enable *Keep the file linked* before importing to re-plan
automatically whenever the CSV changes (click *Copy into the sweep* to unlink). Missing or
unreadable linked CSVs disable *Run sweep* with a diagnostic until fixed.

The *Points* table lists each point's assignments, wave, warm-start parent (or *from scratch*), the
stages it builds (*nothing new* where all of them are stored), and status. *Plan* counts points and
waves and estimates runtime from earlier solves using your *Parallel solves* setting, to which it
links ([Estimated run time](../sweeps.md#how-long-a-sweep-will-take)). For large sweeps (e.g. 5,000
sampled points, ~30 s to plan), rows appear immediately. While `nanopnp` checks them, their stages
read *not known yet* and *Run sweep* waits; you can keep editing.

Click *Run sweep* to execute locally, or choose *Slurm* or *Shell script* under *Cluster script*
and click *Write cluster script* to save submission files under `sweeps/` (generate scripts on the
cluster itself so embedded paths match; Slurm wall-time limits default to at least 2 hours and
scale up if earlier solves indicate longer runtimes).

## Sweeps, manifests, and differences in Runs {#sweeps-manifests-and-differences-in-runs}

In **Runs**, each sweep appears as a single expandable row (e.g. *Sweep over bias,
2026-12-22T13:40:06+01:00*) summarising point counts (*3 solved, 1 failed, 1 waiting*). The time is
the local one of the computer that runs the workbench, with its offset from UTC. Expand with the
row chevron or `→` (`←` collapses), and use *Filter* to match rows by text. Sweeps persist in the
project folder across workbench restarts.

Selecting a sweep row exposes three actions:

- **Cancel sweep…** (prompts first) drops waiting points and stops running ones while keeping
  completed results.
- **Retry failed** re-runs only points that failed or were blocked.
- **Run the rest** executes stopped, unrun, or unreadable points.

Both *Retry failed* and *Run the rest* reuse the original sweep plan (if subsequent study edits
make a point invalid, its row explains why; click *Run sweep* to plan and run with the new study
settings).

Select any run or sweep point to inspect the two tabs behind *Convergence*:

- **Manifest:** Displays the complete provenance record—input hashes, library versions, mesh
  metrics, solver settings, and (listed first) any deviations from the validated ePNP-NS defaults.
- **Differences:** Select a second run under *Diff with* and click *Diff two runs* for a side-by-side
  table of every case field, manifest entry, and computed quantity that differs (omitting identical
  values and flagging fields present in only one run). To compare spatial fields visually, create a
  comparison in **Analysis**.
