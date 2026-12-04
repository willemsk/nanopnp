# Sweeps and HPC

A sweep solves one base case at many points: a bias series, a salt series, an ablation over the
model's corrections, or their product (FR-24). It is specified by its own document, `schema:
nanopnp/sweep/v0.5` (§5.3.4).

## The sweep document

```yaml
schema: nanopnp/sweep/v0.5
name: iv
base: pore.case.yaml
workers: 4                     # optional; `sweep run --workers` overrides it
axes:
  - name: bias
    path: boundary_conditions.bias_V
    origin: 2
    values: [-0.1, -0.05, 0.05, 0.1]
  - name: salt
    path: electrolyte.concentration_M
    values: [0.1, 0.5, 1.0]
```

- `base` is a case file, relative to the sweep document.
- Each axis varies one dotted case-file path over a list of `values`. An axis may instead give
  `assignments`, a list of mappings that move several paths together. That is how an ablation
  switches a set of corrections at once: see
  [`docs/sweeps/phase1-reference.sweep.yaml`](https://github.com/willemsk/nanopnp/blob/main/docs/sweeps/phase1-reference.sweep.yaml).
- The points are the product of the axes. Each one is a complete case, validated before anything is
  solved. A misspelt path is refused, naming the component that does not exist. A value of the wrong
  type is refused, naming the point. A point the solver would refuse fails when the plan is built,
  not hours into the run.
- `origin` is the index each axis starts from; it defaults to the first value.

## Waves and warm starts

Every point has one **parent**, a point one grid step nearer the origin, and warm-starts from the
parent's converged solution rather than climbing the whole continuation ladder. A point's **wave**
is its distance from the root, and the points of one wave are independent of each other, so a wave
runs in parallel. Put the origin at the easiest point, such as the lowest bias or the lowest salt,
so that every edge of the tree is a small step. If a parent's solution is missing, because it
failed or has not run, the member falls back to the full ladder and records why.

Some axes cannot be warm-started across, because a solution on one side is not a valid starting
point on the other. These are the mesh (`inputs.mesh`, `numerics.mesh`), the element orders, the
stabilisation mode, the physics model and its flow switch, and which electrode is grounded. An axis
over one of these is a **barrier**. Each of its values roots its own tree, which starts from the full
ladder.

## Running a sweep locally

```console
$ nanopnp sweep plan iv.sweep.yaml --store store
$ nanopnp sweep run <the plan path it printed> --store store --workers 4 --csv
```

`sweep plan` writes `plan.json` into `store/sweeps/<name>-<hash>/`, or into `--directory` if you
give one, and prints each wave's index range. `sweep run` solves wave by wave on independent worker
processes, each pinned to one BLAS thread. It then writes the dataset: `dataset.json`, and with
`--csv` a flat `dataset.csv`.

`sweep run` exits `0` once every member has finished and the dataset is written, **even if some
members failed**. At the corners of a hard envelope, non-convergence is an expected result, and the
dataset records each member's own exit class. Pass `--fail-fast` to stop at the first failure
instead.

Each member is a run of its own: its row in the dataset names its run directory and its manifest's
hash, so its provenance is that run's ([Provenance and deviations](provenance.md)), and `nanopnp
reproduce <the member's directory>` re-solves it as it does any run.

## Running a sweep on a cluster

The wave ranges `sweep plan` prints are the whole scheduler integration. nanopnp ships no scheduler
library (CON-07). A job array is two lines of your own shell over those ranges: one dependent array
per wave, each element running

```console
$ nanopnp sweep run <plan.json> --store <store> --index <point index>
```

Submit each wave's array counting from 0, and pass the wave's first index to the element, which
adds `$SLURM_ARRAY_TASK_ID` to it. SLURM refuses a task index at or above its `MaxArraySize`, 1001
by default, and a large sweep's point indices run well past that.

A single member dispatched with `--index` exits with **its own** code, which is what the array
branches on (the IF-02 exit NOTE). Once the arrays finish, `nanopnp sweep collect <plan.json> --csv`
builds the dataset from the member records on disk, and any it cannot find are listed as not
dispatched. [Example 05](../_generated/examples/05-clya-reference.md) renders a complete SLURM
submission for the Phase-1 reference sweep.

A member reads its case paths beside the base case file (see [Case files](case-files.md)), so an
array element can start in any directory.

## Rectification

Rectification is a two-point quantity: the current at `+V` against the current at `−V` (NUM-27).
A member cannot compute it, so the collector does. It pairs every two points that differ only in an
exactly opposite bias, and reports each ratio in `dataset.json` with the two members it came from.
A sweep asking for `rectification` whose axes produce no such pair, or whose case asks for no `current`, is
refused at plan time. `nanopnp
inspect <sweep directory>/dataset.json` prints the ratios.

## The mesh error

How far may a quantity be from its value on an ever finer mesh? `nanopnp mesh-error` answers that for a case
(FR-46):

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

It solves the case on its own mesh and on three finer ones, with `numerics.mesh.size_scale` divided by 1.5, 2.25
and 3.375: a sweep of four members in `store/sweeps/`. From each quantity's four values it reads the order at
which the quantity converges and an error bar. The value it reports is the one on the case's own mesh, unchanged.
The bar says how far the value on an ever finer mesh may be from it. The four solves cost eight to twelve runs of
the case: 8 s here, against 0.8 s for one run of this pore.

| Verdict | What it means | The bar |
|---|---|---|
| `asymptotic` | two orders or more, each in the band the elements allow and all within half an order of each other | 1.25 times the estimate |
| `not-asymptotic` | one order only, or orders that disagree | 3 times the estimate |
| `no-order` | the values do not converge steadily, or converge more slowly than half an order | 3 times the largest change from the case's value |
| `floor` | every change between meshes is under ten times `numerics.nonlinear.rtol` of the value, the solver's own noise | 3 times the largest change from the case's value, and never under that noise |

A member that failed, or a step between meshes too small to read an order from (its element count grows by under
1.21), gives a note in `mesh_error_notes` and no entry. The bar is the error of the mesh sizes. The mesher's
grading, which `size_scale` does not change, is not in it: on VER-17's pore a finer grading moves the current by a
sixth of the mesh's error at a wall of 0.5 nm, and by 5 × 10⁻⁶ of the current at 0.015 nm. A supplied mesh has no `size_scale` to scale and gets no
estimate.

`Session.mesh_error(case, meshes=4, ratio=1.5)` does the same from Python, with another count of meshes or another
ratio; three meshes cost four to five runs and take the larger factor of 3. A sweep you write yourself gets the same
table where its case asks for `mesh_error` in `outputs:` and an axis varies `numerics.mesh.size_scale` over three
values or more: one entry per quantity on each *ladder*, a line of members equal but in `size_scale`, so a sweep
over the bias and the size gives one ladder per bias. A sweep asking for `mesh_error` with no ladder is refused when
the plan is built.
