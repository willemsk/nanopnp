# Sweeps and HPC

A **sweep** evaluates a base case across a grid of parameter values—such as a current–voltage
curve, a salt-concentration series, a model ablation study, or any Cartesian product of parameters.
Sweeps are defined in YAML files using `schema: nanopnp/sweep/v0.5`.

## Defining a sweep

```yaml
schema: nanopnp/sweep/v0.5
name: iv
base: pore.case.yaml
workers: 4                     # optional; overridden by `sweep run --workers`
axes:
  - name: bias
    path: boundary_conditions.bias_V
    origin: 2
    values: [-0.1, -0.05, 0.05, 0.1]
  - name: salt
    path: electrolyte.concentration_M
    values: [0.1, 0.5, 1.0]
```

- **`base`** points to the base case file (resolved relative to the sweep file).
- **`axes`** defines each swept dimension. Provide `path` and `values` to vary a single dotted case
  field, or `assignments` (a list of path-to-value mappings) to switch multiple fields together—for
  example, toggling several corrections at once in an ablation study (see
  [`docs/sweeps/phase1-reference.sweep.yaml`](https://github.com/willemsk/nanopnp/blob/main/docs/sweeps/phase1-reference.sweep.yaml)).
- **`origin`** sets the starting index along each axis (defaulting to the first value, or to the
  value nearest zero for [generated steps](#generated-steps)).
- **Up-front validation:** Every point in the Cartesian product is expanded and validated during
  planning so misspelt field paths, type errors, or incompatible physics fail immediately rather
  than hours into a cluster job. Planning also [checks the meshes](#mesh-check).

Besides listing `values` explicitly, an axis can generate steps parametrically, draw a random
sample, or load points from a CSV file.

### Generated steps

Replace `values` with `generate` to compute evenly spaced, logarithmic, or mirrored sequences:

```yaml
axes:
  - name: bias
    path: boundary_conditions.bias_V
    generate: {kind: symmetric, max: 0.15, count: 3}
  - name: salt
    path: electrolyte.concentration_M
    generate: {kind: log, start: 0.01, stop: 1.0, count: 5}
```

| `kind` | Keys | Generated values |
|---|---|---|
| `linear` | `start`, `stop`, `count` | `count` evenly spaced values including both endpoints |
| `log` | `start`, `stop`, `count` | `count` geometrically spaced values (both endpoints must be nonzero with the same sign) |
| `symmetric` | `max`, `count`, `zero` | `count` mirrored values on each side of zero up to `max` (add `zero: true` to include `0`) |

The recipe remains in the YAML file and is evaluated on each read. Values are rounded to 12
significant figures so opposite biases pair cleanly for
[current rectification](#current-rectification). Unless `origin` is set, the axis starts from the
value closest to zero.

### Random samples

To explore several parameters without a full Cartesian grid, replace `path` and `values` with
`sample`:

```yaml
axes:
  - name: conditions
    sample:
      method: latin_hypercube    # or sobol
      count: 32
      seed: 7
      ranges:
        boundary_conditions.bias_V: {min: -0.15, max: 0.15}
        electrolyte.concentration_M: {min: 0.05, max: 2.0, scale: log}
```

- Identical `method`, `count`, `seed`, and `ranges` always produce the same points (all four are
  recorded in the plan and collected dataset).
- `scale: log` samples logarithmically across decades (`min` must be positive).
- A Sobol sample covers its ranges evenly only where `count` is a power of 2; `nanopnp` warns on
  other counts.
- Sampled points are not adjacent on a grid, so no point warm-starts from another along the sample
  axis and `origin` does not apply to it. A sweep with no grid axis therefore solves every point from
  scratch, all in parallel.

### Points from a CSV file

Reference an existing parameter table with `csv`:

```yaml
axes:
  - name: measured
    csv: measured-conditions.csv
```

```text
boundary_conditions.bias_V,electrolyte.concentration_M
0.05,0.15
0.10,0.15
0.10,1.0
```

The header row names dotted case fields and each subsequent row defines one point (relative paths
resolve beside the sweep file). Planning reads the CSV dynamically, while a saved `plan.json` is
self-contained. To inline the CSV rows into a standalone sweep file (removing the external link):

```console
$ nanopnp sweep import iv.sweep.yaml --out iv-imported.sweep.yaml
```

The original sweep file is untouched (YAML comments are not preserved in the copy). Linked CSVs
cannot assign `models.` fields—use `assignments` instead. Inside a project, `nanopnp project embed`
copies linked CSVs into `inputs/`, and project export includes them automatically.

## Waves and warm starts

![A grid of bias and salt as a warm-start tree with its wave numbers and one failed point, beside the barrier axes](../assets/figures/sweep-waves-light.svg#only-light)
![A grid of bias and salt as a warm-start tree with its wave numbers and one failed point, beside the barrier axes](../assets/figures/sweep-waves-dark.svg#only-dark)

A sweep solves outwards from its origin, so each point starts from a solved neighbour and the points of one wave can run in parallel.
{ .np-caption }

Rather than solving every point cold from scratch, `nanopnp` builds a dependency tree rooted at
`origin`. Each point warm-starts from its **parent** (one grid step closer to the origin), skipping
the full continuation ladder whenever possible.

Points at the same graph distance from the origin form a **wave** and execute in parallel. Place
`origin` at the numerically easiest operating point (typically the lowest bias and salt
concentration) so every outward step is small. If a parent fails, is missing, or causes a
warm-started solve to fail, the child automatically falls back to the full continuation ladder from
scratch and records the fallback reason in its manifest.

Axes across which solutions cannot transfer cleanly act as **warm-start barriers**, starting an
independent tree for each value along that axis:

- model files (`models.`), physics model, flow switch, element orders, stabilisation mode,
  logarithmic concentrations, and grounded electrode;
- `physics.dielectric_gradient_forces`, `physics.terms`, the permittivity correction and `outputs`,
  where they change the fields that the solve finds;
- anything that moves the mesh: `inputs.mesh`, `numerics.mesh`, `structure`, `geometry`,
  `inputs.profile`, and `charge.exclusion_offset_nm`; where the mesh is built from protonated atoms,
  also `charge.ph`, titration method, force field, and residue state or radius edits;
- salt, temperature, and other `electrolyte` axes that change the wall element size under
  `wall_h_nm: auto`.

## Running a sweep locally

```console
$ nanopnp sweep plan iv.sweep.yaml --store store
$ nanopnp sweep run <plan.json> --store store --workers 4 --csv
```

`nanopnp sweep plan` validates every point, writes `plan.json` into `store/sweeps/<name>-<hash>/`
(or `--directory`), and prints axis definitions, per-wave index ranges, and a
[runtime estimate](#how-long-a-sweep-will-take). `nanopnp sweep run` executes wave by wave across
independent worker processes (each pinned to one BLAS thread) and writes `dataset.json` (plus
`dataset.csv` with `--csv`).

By default, `sweep run` completes the entire sweep and exits `0` even if difficult corner points
fail to converge—each point's status and exit code are recorded in the dataset. Pass `--fail-fast`
to abort on the first failure instead. Every sweep point is a standard `nanopnp` run with its own
directory and manifest, verifiable with `nanopnp reproduce <member-run-dir>`.

If the operating system kills a worker (typically due to out-of-memory), `nanopnp` retries the
interrupted points sequentially before resuming parallel execution; a point killed a second time is
recorded as failed with a memory diagnostic while the remaining points proceed. Reduce `--workers`
if memory is tight, as each worker holds a full solve in RAM.

For a study of a workbench project, `nanopnp project run <project> <study> --sweep` runs its sweep
one point at a time and accepts a time limit
([Projects from a terminal](running.md#projects-from-a-terminal)).

In the browser workbench, configure sweeps in a study's **Sweep** tool
([Setting up a sweep](workbench/study.md#setting-up-a-sweep)) and monitor, cancel, or retry them in
**Runs** ([Sweeps, manifests, and differences in Runs](workbench/study.md#sweeps-manifests-and-differences-in-runs)).

### Mesh check

Wall corrections read the distance to the pore wall, and a mesh that is too coarse there gives a
wrong distance. `nanopnp sweep plan` therefore builds each different mesh of the sweep once, checks
it, and keeps it in the store for the points that solve on it. A mesh that fails the check stops the
plan and names its point, so you can set a smaller `numerics.mesh.wall_h_nm` before anything is
solved.

```text
meshes   2 checked, 1 left to its first point
```

Expect about 10 seconds for each different mesh of a typical pore. Two kinds of mesh are left until
their first point runs:

- **Meshes drawn from a structure file** whose outline is not in the store yet, because drawing it
  takes minutes. Run one point first and plan again to have them checked.
- **Meshes that cannot be built.** The plan prints a warning with the reason, and only the points on
  that mesh fail.

Add `--no-mesh-check` to skip the check and build nothing. From Python, `Session.sweep` takes
`check_meshes=False`.

### Estimated run time {#how-long-a-sweep-will-take}

`nanopnp sweep plan` prints an estimated wall-clock runtime at the end of its output:

```text
estimate About 2 h 10 min at 4 workers, from 12 earlier solves of this base case.
         the longest point takes about 9 min
```

The estimate sums median stage timings from prior runs and sweeps of the same base case in the
store (plus `--directory`), counts only uncached stages, and divides each wave across the sweep
file's `workers`:

- **No prior runs:** No estimate is printed until at least one solve exists—run the base case or
  wave 0 (`nanopnp sweep run <plan.json> --wave 0`) and re-plan.
- **Finer meshes still to solve:** A sweep over `numerics.mesh.size_scale` that requests
  `mesh_error` prints no estimate while a point on one of its finer meshes has not been solved.
- **Before warm-start timings exist:** Every point is estimated as a full cold solve, so the output
  notes that the actual sweep will likely be faster.
- **Varying solve times:** The estimate can be well off where solve times differ much across the
  sweep. Re-plan after a wave or two for a sharper one; completed points are excluded.

## Running a sweep on an HPC cluster

`nanopnp` requires no scheduler Python library—one command generates ready-to-submit scripts from
a planned sweep. Because generated scripts embed absolute paths, run `sweep plan` and `sweep script`
on the cluster itself.

### SLURM

```console
$ nanopnp sweep script <plan.json> --scheduler slurm --store <store> --time 04:00:00 \
    --directive account=<account> --directive partition=<partition>
```

This writes `submit.sh`, `submit.member.sbatch`, and `submit.collect.sbatch` beside the plan (or at
`--out`). Review the scripts and run `bash submit.sh` on the login node to submit each wave as a
dependent job array followed by a final collection job.

| Option | Default | Meaning |
|---|---|---|
| `--time` | `02:00:00` | Wall-time limit of each job, the collection job included |
| `--concurrency` | `64` | Maximum concurrent array tasks |
| `--array-size` | `1000` | Maximum tasks per job array (larger waves split automatically; keep below your cluster's `MaxArraySize`, commonly `1001`) |
| `--directive NAME=VALUE` | none | Extra `sbatch` directive applied to every job (repeatable) |
| `--workdir` | current directory | Job working directory (logs go to `<workdir>/slurm-logs/`) |

Failed points never block downstream waves: children whose parent failed automatically fall back to
solving from scratch.

### Other schedulers and workstations

```console
$ nanopnp sweep script <plan.json> --scheduler shell --store <store> --workers 16
```

This generates a standalone `run.sh` that runs waves in order (`--workers` points concurrently,
overridable via the `WORKERS` environment variable) and collects the dataset. Use it directly on a
workstation, inside a single allocation, or as a template for PBS, LSF, or other schedulers.

### Keeping a project's runs together

For a sweep belonging to a workbench project, pass `--runs <project-folder>/runs` to `sweep script`
or `sweep run` so member runs land where the project lists them (the workbench's *Write cluster
script* button sets this automatically).

### Dispatching individual points

You can also execute any single point by index:

```console
$ nanopnp sweep run <plan.json> --store <store> --index <point-index>
```

With `--index`, `sweep run` exits with that individual point's exit code so your scheduler tracks
per-task status directly (`--workers > 1`, `--fail-fast`, and `--csv` are rejected alongside
`--index`). Run waves in order using the index ranges printed by `sweep plan`, then assemble the
dataset once all tasks finish:

```console
$ nanopnp sweep collect <plan.json> --csv
```

Unfinished points are reported as not dispatched. Because relative paths inside cases always resolve
beside the base case file, cluster tasks can execute from any working directory. See
[example 05](../_generated/examples/05-clya-reference.md) for a complete SLURM submission.

## Current rectification

Current rectification ([Siwy (2006)][siwy2006]) compares ionic current magnitudes at opposite biases
(`+V` vs `−V`), so `nanopnp` computes it during sweep collection rather than in a single-point run.
The collector pairs points differing only in the sign of `boundary_conditions.bias_V` and writes
the ratios to `dataset.json` (inspect with `nanopnp inspect <sweep-dir>/dataset.json`).

Requesting `rectification` in `outputs:` without opposite-bias pairs (or without `current`) fails
immediately during sweep planning.

## Mesh-error estimation {#the-mesh-error}

To estimate how close your computed quantities are to the continuum (infinitely fine mesh) limit,
run `nanopnp mesh-error` on any case that builds its own mesh:

```console
$ nanopnp mesh-error pore.case.yaml --store store
dataset   store/sweeps/cylinder-d7ee9491cf37/dataset.json   4 points: 4 ok
id            status  size_scale  current_A  conductance_S
3c2bfd8d537e  ok      1           2.456e-10  9.826e-09
bf237b779424  ok      0.6667      2.454e-10  9.815e-09
df71272e0e2e  ok      0.4444      2.452e-10  9.809e-09
381e2b02606a  ok      0.2963      2.451e-10  9.806e-09
mesh error
quantity        value        order  bar        bar/|value|  verdict
conductance_S   9.8256e-09   1.749  2.945e-11  0.003        asymptotic
current_A       2.4564e-10   1.749  7.363e-13  0.003        asymptotic
currents_A.Cl-  1.48289e-10  1.748  4.446e-13  0.003        asymptotic
currents_A.Na+  9.73511e-11  1.75   2.917e-13  0.003        asymptotic
```

This runs a 4-point refinement sweep (`numerics.mesh.size_scale` divided by `1`, `1.5`, `2.25`, and
`3.375`), estimates the observed convergence order for each scalar quantity, and computes a Grid
Convergence Index (GCI; [Roache (1994)][roache1994]; [Celik et al. (2008)][celik2008])
discretisation error bar around the value on your original mesh. Expect the 4-mesh ladder to cost
roughly 8–12× a single run.

| Verdict | Meaning | Error bar |
|---|---|---|
| `asymptotic` | Two or more consistent convergence orders within the element family's expected range | `1.25 ×` extrapolated error |
| `not-asymptotic` | Only one order available, or successive orders disagree | `3 ×` extrapolated error |
| `no-order` | Non-monotonic convergence or order below `0.5` | `3 ×` largest change from base mesh |
| `floor` | Changes between meshes fall within `10 × numerics.nonlinear.rtol` (solver tolerance noise) | `3 ×` largest change, floored at solver noise |

If a point fails or consecutive meshes differ by too few elements (growth factor below `1.21`), an
explanation is recorded in `mesh_error_notes` instead of an error bar. `mesh-error` measures error
from uniform mesh sizing (`size_scale`), not mesher grading, and does not apply to externally
supplied meshes.

The refinement sweep runs at the bias of the case, so it leaves `rectification` and
`reversal_crossing` out where the case requests them.

From Python, call `Session.mesh_error(case, meshes=4, ratio=1.5)` to customise the number of meshes
or refinement ratio (3 meshes cost ~4–5× a single run and use the conservative `3×` safety factor).
You can also include `mesh_error` in `outputs:` for any custom sweep that varies
`numerics.mesh.size_scale` across three or more values; `nanopnp` computes a separate refinement
ladder for each combination of the other axes.

<!-- bibliography-refs:start -->
[celik2008]: ../reference/bibliography.md#celik2008
[roache1994]: ../reference/bibliography.md#roache1994
[siwy2006]: ../reference/bibliography.md#siwy2006
<!-- bibliography-refs:end -->
