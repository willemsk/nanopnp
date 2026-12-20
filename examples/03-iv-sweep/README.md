# 03 · An I–V sweep and ionic current rectification

**Audience:** Computational scientists generating current–voltage curves and studying rectification.  
**Runtime:** About a minute.  
**Requirements:** `nanopnp` installed (add the `examples` extra to generate the plot).

A nanopore whose fixed charge is distributed asymmetrically along its length conducts differently
at positive and negative applied biases—a phenomenon known as *ionic current rectification*
([Siwy (2006)][siwy2006]; [Daiguji et al. (2005)][daiguji2005]). This
example sweeps voltage across a pore charged on its *cis* half alongside an uncharged symmetric
control pore from [example 01](../01-quickstart/README.md), then plots both I–V curves.

Run all commands from this directory (prefix each command with `uv run` if running from a source
checkout).

## Sweep files and warm-start waves

Each sweep is defined by a `nanopnp/sweep/v0.5` YAML file specifying a base case and one or more
axes by dotted case-file path (`charged.sweep.yaml` varies `boundary_conditions.bias_V` across four
voltages). Every point in the sweep is validated at planning time so bad paths or invalid parameter
combinations fail immediately rather than mid-run.

`nanopnp` solves sweep points in parallel **waves** radiating outward from the axis origin,
warm-starting each point from a converged neighbour rather than climbing the full continuation
ladder from scratch. `nanopnp sweep plan` prints each wave's index range—the same ranges used to
submit HPC job arrays in [example 05](../05-clya-reference/README.md).

## Commands

<!-- example: run -->
```console
$ nanopnp sweep plan charged.sweep.yaml --store store --directory iv-charged
$ nanopnp sweep run iv-charged/plan.json --store store --workers 2 --csv
$ nanopnp sweep plan uncharged.sweep.yaml --store store --directory iv-uncharged
$ nanopnp sweep run iv-uncharged/plan.json --store store --workers 2 --csv
$ nanopnp sweep collect iv-charged/plan.json --csv
$ python plot_iv.py iv-charged iv-uncharged
```

- `--directory` chooses where to store the sweep plan and dataset (defaulting to
  `store/sweeps/<name>-<hash>/`).
- `sweep run --workers 2` solves each wave across two worker processes (pinned to one BLAS thread
  each) and writes `dataset.json` and `dataset.csv`. It exits `0` once all points finish even if a
  hard corner fails to converge, recording each point's individual status in the dataset.
- `sweep collect` aggregates completed member runs from disk—essential after HPC job arrays, and
  safe to re-run locally.
- `dataset.json` includes automatically paired **rectification ratios** for opposite biases (`+V`
  vs `−V`). Inspect them with `nanopnp inspect iv-charged/dataset.json`.

## Automated verification

`tests/tier2/examples/test_examples_03_iv_sweep.py` executes the commands above verbatim and verifies that:

- **the uncharged control rectifies to `1.0`** within the solver's dual-route tolerance (confirming
  that reversing bias on a z-symmetric uncharged pore reverses current cleanly without numerical
  bias); and
- every point in both sweeps exits `0` and populates a valid ionic current in `dataset.csv`.

<!-- bibliography-refs:start -->
[daiguji2005]: ../../docs/reference/bibliography.md#daiguji2005
[siwy2006]: ../../docs/reference/bibliography.md#siwy2006
<!-- bibliography-refs:end -->
