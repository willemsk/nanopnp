# Meshes

A simulation mesh can either be supplied externally through `inputs.mesh` or generated
automatically by `nanopnp`. Cases defining `geometry.pore`, `structure:`, or `inputs.profile` build
their own meshes in stages 5 and 6 (see [From a structure to a mesh](geometry.md)); you can also
generate standalone meshes for idealised pores or the ClyA reference geometry from the command
line.

## Coordinate system and supported formats

Meshes are 2D triangulations of the `(r, z)` half-plane in **nanometres**, with the axis of
rotational symmetry along `r = 0`. `nanopnp` reads two formats, selected by `inputs.mesh.format` or
inferred from the file extension:

- **Gmsh MSH** (`msh41`, `msh`, `gmsh`; `.msh`) — the recommended archival format;
- **Netgen** (`vol`, `netgen`; `.vol`).

Subdomains and boundaries are identified by their physical group names. 3D meshes and meshes with
any vertex at `r < 0` are rejected.

## Region and boundary names

![The computational half-plane with its boundary conditions, and a close view of the pore with the properties of each region](../assets/figures/axisymmetric-domain-light.svg#only-light)
![The computational half-plane with its boundary conditions, and a close view of the pore with the properties of each region](../assets/figures/axisymmetric-domain-dark.svg#only-dark)

Supplied meshes must use these domain and boundary names; ⟨c⟩ is the mean ion concentration and *d* the distance to the wall ([boundary conditions](../_generated/model/specification/04-physics.md#42-governing-equations)).
{ .np-caption }

The solver assigns physics and boundary conditions using a fixed set of domain and boundary names:

| Category | Recognised names |
|---|---|
| Domains | `electrolyte`, `cis`, `trans` (fluid); `membrane`, `protein`, `analyte`, `exclusion` (solid) |
| Boundaries | `axis`, `wall`, `membrane`, `membrane_outer`, `cis`, `trans`, `analyte`, `interface` |

If an external mesh uses different physical group names, map them in `inputs.mesh.groups` as
`{name_in_file: nanopnp_name}`. Multiple file groups can map to the same target name (useful when a
CAD tool splits one surface into several curves). Unnamed numbered groups are addressed as
`group-<number>` (or `surface-<number>` and `curve-<number>` if a surface and a curve share the
same numeric ID). Six rules are enforced strictly:

- **Every group must be mapped or recognised.** An unclaimed boundary would silently receive a
  natural (zero-flux) condition, so unmapped groups are rejected. Map interior fluid–fluid seams to
  `interface`.
- **Every edge around the fluid must be in a group.** Gmsh omits curves without a physical group
  from the file, so a forgotten piece of wall would receive no boundary condition. `nanopnp`
  reports how many fluid boundary edges lack a group and where the first one sits. Edges that do
  not touch the fluid (such as the membrane rim) and interior fluid seams may remain ungrouped.
- **No edge around the fluid may be `interface` or `membrane_outer`.** Neither name carries a
  boundary condition, which would leave the fluid open. Use `interface` only for interior fluid
  seams or solid–solid boundaries, and `membrane_outer` for the outer membrane rim.
- **Each surface and curve must belong to one group only.** Gmsh allows overlapping physical groups,
  which would count the fluid twice and double the computed current.
- **Domains and boundaries cannot be mixed.** Mapping a 1D boundary group to a 2D domain name (or
  vice versa) is rejected.
- **Mapping direction is checked.** Keys must be the names in your mesh file and values the
  `nanopnp` vocabulary names.

Pay special attention to the `wall` boundary: wall-distance corrections are measured exclusively
from `wall`, intentionally excluding the lipid bilayer (`membrane`). Labelling a membrane face as
`wall` will change the physics.

Every solid domain must be assigned a relative permittivity in `physics.solid_permittivities`,
except `exclusion` (an optional ion-exclusion Stern layer, [Stern (1924)][stern1924], which
automatically uses the pure-water dielectric constant because no ions are present inside it). Using
an `exclusion` domain is recorded as a deviation from the validated model.

## The quality check {#the-quality-gate}

Every mesh—whether supplied or generated—must pass an element quality check before any solve starts.
`nanopnp` rejects inverted elements and requires two triangle-quality metrics—**SICN** (Signed
Inverse Condition Number, from `−1` to `1`; zero or below marks an inverted element) and **gamma**
(inscribed-to-circumscribed radius ratio, normalised to `1` for an equilateral triangle)—each to
exceed `0.3`. If a mesh fails, `nanopnp` exits with code `4` and reports the failing metric, its
value, and the centroid of the worst element so you know exactly where to refine.

When wall corrections are enabled, a second **wall-distance gate** checks that the mesh is fine
enough near the pore wall to resolve the rapid wall-correction gradients.

## Idealised cylindrical pores

To model a straight cylindrical pore through a flat membrane with quarter-disc reservoirs on both
sides, declare `geometry.pore` and let stage 6 mesh it automatically:

```yaml
geometry:
  pore: {shape: cylinder, radius_nm: 2}
  membrane: {thickness_nm: 6}
  reservoir: {radius_nm: 10}
numerics:
  mesh: {maxh_nm: 4, wall_h_nm: 0.35}
```

Here `maxh_nm` sets the global element size and `wall_h_nm` sets the mesh spacing along the pore
wall (or `auto` to scale with the Debye length, [Debye & Hückel (1923)][debye1923]). These two
options apply only to generated meshes and are rejected alongside an external `inputs.mesh`.
Per-part sizing overrides (`numerics.mesh.sizes`) and `numerics.mesh.backend: gmsh` are rejected
(exit code `3`) when combined with `geometry.pore`. In the generated mesh, the pore lumen is tagged
`electrolyte`, the reservoirs `cis` and `trans`, and the pore entrances `interface`. The default
sizes are chosen for fast exploratory runs rather than mesh-converged predictions.

You can also export the pore geometry to a standalone YAML file with:

```bash
nanopnp geometry cylinder --out pore.geometry.yaml
```

Use `--pore-radius-nm`, `--membrane-thickness-nm`, and `--reservoir-radius-nm` to size the geometry
(`nanopnp geometry cylinder --help`), and pass mesh-sizing flags to `nanopnp mesh`
(`nanopnp mesh --help`).

## Generating standalone mesh files

```console
$ nanopnp mesh pore.geometry.yaml --out pore.msh
$ nanopnp mesh reference --out clya-reference.msh
```

- **`nanopnp mesh <geometry-file>`** builds a mesh from a geometry file using `--maxh-nm` and
  `--wall-h-nm`.
- **`nanopnp mesh reference`** builds the ClyA reference geometry using the published mesh preset,
  already tagged with the standard `nanopnp` group vocabulary.

Both commands run the same quality checks as `nanopnp run`, print the mesh's content hash and a
ready-to-paste `inputs.mesh` YAML snippet, and refuse to write a file if any gate fails. Because
these commands produce standalone input files, runs using them record the mesh purely by its
content hash.

## Customising mesh sizes for protein pores

![The default mesh of ClyA over the whole domain, around the pore and at the wall, with each size key written where it applies](../assets/figures/mesh-grading-light.svg#only-light)
![The default mesh of ClyA over the whole domain, around the pore and at the wall, with each size key written where it applies](../assets/figures/mesh-grading-dark.svg#only-dark)

Elements are finest where the solution changes fastest, at the pore wall and on the axis inside the pore, and coarsest in the reservoirs.
{ .np-caption }

Meshes generated from `inputs.profile` or a `structure:` block default to the reference size table:
10 nm globally, 0.1 nm inside the protein domain, 2.8 nm in the electrolyte domain (reservoirs and
lumen), 5 nm along the outer reservoir arc, and 0.075 nm along the symmetry axis inside the pore, plus `wall_h_nm` on
the pore wall. You can override any individual region size or scale the entire mesh uniformly:

```yaml
numerics:
  mesh:
    maxh_nm: 10
    sizes: {protein_nm: 0.2, electrolyte_nm: 2.8, arc_nm: 5, axis_in_pore_nm: 0.075}
    size_scale: 2
```

Unspecified entries keep their defaults, and `size_scale` multiplies every size uniformly—handy for
running a quick coarse trial or a systematic mesh-convergence sweep while preserving relative
grading. Custom sizes enter the mesh cache key (supplying the exact default values hits the same
cache entry). Note that an element size only constrains parts wider than that size; thin geometric
features are naturally bounded by their own width.

## Choosing the mesher of a generated mesh

For cases that generate their mesh from `inputs.profile` or a `structure:` section, `nanopnp` uses
**Netgen** by default. To use **Gmsh** instead (not supported with `geometry.pore`), set:

```yaml
numerics:
  mesh: {backend: gmsh}
```

Because Gmsh is GPL-2+, it is an optional extra and is never imported on the default path. Install
it with `pip install "nanopnp[gmsh] @ git+https://github.com/willemsk/nanopnp"` (or
`uv sync --all-extras` in a source checkout). On Linux, the Gmsh wheel dynamically links native
OpenGL and X11 libraries that `uv`/`pip` cannot install automatically:

- **Debian / Ubuntu:** `sudo apt-get install -y --no-install-recommends libglu1-mesa libxft2 libxinerama1 libxcursor1`
- **Arch Linux:** `sudo pacman -S glu libxft libxinerama libxcursor`

If the extra or native libraries are missing, case validation still succeeds, and execution stops
at the meshing stage (exit code `3`) with a diagnostic naming the missing package or shared
library. Upstream stages remain cached, so re-running after installing Gmsh only computes the mesh.

Both Netgen and Gmsh mesh the exact same assembled region under the same target size table and pass
identical quality and wall-resolution gates. On the ClyA reference geometry, Gmsh typically
produces slightly more triangles in less time, with conductances agreeing within 10⁻³ of Netgen in
automated verification. The chosen backend is part of the mesh's cache key, so switching backends
generates a separate cached mesh and disables cross-backend warm starts in sweeps. Anisotropic
boundary layers (`boundary_layer: true`) are not currently supported on either backend.

## Content-based mesh identity

A mesh is identified by a canonical hash of its vertex coordinates, element connectivity, and
physical group tags—never by its filename, path, or file-format metadata. Copying or renaming a
mesh file hits the existing store cache, whereas adding or retagging even a single boundary edge
produces a distinct mesh hash.

<!-- bibliography-refs:start -->
[debye1923]: ../reference/bibliography.md#debye1923
[stern1924]: ../reference/bibliography.md#stern1924
<!-- bibliography-refs:end -->
