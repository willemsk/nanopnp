# 01 · Quick start: run, inspect, reproduce

**Audience:** Anyone new to `nanopnp` or getting started with YAML-driven CLI runs.  
**Runtime:** Well under a minute.  
**Requirements:** `nanopnp` installed (see the *Getting started* guide).

This example simulates an uncharged cylindrical pore in a lipid membrane with 0.1 M NaCl at
+50 mV using the validated ePNP-NS model ([Willems et al. (2020)][willems2020]; all electrolyte
corrections enabled at their published parameters). You will run the simulation, inspect its
provenance manifest, and verify that it
reproduces from scratch. Because the case file defines the pore geometry directly, `nanopnp`
generates the mesh automatically.

Run all commands from this directory (prefix each command with `uv run` if running from a source
checkout).

## Commands

<!-- example: run -->
```console
$ nanopnp run quickstart.case.yaml --store store --run-dir run
$ nanopnp inspect run
$ nanopnp reproduce run
```

1. **`nanopnp run`** executes the full pipeline—case validation, region assembly, meshing,
   electrolyte materials, PDE solve, quantities of interest, and reporting. The pore is an
   idealised cylinder whose mesh sizing (`numerics.mesh`) is intentionally coarse so the example
   completes in seconds rather than producing a mesh-converged prediction. Every stage's artefact
   is cached in `store/` under its content hash, and `run/` receives three files: `manifest.json`
   (provenance), `case.yaml` (exact input copy), and `run.json` (summary record).
2. **`nanopnp inspect run`** prints a human-readable summary of the run: physics model,
   stabilisation mode, cached/computed stages, continuation steps, extracted quantities, any
   deviations from the validated model (none here), and seven lines of evidence on how far to trust
   the run. Use `--section <name>` (e.g. `inputs`, `environment`, `geometry_and_mesh`, `solver`,
   `trust`) to inspect a specific section, or `--json` for full JSON output.
3. **`nanopnp reproduce run`** re-solves the archived case in a fresh temporary store—bypassing
   cached artefacts—and checks that every reported scalar agrees within tolerance. Environment
   differences (library or Python versions) are noted unless `--strict-environment` is passed.

## Automated verification

`tests/tier2/examples/test_examples_01_quickstart.py` executes the three commands above verbatim on a fresh
copy of this directory and checks that:

- all three commands exit `0` (including full reproduction);
- the two independent ionic-current extraction routes agree within the solver's gate tolerance; and
- the manifest records no deviations from the validated ePNP-NS model.

## Next steps

- Continue to [Example 02](../02-charged-pore/README.md) to add fixed charge and compare ePNP-NS
  against classical PNP-NS.
- Browse the *Case file* reference in the documentation for a complete description of every YAML
  key.

<!-- bibliography-refs:start -->
[willems2020]: ../../docs/reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
