# Concepts

`nanopnp` turns a single **case file** into a reproducible **run** by executing a pipeline of
modular **stages**. Each stage saves a typed, content-hashed **artefact** into a **store**, and
every completed run writes a **manifest** recording exactly how its results were produced.

## The case file

A case file is a single YAML document (`schema: nanopnp/case/v0.10`) that specifies everything needed
for a simulation: geometry or mesh inputs, electrolyte composition and corrections, boundary
conditions, physics model switches, numerical settings, and requested outputs.

Nothing that alters a physical or numerical result can be overridden from the command line. Because
every parameter lives in the case file, the case file and the run manifest can never disagree about
what was solved. See [Case files](case-files.md) for details.

## Pipeline stages

![The pipeline's stages in the order a run walks them, marking where each input joins and which stages are gated](../assets/figures/pipeline-overview-light.svg#only-light)
![The pipeline's stages in the order a run walks them, marking where each input joins and which stages are gated](../assets/figures/pipeline-overview-dark.svg#only-dark)

Your input decides where a run starts; from there each stage reuses its stored result while its inputs are unchanged, and a failed gate stops the run.
{ .np-caption }

The full pipeline consists of twelve numbered stages covering structure preparation, meshing,
fixed-charge deposition, solving, and post-processing. Every run first validates the case (stage 9,
`case`). It then enters the pipeline according to how you supply the geometry, and skips the
geometry stages upstream:

- **Protein structure (`structure:`):** stage 1 (`structure`).
- **Pore profile (`inputs.profile`) or idealised pore (`geometry.pore`):** stage 5 (`region`).
- **External mesh (`inputs.mesh`):** stage 6 (`mesh`).

The table lists the stages in the order they run, which differs from their numbering.

| Stage | Name | What it produces |
|---|---|---|
| 9 | `case` | Validated, resolved case configuration |
| 1 | `structure` | Aligned protein assembly (PDB/mmCIF and optional MD trajectory): frames superposed, and the Cₙ symmetry axis found and placed along `r = 0` |
| 7a | `protonation` | Per-frame atomic partial charges and radii from PDB2PQR/PROPKA or `inputs.pqr` (before the density map, so pH changes reach the mesh) |
| 2 | `density` | 3D atomic density map smeared with van der Waals Gaussian kernels and averaged across frames |
| 3 | `symmetry` | Azimuthally averaged `(r, z)` density map with Cₙ symmetry variance metrics |
| 4 | `contour` | Conditioned 2D pore profile (`nanopnp/profile/v0.5`) at the chosen isolevel, checked against the largest sphere that fits along the pore axis |
| 5 | `region` | Model-frame domain with the membrane midplane at `z = 0`, the lipid bilayer and hemispherical reservoirs attached, and the protein–membrane junction checked |
| 6 | `mesh` | Loaded or generated 2D-axisymmetric finite-element mesh verified by element-quality and wall-resolution gates |
| 7b | `charge` | Fixed-charge density and dielectric fields projected onto the mesh, verified for charge conservation |
| 8 | `materials` | Concentration- and wall-dependent electrolyte correction functions |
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
verbatim into a `corrections/` subdirectory inside the run directory, so you can edit the original
without affecting the run. Other inputs are recorded by path and hash, not copied, and
`nanopnp reproduce` refuses to run if one has moved or changed.

Run records are versioned by schema. Prior to `v1.0`, records written by an older incompatible
version are refused rather than silently migrated; re-run the case to generate a current record.

## Verification gates

Whenever a numerical or physical issue could silently corrupt a result, `nanopnp` enforces a hard
**gate** and aborts the run rather than returning suspect numbers. Built-in gates check element
quality, non-negative radial coordinates, fixed-charge conservation, ion concentration positivity
at every Newton step, the packing limit of ions that have a size, and agreement between the two
ionic-current extraction routes.

The packing limit applies only to a model with the steric flux. A model without it, such as the
classical `pnp-ns`, treats ions as points and can crowd them more densely than real ions allow. Such a
run continues. Its manifest records the largest packing fraction and where it occurs, and `nanopnp`
warns you if the fraction reaches 1.

When a gate fails, `nanopnp` exits with code `4` and reports the gate name, the offending value,
and its spatial location (see [Running and exit codes](running.md)).
