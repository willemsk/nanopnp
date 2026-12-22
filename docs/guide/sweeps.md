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
- **`origin`** sets the starting index along each axis (default `0`).
- **Up-front validation:** Every point in the Cartesian product is expanded and validated when the
  sweep is planned. Misspelt field paths, type errors, or incompatible physics combinations fail
  immediately at planning time rather than hours into a cluster job.

## Waves and warm starts

Rather than solving every sweep point cold from scratch, `nanopnp` builds a dependency tree rooted
at the `origin` point. Each point warm-starts from its **parent** (one grid step closer to the
origin), skipping the full continuation ladder whenever possible.

Points at the same graph distance from the origin form a **wave** and can run completely in
parallel. Place `origin` at the numerically easiest point (typically the lowest bias and lowest
salt concentration) so every step outward is small. If a parent fails or has not been run yet, its
child automatically falls back to the full continuation ladder and notes why in its manifest. If the
solve that starts from the parent's solution fails, the point is solved again from scratch, and its
manifest says why.

Certain axes act as **warm-start barriers** because solutions cannot transfer cleanly across them:
changing the mesh (`inputs.mesh`, `numerics.mesh`), element orders, stabilisation mode, physics
model, flow switch, or grounded electrode starts an independent tree at each value along that
axis. For a mesh built from a protein structure with protonated atoms, the pH, the titration method,
the force field, and edits of a residue's state or radius do so too, because they move the mesh.

## Running a sweep locally

```console
$ nanopnp sweep plan iv.sweep.yaml --store store
$ nanopnp sweep run <plan.json> --store store --workers 4 --csv
```

`nanopnp sweep plan` validates all points, writes `plan.json` into `store/sweeps/<name>-<hash>/`
(or `--directory`), and prints the index range for each wave. `nanopnp sweep run` then executes
wave by wave using independent worker processes (each pinned to one BLAS thread) and writes
`dataset.json` (plus `dataset.csv` with `--csv`).

By default, `sweep run` completes the entire sweep and exits `0` even if difficult corner points
fail to converge—each point's status and exit code are recorded in the dataset. Pass `--fail-fast`
to abort on the first failure instead.

Every sweep point is a standard `nanopnp` run with its own run directory and provenance manifest,
so you can inspect or verify any individual point with `nanopnp reproduce <member-run-dir>`.

If the operating system kills a worker, usually because memory ran out, `nanopnp` runs the interrupted
points again one at a time, then goes on in parallel. A point whose worker is killed a second time is
recorded as failed, with a message that names memory as the likely cause, and the other points still
run. To avoid it, use fewer `--workers`: each one holds a whole solve in memory.

In the workbench, a sweep is one row of a study's *Runs*, from which you can cancel it, retry its
failed points, or run the ones left over
([Sweeps in Runs](workbench.md#sweeps-manifests-and-differences-in-runs)).

### Runs an earlier version left in a project's store

Earlier versions saved the runs of a project's parallel sweep (`--workers` above 1) in `store/runs`
instead of `runs`, where the project does not list or export them. `nanopnp` says so when you open such
a project, and one command moves them:

```console
$ nanopnp project adopt-runs <project-folder>
```

The command also corrects the sweeps and the results that name the moved runs. It never replaces a run
the project already holds, and it names each run whose results were removed from the store: run the sweep
again to rebuild those. Nothing moves until you run the command.

## Running a sweep on an HPC cluster

`nanopnp` keeps cluster integration simple and scheduler-agnostic: no scheduler libraries are
required. Use the wave index ranges printed by `sweep plan` to submit one dependent job array per
wave, where each task runs a single sweep point:

```console
$ nanopnp sweep run <plan.json> --store <store> --index <point-index>
```

On SLURM, index each wave's job array starting from `0` and add `$SLURM_ARRAY_TASK_ID` to the
wave's starting offset so large sweeps do not exceed SLURM's `MaxArraySize` (commonly 1001).

When invoked with `--index`, `sweep run` exits with that individual point's exit code so your
scheduler can track per-task outcomes cleanly. The options `--workers` (above 1), `--fail-fast`, and
`--csv` act on a whole sweep, so they are rejected beside `--index`. Once all waves finish, collect
the results into a single dataset:

```console
$ nanopnp sweep collect <plan.json> --csv
```

Any missing points are reported as not dispatched. Because each point resolves relative input paths
beside the base case file, cluster tasks can execute from any working directory. See
[example 05](../_generated/examples/05-clya-reference.md) for a complete SLURM submission example.

## Current rectification

Current rectification ([Siwy (2006)][siwy2006]) compares ionic current at opposite biases (`+V` vs `−V`), so it is computed
automatically when collecting a sweep rather than during a single-point run. The collector pairs
every two points that differ only in the sign of `boundary_conditions.bias_V` and writes the
resulting ratios into `dataset.json` (viewable with `nanopnp inspect <sweep-dir>/dataset.json`).

If a sweep requests `rectification` in `outputs:` without producing opposite-bias pairs (or without
requesting `current`), planning fails immediately.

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
`3.375`), estimates the observed convergence order for each scalar quantity, and computes a
Grid Convergence Index (GCI; [Roache (1994)][roache1994]; [Celik et al. (2008)][celik2008])
discretisation error bar around the value on your original mesh. Expect the 4-mesh ladder to cost
roughly 8–12× a single run.

| Verdict | Meaning | Error bar |
|---|---|---|
| `asymptotic` | Two or more consistent convergence orders within the element family's expected range | `1.25 ×` extrapolated error |
| `not-asymptotic` | Only one order available, or successive orders disagree | `3 ×` extrapolated error |
| `no-order` | Non-monotonic convergence or order below `0.5` | `3 ×` largest change from base mesh |
| `floor` | Changes between meshes fall within `10 × numerics.nonlinear.rtol` (solver tolerance noise) | `3 ×` largest change, floored at solver noise |

If a point fails or consecutive meshes differ by too few elements (growth factor below `1.21`), an
explanation is recorded in `mesh_error_notes` instead of an error bar. Note that `mesh-error`
measures error from mesh sizing (`size_scale`), not mesher grading, and does not apply to externally
supplied meshes.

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
