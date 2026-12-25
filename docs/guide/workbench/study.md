# Study

Under each study, the tree lists **Overview**, **Study setup**, **Sweep**, and **Runs** (with *Runs*
showing the latest status: *no run*, *waiting*, *running*, *solved*, *stopped*, *blocked* where a
check refused the run, *failed* where it broke off, or *out of date* where a model changed after the
newest run was solved; the row's tooltip names the first value that changed). Click `+` beside the
project's name (or run *New study* from the command palette) to pair a molecular, continuum, and
physics model into a new study.

![The Runs tool of the Study suite: the picked run's state beside a convergence plot of residual and update against Newton step, the table of continuation rungs, and the list of runs with bias, current and conductance, a sweep as one row under them](../img/workbench-study.png)

## The tools

- **Overview** summarises the three linked models (with *Open* links to each suite), effective
  physics parameters with units and sources, rendered boundary-condition equations, and a *Case*
  table (toggle *Show the whole case* to inspect defaults too).
- **Study setup** shows the three models, each with *Change…*, a checkbox for each output, and the
  continuation strategy, lets you override exposed parameters under *Values* or any other case field under *More
  values*, and adds unit-checked expressions via *New variable*. Beside the form stands the study's
  column of the project map. A physics model that is solved in one step (such as PNP or
  Poisson-Boltzmann) needs continuation set to `none`, which the workbench does for you when you
  choose the model. If you later choose a model that can use the default ladder of steps,
  continuation stays off and a note says so; press *Turn the ladder on* to restore it.

    Beside the column, or under it in a narrow window, *Before the run* says what *Run study* will do, without running anything:
    whether the study can run (if not, why, with a link to the value to correct), which stages the
    run builds and which it reuses from the store, how long those stages took the last time a run
    built them all, the outputs, the threads, and the study's physics. The time is a record of an
    earlier run, not a prediction. Each value the study sets itself is a link to its field.
- **Sweep** sets which values the study runs over, says how many points that makes and about how long
  they take, and lists every point in the *Points* table. See [Setting up a sweep](#setting-up-a-sweep).
- **Runs** launches studies through the queue and displays three coordinated panels (stacked into
  tabs below 640 px): live *Convergence* plots per continuation rung, a *Rungs* summary table, and
  a *Runs* list with bias, current, and conductance columns. Two more tabs behind *Convergence*,
  *Manifest* and *Differences*, are described [below](#sweeps-manifests-and-differences-in-runs). Clicking a row in *Runs* or the
  bottom queue jumps directly to that run's convergence history. A run solved before one of its
  models changed reads *solved ↻*, and its tooltip names the first value that changed. Where *Rungs* is wider than its
  panel, *More columns* names the columns out of sight and scrolls to them. *Show result* on a run, or
  *Result* on an ended run's line in the bottom queue, opens that run in **Analysis**.
  Cancelling a run stops it at its next check, which in a solve comes after each Newton step; a
  run still going 5 seconds after you cancel it is ended, and the queue shows it as *Stopped*,
  like any run you cancel. While a check refuses the study, *Run study* is held: the form names the
  value and the reason, and a link opens the field to correct. If the study sets the value itself,
  the link opens it under *Values* in **Study setup**, where you can type a new value or reset it. If
  the study names a model file outside the project, the form names that file so you can correct it
  there. If two values are refused, correct them one after the other. *Run sweep* stays available when
  the sweep sets that value itself.

## Run every study

To run every study that has not run yet, open the project map (click the project's name) and press
*Run all not run* beside *New study*. It skips a study that is already waiting or running, and one
that a check refuses.

## Setting up a sweep {#setting-up-a-sweep}

Under *Add axis*, choose what the sweep varies: an exposed value, a variable, or a whole model. Then
choose under *Combine rows as* how the rows make points. The ⓘ beside a name explains it: point at
it, press it, or reach it with Tab.

- **Every combination** runs each value of one row with each value of the others. Type a row's values,
  or have them made: *Linear* and *Logarithmic* steps between two ends, or *Symmetric* steps on both
  sides of zero. The row lists the values it makes. *Origin* is the value the sweep starts from; choose
  the easiest one to solve, usually the smallest bias.
- **Stepped list** takes the first value of every row for the first point, the second for the second,
  and so on. A row with one value keeps it.
- **Sample** draws points at random between each row's *Minimum* and *Maximum*, by Latin hypercube or
  Sobol sampling. The same seed always draws the same points, and *New seed* draws others. Only values
  that are numbers can be sampled.

A sweep set up in the form holds at most 10,000 points.

To use a table of points you already have, choose *Stepped list*, open *Points from a CSV* and pick
a CSV file under *Import points…*. Its first row names the case fields, as in [Points from a CSV
file](../sweeps.md#points-from-a-csv-file). By default the rows are copied into the sweep, where you
can edit them. Turn on *Keep the file linked* first if the sweep should follow the file instead: it
is then planned again whenever the file changes, and *Copy into the sweep* ends the link. If a
linked file is missing or cannot be read, the form says why and *Run sweep* waits until you put the
file back, import another, or remove the axis.

*Points* lists each point's values, its wave, the point it starts from (or *from scratch*), the
stages it builds, and its state. *Plan* counts the points and the waves and estimates the running
time from the study's earlier solves, at the number of *Solves at once* in the settings; run the
study once to get a first estimate. [How long a sweep will
take](../sweeps.md#how-long-a-sweep-will-take) explains what the estimate counts.

In a large sweep the rows appear first. While `nanopnp` checks the points, the stages they build
read *not known yet* and *Run sweep* waits. The table and *Plan* then fill in by themselves: a
sample of 5,000 points takes about half a minute. You can go on editing meanwhile.

Press *Run sweep* to run the points here. To run them on a cluster, choose *Slurm* or *Shell script*
under *Cluster script* and press *Write cluster script*. The files are written into the sweep's own
folder under `sweeps/`, which the form names. They hold this computer's paths, so write them on the
machine that will run them. A Slurm job's time limit is at least two hours, and longer where your
earlier solves suggest that a point may need it.

## Sweeps, manifests, and differences in Runs {#sweeps-manifests-and-differences-in-runs}

After the study's own runs, *Runs* lists each sweep as one row, such as *Sweep over bias, 22 Dec
13:40*, whose *State* counts its points: *3 solved, 1 failed, 1 waiting*. Press the arrow at the
start of the row, or `→` while the row has the focus, to show the points, such as *Point 1 of 5*,
and `←` to hide them. Sweeps are read from the project folder, so they are still listed after you
restart the workbench. Type in *Filter* to keep only the rows that contain a word.

Pick a sweep's row to see its three actions in the form:

- *Cancel sweep…* asks first, then drops the sweep's waiting points and stops its running ones.
  Solved points keep their results.
- *Retry failed* runs again the points that broke off or that a check refused, and no others.
- *Run the rest* runs the points that were stopped, that never ran, or whose record cannot be read.

Both of the last two run each point as the sweep was planned. If you have changed the study since, a
point may be refused, and its row says why. To use the new values, start the sweep again with *Run
sweep*.

Pick a run or a sweep point, then open one of the two tabs behind *Convergence*:

- **Manifest** lists the record that reproduces the run: the files it read, the versions, the mesh,
  the solver settings, and, first, every setting switched away from its validated default.
- **Differences** compares two runs. Choose the second run or point under *Diff with* in the form
  and press *Diff two runs*. The tab lists each case value, manifest entry, and computed number that
  differs, side by side. It leaves out numbers that are equal, and says so when a number is recorded
  by only one of the two runs. To compare the runs' maps, use a comparison in **Analysis**.
