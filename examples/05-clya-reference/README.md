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
$ nanopnp sweep script phase1/plan.json --scheduler slurm --workdir ../.. --store store --out phase1.sh
```

- **`nanopnp sweep plan`** validates every sweep point up front, builds the warm-start dependency
  tree, and prints each parallel wave's index range. `--no-mesh-check` skips loading the mesh so
  this planning command works anywhere; for a real cluster run, generate
  `docs/sweeps/clya-reference.msh` first and plan from the repository root without
  `--no-mesh-check` so any mesh-gate problem fails immediately before job submission.
- **`nanopnp sweep script`** reads `plan.json` and writes three files: `phase1.sh`, which submits one
  dependent SLURM job array per wave; `phase1.member.sbatch`, which runs one sweep point; and
  `phase1.collect.sbatch`, which assembles the dataset once every point has ended. Each array counts
  from `0` and adds the wave's base offset to `$SLURM_ARRAY_TASK_ID`, so task indices stay below
  SLURM's default `MaxArraySize` (1001). Arrays chain with `afterany`, so corner points that do not
  converge never block later waves: a child whose parent failed falls back to the full continuation
  ladder.
- Name your cluster account and partition with `--directive account=<account>` and
  `--directive partition=<partition>`, and set each job's time limit with `--time`. Read the scripts,
  then submit them with `bash phase1.sh`.

The scripts hold the absolute paths of the computer that wrote them, so plan the sweep and write the
scripts on the cluster. For PBS, LSF, or another scheduler, start from the plain script that
`--scheduler shell` writes.

## Automated verification

- `tests/tier2/examples/test_examples_05_clya_reference.py` (nightly/slow) executes the `run` block
  verbatim, verifying exit code `0` and dual-route ionic-current agreement.
- The `plan` block is meant to be adapted to your own cluster rather than executed by automated
  tests. The scripts that `nanopnp sweep script` writes have tests of their own.

<!-- bibliography-refs:start -->
[willems2020]: ../../docs/reference/bibliography.md#willems2020
[willems2020comsol]: ../../docs/reference/bibliography.md#willems2020comsol
<!-- bibliography-refs:end -->
