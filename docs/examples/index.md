# Worked examples

`nanopnp` includes eight runnable examples in [`examples/`](https://github.com/willemsk/nanopnp/tree/main/examples),
each containing its own README, case or sweep YAML files, and any accompanying scripts. The pages
in this section are rendered directly from those READMEs.

Every tagged command block in these examples is executed verbatim by the automated test suite on a
fresh copy of the directory, verifying physical and software invariants rather than brittle
hard-coded numbers.

| Example | Best for | What it demonstrates |
|---|---|---|
| [01 Quick start](../_generated/examples/01-quickstart.md) | First-time users | Running, inspecting, and reproducing an idealised pore simulation |
| [02 A charged pore](../_generated/examples/02-charged-pore.md) | CLI users | Supplying a fixed-charge field, comparing ePNP-NS against classical PNP-NS, and tracking model deviations |
| [03 An I–V sweep](../_generated/examples/03-iv-sweep.md) | CLI users | Multi-point voltage sweeps, warm-start waves, current rectification, and a symmetric control |
| [04 The Python API](../_generated/examples/04-python-api.md) | Python users & developers | Driving the pipeline from Python, substituting stage inputs, and reading exported XDMF/HDF5 fields |
| [05 The ClyA reference](../_generated/examples/05-clya-reference.md) | Computational scientists | Working with the ClyA reference geometry, frozen validation cases, and SLURM cluster submission |
| [06 From a PDB entry to a mesh](../_generated/examples/06-pdb-to-mesh.md) | Structural modellers | Preparing a deposited PDB structure, running geometry stages 1–6, exporting artefacts, and using a custom contour |
| [07 From a PDB entry to a charged run](../_generated/examples/07-pdb-to-charged-run.md) | Structural modellers | Full protonation, charge conservation checks, charged solves, supplied PQR files, and charge-pipeline options |
| [A workbench plugin](../_generated/examples/plugin.md) | Extension authors | Building and packaging a TypeScript + Python plugin for the rebuilt browser workbench |

## Runtime expectations

- **Examples 01–04** use coarse idealised cylindrical pores and complete in seconds to under a minute.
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
