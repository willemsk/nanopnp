# Concepts

`nanopnp` turns a single **case file** into a reproducible **run** by executing a pipeline of
modular **stages**. Each stage saves a typed, content-hashed **artefact** into a **store**, and
every completed run writes a **manifest** recording exactly how its results were produced.

## The case file

A case file is a single YAML document (`schema: nanopnp/case/v0.8`) that specifies everything needed
for a simulation: geometry or mesh inputs, electrolyte composition and corrections, boundary
conditions, physics model switches, numerical settings, and requested outputs.

Nothing that alters a physical or numerical result can be overridden from the command line. Because
every parameter lives in the case file, the case file and the run manifest can never disagree about
what was solved. See [Case files](case-files.md) for details.

## Pipeline stages

![End-to-end nanopnp pipeline from structure, profile, or mesh to solved quantities with content-hashed caching and verification gates](../assets/figures/pipeline-overview-light.svg#only-light)
![End-to-end nanopnp pipeline from structure, profile, or mesh to solved quantities with content-hashed caching and verification gates](../assets/figures/pipeline-overview-dark.svg#only-dark)

The full pipeline consists of twelve stages covering structure preparation, meshing, fixed-charge
deposition, solving, and post-processing. Depending on how you supply your geometry, `nanopnp`
enters the pipeline at the appropriate stage and skips everything upstream:

- **Protein structure (`structure:`):** starts at stage 1 (`structure`).
- **Pre-extracted pore profile (`inputs.profile`):** starts at stage 5 (`region`).
- **Idealised pore (`geometry.pore`) or external mesh (`inputs.mesh`):** enters at stage 6 (`mesh`),
  after validating the case configuration.

| Stage | Name | What it produces |
|---|---|---|
| 1 | `structure` | Aligned protein assembly (PDB/mmCIF and optional MD trajectory) with the Cₙ symmetry axis placed along `r = 0` |
| 7a | `protonation` | Per-frame atomic partial charges and radii from PDB2PQR/PROPKA or `inputs.pqr` (runs right after stage 1 so pH changes propagate into the density map and mesh) |
| 2 | `density` | 3D atomic density map smeared with van der Waals Gaussian kernels and averaged across frames |
| 3 | `symmetry` | Azimuthally averaged `(r, z)` density map with Cₙ symmetry variance metrics |
| 4 | `contour` | Conditioned, gate-verified 2D pore profile (`nanopnp/profile/v0.5`) extracted at the chosen isolevel |
| 5 | `region` | Model-frame domain assembly shifting the membrane midplane to `z = 0` and attaching the lipid bilayer and hemispherical reservoirs |
| 6 | `mesh` | Loaded or generated 2D-axisymmetric finite-element mesh verified by element-quality and wall-resolution gates |
| 7b | `charge` | Fixed-charge density and dielectric fields projected onto the mesh, verified for charge conservation |
| 8 | `materials` | Concentration- and wall-dependent electrolyte correction functions |
| 9 | `case` | Validated, resolved case configuration (checked up front before meshing or solving begins) |
| 10 | `solve` | Converged steady-state finite-element solution obtained via continuation |
| 11 | `qoi` | Scalar quantities of interest (ionic current, conductance, transport numbers, electro-osmotic flow) |
| 12 | `report` | Optional exported 2D spatial fields (XDMF/HDF5 or VTU) |

You can stop after any intermediate stage with `--upto <stage>` (for example,
`nanopnp run case.yaml --upto contour`), list all registered stages with `nanopnp stage --list`, or
run and export a single stage with `nanopnp stage <name> case.yaml --export PATH` (see
[Exporting what the stages store](geometry.md#exporting-what-the-stages-store)).

See [Structures and trajectories](structures.md) for stage 1,
[From a structure to a mesh](geometry.md) for stages 2–6, and
[From a structure to a charge](charge.md) for stage 7 (`7a` protonation and `7b` charge deposition).

## Artefacts and the store

Every stage produces an **artefact** containing its output files, producing parameters, and a
human-readable summary. Its **content hash** is computed from the actual payload and parameters—never
from file paths or timestamps—and serves as its cache key in the store.

Before running a stage, `nanopnp` computes its expected key from its inputs:

- If an artefact with that key already exists in the store, `nanopnp` reuses it immediately.
- If you change one parameter, only the stages downstream of that change are recomputed.

See [Example 04](../_generated/examples/04-python-api.md) for a live demonstration of stage caching
and input substitution. You can also edit an exported artefact by hand and supply it back; `nanopnp`
detects the change via its hash and records it in the manifest as a substituted input.

## Run directory and provenance manifest

Each completed run writes three files into its run directory:

- `case.yaml` — a verbatim copy of the case file that was run;
- `run.json` — the structured run record listing stages, artefact hashes, and computed quantities;
- `manifest.json` — the complete provenance manifest recording input hashes, software environment,
  mesh quality, charge conservation, electrolyte parameters, solver settings, stabilisation mode,
  and any deviations from the validated model (see [Provenance and deviations](provenance.md)).

If a case references custom electrolyte correction files by path, `nanopnp` also copies each file
verbatim into a `corrections/` subdirectory inside the run directory so the run remains
self-contained.

Run records are versioned by schema. Prior to `v1.0`, records written by an older incompatible
version are refused rather than silently migrated; re-run the case to generate a current record.

## Verification gates

Whenever a numerical or physical issue could silently corrupt a result, `nanopnp` enforces a hard
**gate** and aborts the run rather than returning suspect numbers. Built-in gates check element
quality, non-negative radial coordinates, fixed-charge conservation, ion concentration positivity
at every Newton step, steric packing limits, and agreement between the two independent ionic-current
extraction routes.

When a gate fails, `nanopnp` exits with code `4` and reports the gate name, the offending value,
and its spatial location (see [Running and exit codes](running.md)).
