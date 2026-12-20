# 05 · The ClyA reference geometry and cluster sweeps

**Audience:** Method developers and computational scientists running production-scale simulations
on workstations or HPC clusters.  
**Runtime:** Tens of minutes (a few GiB of RAM) on a single core for the single case; the full
reference sweep is designed for a cluster.  
**Requirements:** `nanopnp` installed (plus SLURM if submitting the generated cluster scripts).

While examples 01–04 use coarse idealised cylinders, this example runs the **ClyA reference
geometry**—the conditioned contour of Cytolysin A meshed at the published "Finer" preset
([Willems et al. (2020)][willems2020]; [Willems (2020)][willems2020comsol])—and shows
how to plan and submit a large multi-parameter sweep on SLURM.

Run all commands from this directory (prefix each command with `uv run` if running from a source
checkout).

## Solving a frozen reference case

<!-- example: run -->
```console
$ nanopnp mesh reference --out clya-reference.msh
$ nanopnp run clya-0.5M-plus50mV.case.yaml --store store --run-dir run
```

- `nanopnp mesh reference` builds the fixed ClyA reference mesh with all domain and boundary
  groups already using the standard `nanopnp` vocabulary (`inputs.mesh.groups: {}`).
- `clya-0.5M-plus50mV.case.yaml` is one of the frozen cross-implementation validation cases for
  the validated ePNP-NS model at 0.5 M NaCl and +50 mV (identical in case hash to
  `docs/validation/cases/clya-0.5M-plus50mV.case.yaml`, differing only in the local mesh path). It
  reaches its operating point automatically via the continuation ladder.

## Planning and submitting a cluster sweep

`docs/sweeps/phase1-reference.sweep.yaml` defines a large reference benchmark crossing five model
configurations (from classical PNP-NS to full ePNP-NS) with 35 applied biases and 21 salt
concentrations (3,675 total points). Plan the sweep and generate SLURM submission scripts with:

<!-- example: plan -->
```console
$ nanopnp sweep plan ../../docs/sweeps/phase1-reference.sweep.yaml --no-mesh-check --store store --directory phase1
$ python render_slurm.py phase1/plan.json --workdir ../.. --store store --out phase1.sh
```

- **`nanopnp sweep plan`** validates every sweep point up front, builds the warm-start dependency
  tree, and prints each parallel wave's index range. `--no-mesh-check` skips loading the mesh so
  this planning command works anywhere; for a real cluster run, generate
  `docs/sweeps/clya-reference.msh` first and plan from the repository root without
  `--no-mesh-check` so any mesh-gate problem fails immediately before job submission.
- **`render_slurm.py`** reads `plan.json` and writes `phase1.sh` (submitting one dependent SLURM
  job array per wave) plus `phase1.member.sbatch` (running
  `nanopnp sweep run phase1/plan.json --index <point>`). Each wave array counts from `0` and adds
  the wave's base offset to `$SLURM_ARRAY_TASK_ID` so task indices stay below SLURM's default
  `MaxArraySize` (1001). Arrays chain with `afterany` so non-converged corner points do not block
  later waves (any child whose parent failed automatically falls back to the full continuation
  ladder).
- Edit your cluster account and partition in the generated scripts, submit with `bash phase1.sh`,
  and once finished run `nanopnp sweep collect phase1/plan.json --csv` to assemble the complete
  dataset.

Because `nanopnp` keeps cluster integration scheduler-agnostic, adapting `render_slurm.py` to PBS,
LSF, or another scheduler requires changing only a few lines.

## Automated verification

- `tests/tier2/examples/test_examples_05_clya_reference.py` (nightly/slow) executes the `run` block
  verbatim, verifying exit code `0` and dual-route ionic-current agreement.
- The `plan` block and `render_slurm.py` are meant to be inspected and adapted to your local
  cluster configuration rather than executed by automated tests.

<!-- bibliography-refs:start -->
[willems2020]: ../../docs/reference/bibliography.md#willems2020
[willems2020comsol]: ../../docs/reference/bibliography.md#willems2020comsol
<!-- bibliography-refs:end -->
