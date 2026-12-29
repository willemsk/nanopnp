# Running and exit codes

## CLI overview

Every subcommand and flag is documented in full in the auto-generated
[command-line reference](../_generated/reference/cli.md).

### Running, inspecting, and exporting simulations

| Command | Purpose |
|---|---|
| `nanopnp run case.yaml` | Run a full case and write a run directory; shows stage and rung progress on stderr (`--no-progress` disables it) |
| `nanopnp stage <name> case.yaml` | Run up to a specific stage and print its artefact (`--only` reuses upstream artefacts and fails if any is missing) |
| `nanopnp stage --list` | List all registered pipeline stages without importing solver backends |
| `nanopnp inspect <path>` | Display the summary, quantities, or manifest of a run directory, artefact, or sweep dataset |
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
| `nanopnp project …` | Manage workbench project folders (`new`, `import`, `embed`, `fetch`, `export`, `figure`, `data`; [reference](../_generated/reference/cli.md#nanopnp-project)) |
| `nanopnp model …` | Inspect, fork, tidy, and share a project's models (`list`, `users`, `stale`, `fork`, `send-back`, `tidy`, `take`, `save`, `updates`, `update`; [guide](python.md#a-projects-library-of-models), [reference](../_generated/reference/cli.md#nanopnp-model)) |
| `nanopnp store prune` | List, or with `--remove` delete, stored artefacts written under an older schema version ([reference](../_generated/reference/cli.md#nanopnp-store)) |
| `nanopnp env` | Print version, Python path, correction data locations, licence notice, user library path, and active store |

**Command-line flags never alter the physics.** Flags only control output locations (`--store`,
`--run-dir`), which stages execute (`--upto`, `--only`), threading, and logging verbosity. Every
parameter that can change a physical result lives inside the case file so the provenance manifest
remains the single source of truth.

Passing `--upto <stage>` executes only that stage and its direct or indirect dependencies:
`--upto mesh` builds the geometry and mesh; `--upto protonation` runs structure loading and
protonation without meshing; `--upto materials` validates the case and builds electrolyte
correction functions.

## Output streams and logging

**Standard output (`stdout`) contains only the command's structured result**—either clean aligned
text or a single parseable JSON object with `--json`. Progress bars, logs, and diagnostics always
go to standard error (`stderr`). Use `-v` for `INFO` logs (showing each continuation rung and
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
| `130` | Cancelled | Interrupted by user or cancel token |
| `141` | Output closed early | The downstream reader closed the pipe (e.g. `nanopnp stage --list \| head -1`); normal on Linux and macOS |

See the generated [exit-code reference](../_generated/reference/exit-codes.md) for the exact
exception-to-code mapping.

## Continuation ladder

Strongly charged pores, high salt concentrations, and large biases often fail if solved cold from a
flat initial guess. With `numerics.continuation: default_ladder`, `nanopnp` follows a staged
warm-start ladder: starting from Poisson–Boltzmann and equilibrium PNP, it ramps fixed charge and
applied bias, turns on electro-osmotic flow, activates electrolyte corrections and steric
exclusion, and finally ramps bulk salt to the target concentration. Every rung starts from the
previous converged state and is logged in the manifest (use `-v` to watch progress live).

Because the default ladder assumes the full coupled model, ablation runs that disable flow or
individual flow terms must set `numerics.continuation: none`. Parameter sweeps also warm-start
automatically from converged neighbouring points.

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
