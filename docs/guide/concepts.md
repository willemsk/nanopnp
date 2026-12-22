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

The full pipeline consists of twelve stages covering structure preparation, meshing, solving, and
post-processing. If you supply a pre-built mesh via `inputs.mesh`, `nanopnp` skips the upstream
geometry stages and runs only what is needed:

| # | Stage | What it produces |
|---|---|---|
| 9 | `case` | The validated, resolved case configuration |
| 6 | `mesh` | The loaded or generated finite-element mesh after quality checks |
| 7 | `protonation` | Per-frame atomic partial charges and radii from PDB2PQR/PROPKA or `inputs.pqr` |
| 7 | `charge` | Fixed-charge density and dielectric fields on the mesh, verified for charge conservation |
| 8 | `materials` | Concentration- and wall-dependent electrolyte correction functions |
| 10 | `solve` | The converged steady-state finite-element solution via continuation |
| 11 | `qoi` | Scalar quantities of interest (current, conductance, selectivity, electro-osmotic flow) |
| 12 | `report` | Optional exported 2D spatial fields (XDMF/HDF5) |

When a case defines a `structure:` block, `nanopnp` runs the full geometry pipeline automatically:

1. **`structure` (stage 1):** Reads a PDB or mmCIF structure (and optional MD trajectory),
   superposes ensemble frames, detects the Cₙ symmetry axis, and aligns it onto the z-axis at
   `r = 0`.
2. **`protonation`:** Runs before density deposition so changes in pH are reflected in the atomic
   density, pore contour, and mesh.
3. **`density` (stage 2):** Smears each frame's atoms onto a 3D grid using van der Waals Gaussian
   kernels and averages across frames.
4. **`symmetry` (stage 3):** Azimuthally averages the 3D density map into the (r, z) plane and
   quantifies any deviation from Cₙ symmetry.
5. **`contour` (stage 4):** Extracts the pore boundary at the chosen isolevel, smooths and
   conditions the polygon, and validates it against the largest sphere fitting along the pore axis.
   The output is a reusable pore profile (`nanopnp/profile/v0.5`).
6. **`region` (stage 5):** Shifts the profile into the model frame using
   `geometry.membrane.centre_z_nm`, attaches the lipid bilayer and hemispherical reservoirs, and
   verifies the protein–membrane junction.
7. **`mesh` (stage 6):** Meshes the assembled region using Netgen (or optionally Gmsh) and checks
   both element quality and wall resolution.

A case supplying `inputs.profile` starts at stage 5 (`region`). You can stop after any intermediate
stage with `--upto <stage>` (for example, `nanopnp run case.yaml --upto contour`), list all
registered stages with `nanopnp stage --list`, or run and export a single stage with
`nanopnp stage <name> case.yaml --export PATH` (see
[Exporting what the stages store](geometry.md#exporting-what-the-stages-store)).

See [Structures and trajectories](structures.md) for stage 1 and
[From a structure to a mesh](geometry.md) for stages 2–6.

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

A case that names its own correction files by path also gets a `corrections/` folder with a copy of each,
as the run read it.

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
