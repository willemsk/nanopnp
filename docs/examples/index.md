# Worked examples

`nanopnp` includes eight runnable examples in
[`examples/`](https://github.com/willemsk/nanopnp/tree/main/examples), each containing its own
README, case or sweep YAML files, and any accompanying scripts. The pages in this section are
rendered directly from those READMEs.

Every tagged command block in these examples is executed verbatim by the automated test suite on a
fresh copy of the directory, verifying physical and software invariants rather than brittle
hard-coded numbers.

<div class="grid cards" markdown>

-   :material-rocket-launch-outline:{ .lg .middle } **[01 Quick start](../_generated/examples/01-quickstart.md)**
    <span class="np-badge">First-time users</span> <span class="np-badge">~10 s</span>

    ---

    Run, inspect, and reproduce an idealised cylindrical pore simulation in three commands.

-   :material-flash-outline:{ .lg .middle } **[02 A charged pore](../_generated/examples/02-charged-pore.md)**
    <span class="np-badge">CLI users</span> <span class="np-badge">~30 s</span>

    ---

    Supply a fixed-charge field, compare ePNP-NS against classical PNP-NS, and inspect model
    deviations.

-   :material-chart-bell-curve-cumulative:{ .lg .middle } **[03 An I–V sweep](../_generated/examples/03-iv-sweep.md)**
    <span class="np-badge">CLI users</span> <span class="np-badge">~1 min</span>

    ---

    Run multi-point voltage sweeps, warm-start waves, current rectification, and a symmetric
    control.

-   :material-language-python:{ .lg .middle } **[04 The Python API](../_generated/examples/04-python-api.md)**
    <span class="np-badge">Python & developers</span> <span class="np-badge">~30 s</span>

    ---

    Drive the pipeline from Python, substitute stage inputs, and read exported XDMF/HDF5 fields.

-   :material-server-network:{ .lg .middle } **[05 The ClyA reference](../_generated/examples/05-clya-reference.md)**
    <span class="np-badge">Computational</span> <span class="np-badge">HPC / tens of min</span>

    ---

    Work with the ClyA reference geometry, frozen validation cases, and SLURM cluster submission.

-   :material-vector-polygon:{ .lg .middle } **[06 From a PDB entry to a mesh](../_generated/examples/06-pdb-to-mesh.md)**
    <span class="np-badge">Structural</span> <span class="np-badge">~1 min</span>

    ---

    Prepare a deposited PDB structure, run geometry stages 1–6, export artefacts, and use a custom
    contour.

-   :material-molecule:{ .lg .middle } **[07 From a PDB entry to a charged run](../_generated/examples/07-pdb-to-charged-run.md)**
    <span class="np-badge">Structural</span> <span class="np-badge">~5 min</span>

    ---

    Complete protonation, charge conservation checks, charged solves, supplied PQR files, and
    charge-pipeline options.

-   :material-toy-brick-plus-outline:{ .lg .middle } **[A workbench plugin](../_generated/examples/plugin.md)**
    <span class="np-badge">Extension authors</span> <span class="np-badge">Build & load</span>

    ---

    Build and package a TypeScript + Python plugin for the browser workbench.

</div>

## Runtime expectations

- **Examples 01–04** use coarse idealised cylindrical pores and complete in seconds to under a
  minute.
- **Example 05** solves on the full ClyA reference mesh (tens of minutes on a single node), so
  automated testing verifies its sweep-planning step on every push.
- **Example 06** builds a finite-element mesh from a PDB structure in roughly a minute without
  solving the PDEs.
- **Example 07** takes the same structure all the way through protonation and a charged solve on a
  coarsened mesh in about five minutes on a single core.

To run an example, copy its directory to a scratch location and execute the commands from inside
that copy so relative file paths in the case files resolve correctly.

!!! note "Examples are for learning, not production predictions"
    The idealised meshes in these examples are intentionally coarse so they finish quickly. They
    demonstrate how to drive `nanopnp` and what guarantees it enforces, not mesh-converged physical
    predictions. Converged validation against the reference model and experiments lives in the
    validation benchmarks.
