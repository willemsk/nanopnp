# Running and exit codes

## CLI overview

Every subcommand and flag is documented in full in the auto-generated
[command-line reference](../_generated/reference/cli.md).

### Running, inspecting, and exporting simulations

| Command | Purpose |
|---|---|
| `nanopnp run case.yaml` | Run a full case and write a run directory; shows stage and continuation-step progress on stderr (`--no-progress` disables it) and ends with the [trust summary](#trust-summary) |
| `nanopnp stage <name> case.yaml` | Run up to a specific stage and print its artefact (`--only` reuses upstream artefacts and fails if any is missing) |
| `nanopnp stage --list` | List all registered pipeline stages without importing solver backends |
| `nanopnp inspect <path>` | Display the summary, quantities, [trust summary](#trust-summary), or manifest of a run directory, or a stored artefact or sweep dataset; give two runs to compare them |
| `nanopnp export <run>` | Export 2D spatial fields (XDMF/HDF5 or VTU), `case.yaml`, and custom correction files ([Exported fields](outputs.md#exported-fields)) |
| `nanopnp reproduce <run>` | Re-solve an archived run from scratch in a clean store and verify every reported scalar |
| `nanopnp plot <target> [stage] --out <file>` | Render figures for a case, run, or sweep to PNG, SVG, or PDF (requires `plot` extra; [Figures](outputs.md#figures)) |

### Geometry, meshing, and sweeps

| Command | Purpose |
|---|---|
| `nanopnp prepare <structure>` | Align a protein structure's pore axis onto `z` and write a preparation record ([Structures](structures.md)) |
| `nanopnp geometry cylinder` | Generate a standalone idealised cylindrical pore geometry ([Meshes](meshes.md)) |
| `nanopnp mesh <geometry>\|reference` | Generate and gate a standalone mesh or the ClyA reference mesh ([Meshes](meshes.md)) |
| `nanopnp sweep plan\|run\|collect\|script\|import` | Plan, execute, and collect parameter sweeps, generate cluster scripts, or import CSV points ([Sweeps and HPC](sweeps.md)) |
| `nanopnp mesh-error case.yaml` | Solve a case across a 4-point mesh-refinement ladder and report observed convergence order, GCI error bar, and verdict ([Mesh-error estimation](sweeps.md#the-mesh-error)) |
| `nanopnp validate case case.yaml` | Validate a case file and parameter references without meshing or solving (`validate …` also runs COMSOL cross-checks) |

### Projects, models, workbench, and maintenance

| Command | Purpose |
|---|---|
| `nanopnp gui` | Launch the local browser workbench on `127.0.0.1` (requires `gui` extra; [guide](workbench.md), [reference](../_generated/reference/cli.md#nanopnp-gui)) |
| `nanopnp project …` | Manage workbench project folders (`new`, `import`, `embed`, `fetch`, `export`, `figure`, `data`), and read, change, and run what they hold (`list`, `get`, `set`, `forecast`, `run`; [below](#projects-from-a-terminal), [reference](../_generated/reference/cli.md#nanopnp-project)) |
| `nanopnp model …` | Inspect, fork, tidy, and share a project's models (`list`, `users`, `stale`, `fork`, `send-back`, `tidy`, `take`, `save`, `updates`, `update`; [guide](python.md#a-projects-library-of-models), [reference](../_generated/reference/cli.md#nanopnp-model)) |
| `nanopnp agent …` | Let an AI assistant work on a project: copy the skill that teaches it these commands, serve the project to it, limit its solves, and print what it did (`skill`, `serve`, `budget`, `record`; [guide](assistants.md), [reference](../_generated/reference/cli.md#nanopnp-agent)) |
| `nanopnp store prune` | List, or with `--remove` delete, stored artefacts written under an older schema version ([reference](../_generated/reference/cli.md#nanopnp-store)) |
| `nanopnp env` | Print version, Python path, correction data locations, licence notice, user library path, and active store |

**Command-line flags never alter the physics.** Flags only control output locations (`--store`,
`--run-dir`), which stages execute (`--upto`, `--only`), threading, and logging verbosity. Every
parameter that can change a physical result lives inside the case file so the provenance manifest
remains the single source of truth. `nanopnp project set` follows the same rule: it edits the
project's own model or study file.

Passing `--upto <stage>` executes only that stage and its direct or indirect dependencies:
`--upto mesh` builds the geometry and mesh; `--upto protonation` runs structure loading and
protonation without meshing; `--upto materials` validates the case and builds electrolyte
correction functions.

## Projects from a terminal

Five commands work on a [workbench project](workbench.md) without opening the workbench. They make
the same checks as the workbench and write the same files. Each one takes the project folder first
and accepts `--json`:

```console
$ nanopnp project list my-project
$ nanopnp project get my-project study/tube
$ nanopnp project set my-project study/tube boundary_conditions.bias_V 0.1
$ nanopnp project forecast my-project tube
$ nanopnp project run my-project tube --time-limit 30min
```

| Command | Result |
|---|---|
| `list` | Each model, study, run, and sweep of the project. It marks the runs whose models have changed since, names the newest run that matches each study as it is now, and ends with any problems |
| `get` | Each value that a study shows, with its unit and the model that owns it, or each value that a model sets away from its default. Add a path to read one value |
| `set` | Changes one value in the study's or the model's file, or returns it to its default with `--reset`. An invalid value is rejected with exit code `3` and the file stays unchanged. A change that gives the project a new problem is saved, and the command prints the problem |
| `forecast` | The stages that a run would build or reuse, and how long the same stages took before. It solves nothing and writes no file |
| `run` | Solves a study and prints the run as `nanopnp inspect` does |

Name a study as `study/<name>` and a model as `<kind>/<name>`, for example `physics/tube`; `list`
prints these names. `forecast` and `run` take the study's name alone.

**Changing a value.** A change is saved at once. An open workbench shows it, but the workbench's
*Undo* does not take it back. Define a study's variable through a path that starts with
`variables.`, by a number or with `--expression`, and give its unit with `--unit`:

```console
$ nanopnp project set my-project study/tube variables.salt 0.15 --unit mol/L
```

A variable that already exists keeps its unit when you leave out `--unit`. A list, such as the ion
species, is one value: give the whole list.

Put `--` before a value that starts with a hyphen and is not a plain number, such as
`-- -2e-2`.

**Sweeps and mesh checks.** `nanopnp project run --sweep` runs the study's sweep, one point at a
time, and `--mesh-check` solves the study on its own mesh and on three finer ones to
[estimate the mesh error](sweeps.md#the-mesh-error). `forecast` takes the same two options; for a
mesh check it lists the stages to build and gives no time, because the times of earlier runs do not
apply to the finer meshes. To solve several points of a sweep at once, use
[`nanopnp sweep run --workers`](sweeps.md#running-a-sweep-locally), which has no time limit.

**Time limits.** `--time-limit` takes a number with `s`, `min`, or `h`, such as `90s` or `2h`. It
counts everything from the start of the command: reading the files, building the mesh, solving, and
writing the results. A run that reaches the limit stops within 15 seconds, leaves no run directory,
and exits with code `130`, and the message names the stage it was in. The stages that had finished
stay in the store, so the next run reuses them. A sweep or a mesh check keeps the points that
finished, also when it fails partway, and the message names their dataset.

## Trust summary

`nanopnp run`, `nanopnp inspect <run>`, and `nanopnp project run` end their text with seven lines
that gather the evidence on how far to trust a run. They repeat what the run's own files record and
judge nothing. Evidence that a run does not hold reads *not measured*, with the reason. This is
common for a simple case: an idealised pore, for example, has no density map to average.

| Line | Evidence |
|---|---|
| `current routes` | The relative difference between the two independent extractions of the current |
| `charge` | The fixed charge on the grid and on the mesh, against the declared net charge |
| `azimuthal variance` | The largest variance around the pore axis that the axisymmetric average removed, and where it lies |
| `deviations` | The switches set away from the validated defaults |
| `unverified terms` | The terms of the equations that no analytic test covers |
| `mesh error` | The error bars from a mesh check of the same stored solve, within the same project |
| `class` | Reserved for whether the run lies within the validated range; no run is classed yet |

Run `nanopnp inspect <run> --section trust` to print these lines alone, and add `--json` for the
full recorded values and the file that each one comes from. `nanopnp run --json` and
`nanopnp project run --json` hold the same record under `trust`. A run stopped early with `--upto`
prints no trust summary.

## Output streams and logging

**Standard output (`stdout`) contains only the command's structured result**—either clean aligned
text or a single parseable JSON object with `--json`. Progress bars, logs, and diagnostics always
go to standard error (`stderr`). Use `-v` for `INFO` logs (showing each continuation step and
Newton step), `-vv` for `DEBUG` logs, and `--log-file <path>` to save logs to disk.

Expected failures (invalid cases, gate aborts, or non-convergence) print a concise diagnostic
without a Python traceback. Pass `--traceback` to include the full stack trace—especially helpful
when reporting an unexpected internal error (exit code `1`).

## Exit codes

`nanopnp` uses distinct exit codes so shell scripts and HPC job arrays can tell configuration
errors, gate rejections, and solver non-convergence apart automatically:

| Code | Meaning | Recommended action |
|---|---|---|
| `0` | Success | — |
| `1` | Unexpected internal error | Likely a bug; re-run with `--traceback` and open a bug report |
| `2` | CLI usage error | Fix command-line syntax or flags |
| `3` | Case or input rejected | Fix the invalid case file or input; retrying will fail identically. For a file made with an earlier version, see [Files from earlier versions](case-files.md#files-from-earlier-versions) |
| `4` | Numerical or geometric gate failed | Read the diagnostic: refine the mesh, inspect the field, or adjust operating conditions |
| `5` | Solver did not converge | Hard operating point; approach it gradually from a converged neighbour (e.g. via a sweep) |
| `130` | Cancelled | Interrupted by the user or a cancel token, or stopped at its [time limit](#projects-from-a-terminal) |
| `141` | Output closed early | The downstream reader closed the pipe (e.g. `nanopnp stage --list \| head -1`); normal on Linux and macOS |

See the generated [exit-code reference](../_generated/reference/exit-codes.md) for the exact
exception-to-code mapping.

## Continuation ladder

Strongly charged pores, high salt concentrations, and large biases often fail if solved cold from a
flat initial guess. With `numerics.continuation: default_ladder`, `nanopnp` follows a staged
warm-start ladder: starting from Poisson–Boltzmann and equilibrium PNP, it ramps fixed charge and
applied bias, turns on electro-osmotic flow, activates electrolyte corrections and steric
exclusion, and finally ramps bulk salt to the target concentration. Every step starts from the
previous converged state and is logged in the manifest (use `-v` to watch progress live).

Because the default ladder assumes the full coupled model, ablation runs that disable flow or
individual flow terms must set `numerics.continuation: none`. The ladder does accept either value of
`numerics.log_variables`, and solves every step that has ions for the unknown that the case takes
([Logarithms and element orders of the ions](case-files.md#log-concentrations)). Parameter sweeps
also warm-start automatically from converged neighbouring points.

## Artefact store and working directory

By default, artefacts are cached in `nanopnp-store/` inside the current working directory; override
this with `--store <dir>` or the `$NANOPNP_STORE` environment variable. Because relative input
paths inside a case file resolve beside the case file itself (see [Case files](case-files.md)),
your working directory only affects the default store location. Run `nanopnp env` to confirm which
store and parameter directories are active.

## Threading and performance

During PDE assembly, `nanopnp` uses all CPU cores available to the process (respecting `taskset` or
cluster scheduler CPU bindings) while pinning BLAS inside the direct sparse solver to a single
thread so linear-algebra threads do not compete with assembly threads.

To limit thread count explicitly, pass `--threads <N>` (or set `OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS`, and `MKL_NUM_THREADS` in your environment). Stage 2 (`density`) uses the
same thread count up to a memory-friendly slab limit (~120 MiB per thread), so smaller density maps
(such as ClyA `2WCD` at 0.05 nm, ~92 MiB) deposit efficiently on one thread while multi-gigabyte
maps parallelise across cores. Multi-worker local sweeps (`nanopnp sweep run --workers N`) pin each
worker process to one thread so `--workers` directly controls total core usage.

Runtime scales primarily with mesh size and sparse matrix factorisation: coarse example meshes
solve in a few seconds, while dense production meshes take minutes. On a 4-core container, a
16,562-cell charged tube with all ePNP-NS corrections solves in roughly 2.5 minutes, and a
108,512-cell (~1 million unknowns) solve completes in about 26 minutes using ~8.7 GiB of RAM.
Detailed benchmarks are recorded in [`speed-up.json`](../project/speed-up.json) and
[`cost-study.json`](../project/cost-study.json).
