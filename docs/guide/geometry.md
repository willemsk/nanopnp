# From a structure to a mesh

Stages 2 through 6 convert the aligned protein structure from stage 1 into a quality-checked
2D-axisymmetric finite-element mesh:

- **Stage 2 (`density`):** smears atoms into a 3D volumetric density map.
- **Stage 3 (`symmetry`):** averages the 3D map azimuthally into the `(r, z)` plane.
- **Stage 4 (`contour`):** extracts and conditions the 2D pore outline.
- **Stage 5 (`region`):** registers the lipid bilayer and assembles the fluid and solid domains.
- **Stage 6 (`mesh`):** generates and validates the finite-element mesh.

![ClyA from PDB 2WCD after each stage: structure, protonated atoms, density, azimuthal average, contour, region and mesh](../assets/figures/structure-to-mesh-light.svg#only-light)
![ClyA from PDB 2WCD after each stage: structure, protonated atoms, density, azimuthal average, contour, region and mesh](../assets/figures/structure-to-mesh-dark.svg#only-dark)

The pipeline turns an atomic structure, here ClyA (PDB 2WCD), into a finite-element mesh by averaging it around the pore axis and tracing its outline.
{ .np-caption }

See [Structures and trajectories](structures.md) for stage 1 and
[example 06](../_generated/examples/06-pdb-to-mesh.md) for a complete walkthrough from a PDB file.

To run the geometry pipeline without starting a solve:

```console
$ nanopnp run case.yaml --store store --run-dir run --upto mesh
```

Because each stage is cached in the store, adjusting a parameter only recomputes stages downstream
of that change. Use `nanopnp stage <name> case.yaml` to run through a single stage and inspect its
artefact summary.

For exact formulas, gate thresholds, and ClyA benchmark measurements, see the
[specification](../_generated/model/specification.md) (stages in
[§5.2.1](../_generated/model/specification/05-software-design/02-pipeline-stages.md#521-contour-conditioning-and-its-gate)–[§5.2.2](../_generated/model/specification/05-software-design/02-pipeline-stages.md#522-meshing),
case keys in [§5.3.1](../_generated/model/specification/05-software-design/03-1-case-file.md#531-case-file))
and the ClyA geometry notes
([§1.3](../_generated/model/knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md#13-stage-4-on-real-and-synthetic-inputs-measured),
[§1.4](../_generated/model/knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md#14-2wcd-against-the-reference-polygon-and-the-isolevel-lever)).

## Geometry configuration

Every key in the `geometry:` block is optional; defaults match the published ClyA model
([Willems et al. (2020)][willems2020]):

```yaml
geometry:
  density: {grid_spacing_nm: 0.05, kernel: gaussian_vdw, sharpness: 0.93, atoms: protonated}  # stage 2
  contour: {isolevel: 0.25, smoothing: taubin, simplify_tol_nm: 0.02}                        # stage 4
  membrane: {thickness_nm: 2.8, centre_z_nm: 0.0}                                            # stage 5
  reservoir: {radius_nm: 250.0}                                                              # stage 5
numerics:
  mesh: {backend: netgen, wall_h_nm: auto, size_scale: 1.0}                                  # stage 6
```

Gate thresholds are fixed in code rather than configurable per case, and are hashed into each
artefact key so runs that passed different verification standards can never be conflated.

## Stage 2: 3D density map

By default (`atoms: protonated`), stage 2 smears the protonated atoms—including added hydrogens—from
PDB2PQR; set `atoms: as_loaded` to use the input coordinates as loaded (see
[From a structure to a charge](charge.md)). Each atom is represented as a 3D Gaussian whose width is
its CHARMM van der Waals radius ([Best et al. (2012)][best2012]) multiplied by `sharpness`. Radii
are looked up strictly by residue and atom name from the bundled PDB2PQR CHARMM table; unrecognised
atoms are rejected rather than falling back to guessed element radii.

Within each frame, atomic Gaussians are combined via a probabilistic union
([Li et al. (2013)][li2013]) so the density runs smoothly from `0` in bulk solvent to `1` inside
the protein core. For multi-frame ensembles, the per-frame density maps are averaged.

`grid_spacing_nm` controls grid resolution between 0.025 nm and 0.05 nm, aligned to integer
multiples in the stage-1 frame so a column of grid nodes falls directly on the symmetry axis. All
voxels are verified to be finite and within `[0, 1]`.

## Stage 3: azimuthal symmetry averaging

Stage 3 requires no extra configuration—it uses the rotational order `n` from `structure.symmetry`.
It averages the 3D density map over the `n` cyclic rotations and then azimuthally around the z-axis
into a 2D `(r, z)` map without interpolation artefacts.

To help you assess how well an axisymmetric approximation fits your pore, stage 3 also computes two
azimuthal variances: the variance of the `n`-fold averaged map and the variance of the raw map.
Their difference measures the non-symmetric component of the structure. Inspect both in the stage
summary:

```console
$ nanopnp stage symmetry case.yaml --store store --json
```

`maximum` reports each variance's peak value and location, while `unresolved_radius_nm` marks the
inner radial zone where the grid is too coarse to resolve `n`-fold angular variations.

## Stage 4: contour extraction

Stage 4 extracts the pore outline from the `(r, z)` density map at `isolevel` (default `0.25`) and
conditions the closed polygon for finite-element meshing:

1. Morphological closing and opening with a disc of radius `2 × grid_spacing_nm` removes unmeshable
   slivers and narrow fins.
2. Optional Taubin smoothing (`smoothing: taubin`; [Taubin (1995)][taubin1995]) reduces grid
   stair-stepping without shrinking the loop.
3. Polyline simplification ([Douglas & Peucker (1973)][douglas1973]) within `simplify_tol_nm` (which
   must be smaller than `grid_spacing_nm`) and vertex-spacing cleanup produce a clean polygon.

For an outline without the corners that simplification leaves, set `spline: true`. Step 3 is then
replaced by a closed cubic spline through the smoothed points, sampled evenly at 1.25 times
`grid_spacing_nm`:

```yaml
geometry:
  contour: {isolevel: 0.25, smoothing: taubin, spline: true}
```

The spline needs `smoothing: taubin`, and `simplify_tol_nm` must stay at its default because the
spline does not read it. It gives a mesh with about 20 % more elements at the default sizes, and the
run records it as a deviation from the validated model.

The resulting contour must pass the geometric gates of
[§5.2.1](../_generated/model/specification/05-software-design/02-pipeline-stages.md#521-contour-conditioning-and-its-gate):
it must be a simple closed loop, stay clear of the symmetry axis, maintain meshable vertex spacing
and feature widths, and track the largest axial sphere clearing every atom across frames (cutting
no further inward than one grid spacing and sitting no more than 1.5 nm outward). Any violation
aborts the run with the failing criterion, measured value, threshold, and coordinates.

Stage 4 outputs a `nanopnp/profile/v0.5` pore profile in the stage-1 coordinate frame, marked
`provenance.source: pipeline`. You can export and reuse this profile directly in other cases (see
[Supplying a profile](#supplying-a-profile)).

## Stage 5: region assembly

### Registering the membrane

Because the atomic density map does not include a lipid bilayer, stage 5 places an analytic membrane
in `(r, z)`. Set `geometry.membrane.centre_z_nm` to the bilayer midplane's z-coordinate in the
stage-1 frame; stage 5 subtracts this offset so the continuum model places the membrane midplane at
`z = 0`.

Choosing `centre_z_nm` is part of preparing your biological system. For ClyA, the validation setup
aligns the C-alpha centroid of residues 8–292 with the published MD bilayer position (example 06
applies this offset during structure preparation so its cases leave `centre_z_nm: 0`). For a new
pore, obtain the bilayer position from an explicit-membrane MD simulation, the transmembrane
hydrophobic belt, or a database such as OPM/MemProtMD, and record your source.

Stage 5 fits the inner edge of the membrane (`membrane.thickness_nm`) cleanly against the outer
surface of the pore profile, surrounds the assembly with hemispherical reservoirs of radius
`reservoir.radius_nm`, tags every domain and boundary, and gates the protein–membrane junction so
no gaps or overlaps remain.

If `charge.exclusion_offset_nm` is set, stage 5 also offsets the pore outline outward to create an
ion-exclusion Stern shell ([Stern (1924)][stern1924]; `exclusion` domain); see
[Optional charge-pipeline switches](charge.md#the-two-fr-15-switches).

## Stage 6: meshing

Stage 6 meshes the assembled region using the reference size table of
[§5.2.2](../_generated/model/specification/05-software-design/02-pipeline-stages.md#522-meshing),
running Netgen by default or Gmsh when configured (see
[Choosing the mesher of a generated mesh](meshes.md#choosing-the-mesher-of-a-generated-mesh)).

`numerics.mesh.wall_h_nm` sets the target element size along the pore wall. With `auto`, `nanopnp`
scales the wall size to the electrolyte's Debye length ([Debye & Hückel (1923)][debye1923]; capped
at the reference model's wall size), so simulations at higher salt concentrations automatically
receive finer wall resolution.
`size_scale` multiplies every target size uniformly, making mesh-convergence studies as simple as
sweeping a single number.

Every generated mesh must pass the standard element quality checks
([The quality check](meshes.md#the-quality-gate)) as well as a wall-sizing check confirming that
wall boundary edges match the requested resolution. Generated meshes are cached by their recipe
(region and sizes), and the manifest records the content hash of the mesh actually solved.

## Supplying a profile

To bypass stages 1–4 and start directly from an existing pore profile (such as an exported contour
or the reference ClyA outline), use `inputs.profile`:

```yaml
schema: nanopnp/case/v0.10
name: from-profile
inputs:
  profile: {path: contour.profile.yaml}
electrolyte: ...
```

Omit the `structure:` block whenever `inputs.profile` is supplied. Stage 5 still applies
`geometry.membrane.centre_z_nm`, and the manifest records the profile file's SHA-256 digest under
`inputs.files`. Identical profiles produce identical meshes.

## Editing a contour by hand

Occasionally a flexible protein loop or low-density region produces a contour that needs manual
adjustment before meshing. You can edit a contour in two ways, both resulting in a profile file fed
into `inputs.profile`:

- **In the browser workbench (recommended).** Open **Meso → Outline** to edit vertex coordinates,
  add or remove points, verify geometric gates interactively, and save the edited profile alongside
  a derived case file. The workbench recomputes all polygon metrics and sets
  `provenance.source: hand-edit` automatically ([Meso](workbench/meso.md#outline)). For long
  outlines, select a contiguous run of vertices to apply Taubin smoothing without shrinking the
  pore, snap vertices onto the density isolevel, align them in `r` or `z`, or paste `(r, z)` rows
  directly from a spreadsheet into the *Vertices* table. If an edit causes the loop to
  self-intersect, the form warns you, disables *Save edit* until fixed, and lets you revert in one
  undo step.
- **By editing the YAML file directly.** Export stage 4's profile, edit `vertices`, and pass the
  file to `inputs.profile`. Note that the loader verifies four summary fields in the `provenance`
  block (`vertex_count`, `min_vertex_spacing_nm`, `min_feature_size_nm`, and `signed_area_nm2`)
  against the actual vertices and exits with code `3` if they do not match:

  ```text
  provenance.signed_area_nm2 is <recorded> but these vertices give <measured>; the provenance block
  does not describe this polygon
  ```

  When editing by hand, update all four measurements and set `provenance.source` to `hand-edit` so
  provenance remains accurate.

## Exporting what the stages store

Use `nanopnp stage <name> case.yaml --export PATH` to export any stage's artefact into a standard
external format determined by the file extension of `PATH`. Export paths do not affect cache keys,
unsupported stage/extension pairs are rejected before running, and failed writes leave no partial
files behind.

| Stage | Extension | Exported content |
|---|---|---|
| `structure` | `.pdb` | First frame of the aligned ensemble (plus a companion `.dcd` with all frames), in ångströms |
| `density` | `.dx`, `.ccp4`, `.mrc`, `.map` | 3D density map in OpenDX or CCP4/MRC format (ångströms) for molecular viewers |
| `density` | `.npz` | Raw `nanopnp` 3D density map in nanometres |
| `symmetry` | `.npz` | Azimuthally averaged `(r, z)` map and both azimuthal variances, in nanometres |
| `contour` | `.yaml` | Stored pore profile document, byte-for-byte |
| `region` | `.yaml` | Stored region document in the model frame (profile, membrane, reservoir, junction, exclusion shell), plottable with `nanopnp plot` |
| `mesh` | `.msh` | Stored Gmsh MSH 4.1 mesh, byte-for-byte |

3D structure and volumetric density exports use ångströms so they align cleanly in molecular viewers
such as VMD, ChimeraX, or PyMOL (CCP4/MRC grids also define their unit cell in ångströms). All
internal `nanopnp` artefacts and `.npz` exports remain in nanometres. To export stage 7's solid
fraction `χ`, see [Exporting the solid fraction](charge.md#exporting-the-solid-fraction).

<!-- bibliography-refs:start -->
[best2012]: ../reference/bibliography.md#best2012
[debye1923]: ../reference/bibliography.md#debye1923
[douglas1973]: ../reference/bibliography.md#douglas1973
[li2013]: ../reference/bibliography.md#li2013
[stern1924]: ../reference/bibliography.md#stern1924
[taubin1995]: ../reference/bibliography.md#taubin1995
[willems2020]: ../reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
