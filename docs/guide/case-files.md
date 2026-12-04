# Case files

A case file is YAML with `schema: nanopnp/case/v0.8` and a `name`. Every field is listed, with its
type, default, accepted values and validated default, in the generated [case-file
reference](../_generated/reference/case-file.md). This page explains how the document fits together.

## A minimal case

```yaml
schema: nanopnp/case/v0.8
name: my-pore

geometry:
  pore: {shape: cylinder, radius_nm: 2}
  membrane: {thickness_nm: 6}
  reservoir: {radius_nm: 10}

electrolyte:
  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]
  concentration_M: 0.1

boundary_conditions:
  bias_V: 0.05

physics:
  solid_permittivities: {membrane: 3.2}

outputs: [current, transport_numbers]
```

That is a complete case, but it does **not** solve the validated model. Each correction's schema
default, the value a case gets when it names nothing, is `none`; the validated run names
`willems2020_nacl` for each, as the [case-file reference](../_generated/reference/case-file.md)'s *Validated default* column shows. So a case that names no correction solves classical PNP-NS. Its manifest says so
by listing every correction as a deviation. To solve ePNP-NS, name the corrections, as [example
01](../_generated/examples/01-quickstart.md) does.

## The sections

| Section | Holds |
|---|---|
| `inputs` | Stage outputs supplied from outside, each by `path` and `format` (the §5.3.1 `inputs:` NOTE): a `mesh`, or a pore `profile` that stages 5 and 6 assemble and mesh, and optionally `charge`, by a file or by an analytic `form` (below), and `eps_r`, or a `pqr` of the structure's charges and radii, which replaces PDB2PQR and PROPKA (see [From a structure to a charge](charge.md#supplying-a-pqr)) |
| `electrolyte` | Species and valences, concentration, temperature, the correction parameter file, and each correction's model and parts |
| `boundary_conditions` | The bias, which electrode is grounded, and the wall conditions |
| `physics` | The model (`epnp-ns`, `pnp-ns`, `pnp`, `pb`, `pb-linear`, `poisson`), the flow switches (`density_continuity` adds PHY-07's density continuity, off by default and refused by the ladder), the solid permittivities, which are set here and nowhere else, and `names`, the model's names of its solved fields (below) |
| `numerics` | Element orders, the nonlinear and linear solvers, the continuation ladder, stabilisation, the wall-distance field, and the sizes of a generated mesh (`numerics.mesh`) |
| `outputs` | Which quantities to report: `current`, `transport_numbers`, `eof_rate`, `rectification`, `reversal_potential`, `reversal_crossing`, `slope_conductance`, `mesh_error`, `analyte_force`, `fields` |
| `structure`, `geometry` | The geometry pipeline: the structure file and its symmetry, the density map, the contour, the membrane and the reservoir, or `geometry.pore`, an idealised pore of a registered shape that stage 6 meshes (below). A `structure:` case walks every stage. See [Structures and trajectories](structures.md) and [From a structure to a mesh](geometry.md) |
| `charge` | Stage 7 on a structure: the pH, force field and titration of the protonation, a residue's pinned state (`edits`), the smearing of the deposit, and the two FR-15 switches, the ion-exclusion shell and the derived dielectric. See [From a structure to a charge](charge.md) |
| `models` | The molecular, continuum and physics model files a study is merged over. See the [case-file reference](../_generated/reference/case-file.md#models) |
| `variables` | Named values and expressions that a leaf of the case may name. See [§5.3.1's `variables:` NOTE](../_generated/model/specification/05-software-design/03-1-case-file.md) |

### The names of the solved fields

`physics.names` gives a solved field a name of the model's own. A key is the library's name of a field, as a
formula reads it by default (`phi`, `u`, `p`, `c_Na`, `j_Na`); its value is the model's name:

```yaml
physics:
  model: epnp-ns
  names: {phi: V, c_Na: sodium}
```

Every formula over the model's runs then reads `V` and `sodium`, and no longer `phi` and `c_Na`. A vector's
components take the name with `_r` and `_z`, so `names: {u: w}` gives `w_r` and `w_z`; a current density's size is
the name itself. A name is a letter, then letters, digits or underscores. Two keys of one name are refused when the
file is read. A name that is reserved, that `r`, `z`, `F`, `speed` or `space_charge` holds, that a number of the
run's record is read by, such as `bias` always and `current` where `outputs` selects `current`, or that two fields or
components share is refused before anything is solved, naming `physics.names`. A key that is no field of the model
is not used, and `Definitions.unused` lists it.

The table keys no stage: a renamed case reuses every stored stage of its twin. It is written in a physics model's
file or in any case's `physics:` block; a study's own table replaces its model's whole. Maps and plot labels keep the
library's names.

### A pore's shape

`geometry.pore.shape` names a registered shape, `cylinder` or an installed one, and the shape's numbers are keys of
`geometry.pore` beside it: a cylinder reads `radius_nm`, and a shape an installed package adds reads the keys it
declares ([Extensions](extensions.md#a-pore-shape-a-charge-form-and-a-stage)). A key the shape does not read, and
one it reads that is missing, are refused when the case is resolved, naming `geometry.pore.<key>`. Each is a number,
which a variable or an expression may give and a sweep may vary.

### Unequal reservoirs

`electrolyte.trans_concentration_M` gives the trans reservoir a bulk concentration of its own. `concentration_M`
stays cis's, and is both reservoirs' where the key is absent, which is the default:

```yaml
electrolyte:
  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]
  concentration_M: 1.0
  trans_concentration_M: 3.0
```

The bias is then applied between two Ag/AgCl electrodes, as in the laboratory: the two solutions differ by the
cis-referenced bias plus `V_T ln(c_trans/c_cis)`, concentrations standing for activities (PHY-09). The same
physics results under `boundary_conditions.ground: trans`. The key is a step outside the validated model, so the
manifest lists it as a deviation and it enters the case's hash. It is refused where it is not positive and
finite, where it equals `concentration_M`, beside the `pb`, `pb-linear` and `poisson` models, which read no
transport, and beside an electrolyte with no species `Cl-`, which has no such electrode. The continuation ladder
carries both reservoirs, so the key needs no other setting. What a run with two reservoirs reports differently is
in [Outputs and quantities](outputs.md#unequal-reservoirs).

### A charge written in the case

`inputs.charge` takes a `form` in place of a `path`: a registered analytic form of the fixed charge, the library's
`uniform`, `gaussian_ring` or `slab` or one an installed package adds, evaluated on a grid the case states:

```yaml
inputs:
  charge:
    form:
      name: gaussian_ring
      quantity: areal_charge_density
      parameters: {centre_r_nm: 6, centre_z_nm: 0, width_nm: 1, charge_e: -2}
      origin_nm: [0, -6]
      spacing_nm: [0.1, 0.1]
      shape: [121, 121]
      q_net_e: -2
```

`origin_nm` and `spacing_nm` are `(r, z)` and `shape` is `(n_r, n_z)`. `q_net_e`, when set, is the net charge the
grid is checked against, and a form's charge parameter, `gaussian_ring`'s `charge_e`, takes its sign. Each
parameter is a case leaf that keys stage 7. A `form` is written alone: beside `path`, `artefact` or `format` it is
refused.

## Validation

A case is validated before anything is solved. An unknown key is refused with a diagnostic naming
the key and suggesting the nearest accepted one (IF-03). A value of the wrong type is refused naming
its dotted path. So is a correction model no installed parameter file provides, or an output this
run cannot produce, such as `rectification` at one operating point. So is a physics model, a
stabilisation mode or a linear solver this install does not register, and a velocity-pressure
element pair that is not inf-sup stable in the case's stabilisation mode. Every refusal exits with
code `3`.

`nanopnp validate case case.yaml` makes every check a run makes before it meshes anything, the
parameter file's included, and prints the stages the case walks. It reads no file the case supplies
and solves nothing.

## Dotted paths

Every field has a dotted path: `electrolyte.concentration_M`, `boundary_conditions.bias_V`,
`electrolyte.corrections.diffusivity.wall`. A list element is reached by index:
`electrolyte.species.0.name`. Sweeps vary a case by these paths. The workbench's fields come
from the same walk over the schema, so the reference, the workbench and a sweep can never disagree
about what a field is called.

## A case's paths are read beside the case file

A relative path in a case is read beside the case file, not in the directory the command runs from.
That covers `inputs.*.path`, `structure.source.path`, `structure.ensemble.trajectory` and a
correction file named by path. A case reads the same files from any working directory, and so do
its edited copies, the members of a sweep over it and a reproduction of it.

`Case.load` keeps the directory of the file it read. An edit with `Case.with_` makes each relative
path absolute against that directory, a path the edit sets included, so a path the edit names is
read where every other path of that case is read. The manifest records the absolute paths. Only a
case that never had a file, one built by `Case.cylinder` or `Case.loads`, reads a relative path
against the working directory (§5.3.1).

## Correction parameter files

`electrolyte.parameters` names a correction parameter file: fitted coefficients, one file per
electrolyte, shipped with the package. Corrections are data, not code. See [correction data
files](../reference/corrections.md).
