# From a structure to a charge

Stage 7 assigns the fixed-charge distribution of a protein pore in two phases:

1. **Protonation:** Assigns atomic partial charges and radii to each structure frame using PDB2PQR
   ([Dolinsky et al. (2004)][dolinsky2004]; [Jurrus et al. (2018)][jurrus2018]) and PROPKA
   ([Olsson et al. (2011)][olsson2011]), or reads a pre-computed PQR file. This runs right after
   stage 1 so changes in pH also propagate through the density map, contour, and mesh.
2. **Deposition:** Smears those atomic charges into an axisymmetric fixed-charge density and
   projects it onto the finite-element mesh, followed by strict charge-conservation checks. This
   runs after stage 6 once the mesh is built.

See [From a structure to a mesh](geometry.md) for stages 2–6, and
[example 07](../_generated/examples/07-pdb-to-charged-run.md) for a complete walkthrough from a PDB
structure to a charged solve.

To run up through charge deposition without starting the PDE solve:

```console
$ nanopnp run case.yaml --store store --run-dir run --upto charge
```

Both halves are cached in the store. Changing `charge.ph`, pinning a residue's protonation `state`,
or changing `radius_scale` alters atomic positions or radii and recomputes density, contour, mesh,
and deposition. By contrast, a pure `charge_change_e` edit leaves atom coordinates untouched and
reuses the existing geometry and mesh. Set `geometry.density.atoms: as_loaded` if you want the
density map to use the original input atoms rather than the protonated coordinates (matching the
published reference workflow; see
[§4.4 of the specification](../_generated/model/specification/04-physics.md#44-fixed-charge-and-dielectric-model)).

For full mathematical details and case keys, see
[§4.4](../_generated/model/specification/04-physics.md#44-fixed-charge-and-dielectric-model) and
[§5.3.1](../_generated/model/specification/05-software-design/03-1-case-file.md#531-case-file). For
externally supplied gridded fields instead of structure-derived charges, see
[Charge and permittivity fields](fields.md).

## Charge configuration

Any case with a `structure:` block may include a `charge:` section. All keys are optional and
default to the validated ClyA reference settings ([Willems et al. (2020)][willems2020]):

```yaml
charge:
  ph: 7.5                         # pH used by PROPKA to assign protonation states
  forcefield: CHARMM              # PDB2PQR force field (CHARMM, PEOEPB, or SWANSON)
  titration: propka               # titration method: propka or none
  smearing:                       # charge deposition settings
    sharpness: 0.5                #   Gaussian width = sharpness × atomic radius
    grid_spacing_nm: 0.005        #   export lattice spacing
  exclusion_offset_nm: 0.0        # optional ion-exclusion shell built at stage 5 (0 = off)
  dielectric_transition_nm: 0.0   # optional smooth dielectric transition (0 = off)
```

`ph` is an experimental condition (like bulk salt concentration) and `grid_spacing_nm` is a
discretisation setting; every other switch away from its default is recorded in the manifest as a
deviation from the validated model. Keys that would have no effect—such as setting `ph` alongside
`titration: none`, or `smearing` alongside a supplied `inputs.charge`—are rejected during
validation rather than silently ignored. See the
[case-file reference](../_generated/reference/case-file.md) for all available options.

## Protonation

PDB2PQR runs independently on each aligned frame at `charge.ph` using `charge.forcefield`, with
PROPKA predicting titratable residue protonation states. Existing hydrogens and water molecules are
stripped first, and protonation-specific residue names (such as `HSE` or `GLH`) are normalised to
their parent names so the assigned states reflect PROPKA at the requested pH rather than labels
left in the input file. The two oxygens of a chain's last residue may carry the names that GROMACS
writes (`OC1` and `OC2`, or `O1` and `O2`). The density step does not recognise those names, though, so
rename the two atoms to `O` and `OXT` if `nanopnp` also builds the geometry from your structure. Chain
identifiers are preserved.

Setting `titration: none` skips PROPKA and assigns standard force-field protonation states to every
residue. Three force fields are supported—`CHARMM` ([Best et al. (2012)][best2012]), `PEOEPB`, and
`SWANSON`—because other PDB2PQR force fields assign zero radius to certain charged atoms, which
cannot be smeared with a Gaussian kernel.

For every frame, the protonation artefact records:

- **`Q_net`:** total net charge of the frame (the run's net charge is averaged across frames).
- **Unapplied states:** states preferred by PROPKA that the chosen force field cannot represent
  (for example, a neutral terminus or deprotonated cysteine under CHARMM). These keep the standard
  state and are logged with their predicted pKa—this is expected behaviour, not an error.
- **Per-chain differences:** chains of a homo-oligomer are protonated independently rather than
  forced to be identical; any residue whose charge differs between chains is reported.
- **Turned side chains:** where a hydrogen that PDB2PQR adds would clash with a neighbour, PDB2PQR
  turns that residue's side chain. This is more likely at acidic pH, where many carboxyl groups gain a
  proton. The density and the charge use the side chain where PDB2PQR put it, and the run warns and
  records each such residue. The run stops if the turn also pulls the terminal oxygen of a chain's
  last residue out of place. In that case, complete that side chain in your structure and turn it
  away from its neighbours, or change `charge.ph`.

Inspect this record with `nanopnp stage protonation case.yaml --json`, or export the protonated
charges and radii as a multi-model PQR file with `--export protein.pqr`.

### Inspecting net charge against pH

Protonation assigns each titratable group an integer charge at `charge.ph`. To inspect how
sensitive the net charge is to pH, call `nanopnp.charge.titration.averaged_net_charge(table, ph)`,
which returns each frame's fractional net charge across any pH values using PROPKA's per-frame pKa
values (defined under
[§4.4](../_generated/model/specification/04-physics.md#44-fixed-charge-and-dielectric-model)).
Residues whose state or charge you edited, unapplied force-field states, and groups without a pKa
keep their assigned charge. Pass `rounded=True` to use integer charges (matching each frame's
`Q_net` at `charge.ph`), and call `titrated_groups(table)` to list titrated groups with their mean,
minimum, and maximum pKa across frames. This curve is for inspection only—every solve uses whole
protonation states. The workbench plots it under **Protonation**
([Molecular](workbench/molecular.md#ensemble-protonation-and-charge-edits)).

To preview the impact of per-residue edits before running deposition, call
`nanopnp.charge.edits.net_charge_change(table, edits)` with the unedited table and resolved edits:
charge edits add their delta across all subunit copies, state edits add the charge difference
between target and current states, and radius edits leave net charge unchanged.

### Supplying a PQR

To bypass PDB2PQR/PROPKA and supply pre-computed charges and radii (either exported from an earlier
run or generated externally), use `inputs.pqr`:

```yaml
inputs:
  pqr: {path: protein.pqr, format: pqr}
```

Omit PDB2PQR/PROPKA keys under `charge:` when supplying a PQR file, but keep your `structure:`
section so stages 1–6 can still build the pore geometry. Stage 7 superposes each PQR frame onto the
aligned structure's C-alpha atoms and verifies that heavy atoms match and every atom carries a
positive radius; mismatched structures or frame counts are rejected. A side chain that the PQR holds
turned but not distorted is accepted, with the same warning and record as above, so an exported PQR
reads back. For multi-frame PQR files,
enclose each frame between `MODEL` and `ENDMDL` records (concatenated files without `MODEL` records
are rejected to prevent charges from summing across frames). If you also use `charge.edits`, assign
each subunit its own chain identifier. Because deposition depends only on atomic positions, charges,
and radii, re-supplying an exported PQR reproduces the exact same charge field.

## Charge deposition

![ClyA's fixed charge as protonated atoms, as the azimuthally averaged lattice and as the deposit on each mesh element](../assets/figures/charge-deposition-light.svg#only-light)
![ClyA's fixed charge as protonated atoms, as the azimuthally averaged lattice and as the deposit on each mesh element](../assets/figures/charge-deposition-dark.svg#only-dark)

The charge of the protonated atoms reaches the mesh unchanged, and the run checks this before it solves.
{ .np-caption }

Each charged atom is smeared into a 3D Gaussian of width `sharpness × atomic radius`, whose exact
azimuthal average around the pore axis is evaluated in closed form without constructing a 3D grid.
Uncharged atoms are skipped.

The resulting axisymmetric charge density is accumulated on an `(r, z)` **export lattice** at
`grid_spacing_nm` (scaled per atom so the lattice conserves `Q_net` exactly) and then **projected
onto the finite-element mesh** across all domains so every triangle carries the exact charge of its
underlying lattice nodes.

**Why projection rather than point sampling?** Atomic fixed charges oscillate in sign over
hundredths of a nanometre—much finer than a typical finite-element triangle. Sampling that field at
quadrature points causes severe aliasing where the integrated charge drifts with quadrature order
and fails to converge under mesh refinement. Weighted element projection integrates every atom
directly onto the finite-element basis, avoiding aliasing completely.

Before deposition begins, stage 7 verifies that at least half of the absolute atomic charge falls
inside the mesh's solid regions and that no lattice charge spills outside the mesh domain, catching
coordinate-frame mismatches immediately.

## The conservation report

After deposition, stage 7 verifies that the fixed charge assembled on the finite-element mesh
matches the atomic structure. You can view the full report with:

```console
$ nanopnp stage charge case.yaml --store store --json
$ nanopnp inspect run
```

| Check | What it compares |
|---|---|
| `producer` | Total integral of the export lattice against atomic `Q_net` |
| `consumer` | Total integral on the finite-element mesh (at solve quadrature order) against the lattice |
| `quadrature_agreement` | Mesh integral at solve quadrature order against a higher quadrature order |
| `per_plane` | Cumulative charge below horizontal planes across the protein (on both lattice and mesh) against the exact atomic positions |
| `boundary_ring` | Residual charge along the outer edge of the export lattice |
| `axis_guard_deficit_e` | Charge that an axis guard would clip if the lattice were reloaded as an external field |

Each entry reports its measured value alongside its tolerance. While `producer` and `consumer` are
exact by construction (catching missing atoms, frames, or `2πr` factors), `per_plane` checks
spatial distribution directly against the closed-form atomic positions, catching axial shifts even
when total charge is preserved. Any check outside tolerance aborts the run with exit code `4`.

### Exporting the charge field

```console
$ nanopnp stage charge case.yaml --store store --export charge.field.yaml
```

This writes the export lattice as a `nanopnp/field/v0.5` areal charge density (with array data in
`charge.field.npz`), or as `.dx`, `.mrc`, or `.ccp4` for external tools.

To reuse the charge within `nanopnp`, supply either the PQR file or this lattice with
`inputs.charge.deposit: true` ([Maps finer than the mesh](fields.md#deposit)). Without that setting
the lattice is sampled, and the quadrature-agreement check rejects it on a mesh coarser than its
features.

### Exporting the solid fraction

```console
$ nanopnp stage charge case.yaml --store store --export chi.field.yaml --field solid_fraction
```

Passing `--field solid_fraction` exports stage 7's solid-fraction field `χ` (dimensionless, in
`[0, 1]`) as a field document (`chi.field.npz`) or `.dx`/`.mrc`/`.ccp4` grid. This requires either
a supplied `inputs.eps_r` or a derived smooth dielectric via `charge.dielectric_transition_nm`
(below). For derived fields, provenance notes record the transition width and which solid domains
are held at `χ = 1` outside the grid.

## Optional interface switches {#the-two-fr-15-switches}

The validated ePNP-NS model uses a sharp protein–electrolyte boundary where ions can approach the
pore wall directly. Two optional switches—both off by default, built from the stage-4 profile, and
recorded as deviations when enabled—let you explore alternative interface treatments:

- **`exclusion_offset_nm` (ion-exclusion shell):** Stage 5 offsets the pore outline outward by this
  distance and meshes the resulting band as an `exclusion` Stern layer ([Stern (1924)][stern1924])
  that ions cannot enter. No-slip, no-flux, and wall-distance calculations move to the outer
  boundary of this shell (see [Stage 5: region assembly](geometry.md#stage-5-region-assembly)).
- **`dielectric_transition_nm` (smooth dielectric transition):** Stage 7 builds a smooth solid
  fraction `χ` transitioning from `1` in the protein to `0` in water over this width centred on the
  pore outline, blending the protein and electrolyte permittivities while keeping the lipid bilayer
  sharp.

Both switches are rejected if they would have no effect (for example, alongside a supplied mesh) or
if set below the resolution of the underlying density grid.

In a workbench project, both widths belong to the continuum model (studies can override them per
study). Set *Dielectric transition width* in **Meso → Charge map**; a nonzero value enables the
*Dielectric on the mesh* layer there ([Meso](workbench/meso.md#charge-map)).

Place a probe on the **Charge map** to inspect which residues dominate the local fixed charge: the
workbench reports the deposited volume charge density at that point and lists the top five
contributing residues with their signed densities and fractional shares (defined as each residue's
magnitude divided by the sum of all residues' magnitudes, keeping shares in `[0, 1]` even where
opposite charges nearly cancel). Call `ResidueCharges.probe` in `nanopnp.plot.data` for the same
breakdown in Python.

## Physics models that accept fixed charge {#which-models-take-a-charge}

Stage 7 queries each physics model's declaration rather than hard-coding model names. Among the
built-in models, `epnp-ns`, `pnp-ns`, `pnp`, and `poisson` accept both `fixed_charge` and
`solid_fraction`, whereas `pb` and `pb-linear` accept neither. Structure cases using `pb` or
`pb-linear` skip protonation automatically, and supplying `inputs.pqr` alongside them is rejected.
See [Adding a physics model](../project/physics-models.md) for how custom models declare their
required inputs.

<!-- bibliography-refs:start -->
[best2012]: ../reference/bibliography.md#best2012
[dolinsky2004]: ../reference/bibliography.md#dolinsky2004
[jurrus2018]: ../reference/bibliography.md#jurrus2018
[olsson2011]: ../reference/bibliography.md#olsson2011
[stern1924]: ../reference/bibliography.md#stern1924
[willems2020]: ../reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
