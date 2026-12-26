# Case files

A case file is a YAML document starting with `schema: nanopnp/case/v0.8` and a `name`. Every
available field—along with its type, schema default, valid values, and validated ePNP-NS default—is
documented in the auto-generated [case-file reference](../_generated/reference/case-file.md). This
page explains how the sections fit together in practice.

## A minimal example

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

This minimal case is valid and runnable, but note that it solves **classical PNP-NS** rather than
the validated ePNP-NS model. Each correction's schema default is `none`, whereas the validated model
selects `willems2020_nacl` for each property ([Willems et al. (2020)][willems2020]) and `borukhov`
for steric exclusion ([Borukhov et al. (1997)][borukhov1997]; see the
*Validated default* column in the [case-file reference](../_generated/reference/case-file.md)).
Because the corrections are omitted here, the run manifest will explicitly list them as deviations.
To run the full validated ePNP-NS model, include the `electrolyte.corrections` block as shown in
[example 01](../_generated/examples/01-quickstart.md).

## Top-level sections

| Section | Purpose |
|---|---|
| `inputs` | External inputs supplied by `path` and `format`: a `mesh`, a pore `profile` (meshed by stages 5–6), an optional `charge` field (from a file or an analytic `form`), a dielectric field `eps_r`, or a pre-computed `pqr` file replacing PDB2PQR/PROPKA (see [Supplying a PQR](charge.md#supplying-a-pqr)) |
| `electrolyte` | Ion species and valences, bulk concentration, temperature, parameter file, and individual correction switches |
| `boundary_conditions` | Applied bias, grounded electrode (`cis` or `trans`), and wall boundary conditions |
| `physics` | Governing model (`epnp-ns`, `pnp-ns`, `pnp`, `pb`, `pb-linear`, `poisson`), flow switches (such as opt-in `density_continuity`, which is off by default and unsupported by the continuation ladder), solid permittivities, an optional list of the model's `terms`, and optional custom field `names` |
| `numerics` | Finite-element orders, nonlinear and linear solver settings, continuation ladder, stabilisation mode, wall-distance options, and generated mesh sizes (`numerics.mesh`) |
| `outputs` | Requested outputs: `current`, `transport_numbers`, `eof_rate`, `rectification`, `reversal_potential`, `reversal_crossing`, `slope_conductance`, `mesh_error`, `analyte_force`, and `fields` |
| `structure`, `geometry` | Protein structure/trajectory inputs and symmetry, density smearing, contour extraction, membrane and reservoir dimensions, or an idealised `geometry.pore` shape (see [Structures and trajectories](structures.md) and [From a structure to a mesh](geometry.md)) |
| `charge` | Protonation pH, force field, titration method, per-residue protonation overrides (`edits`), charge smearing, and optional ion-exclusion shell / derived dielectric switches (see [From a structure to a charge](charge.md)) |
| `models` | Separate molecular, continuum, and physics model files merged into a study (see the [case-file reference](../_generated/reference/case-file.md#models)) |
| `variables` | Named constants and expressions that can be referenced across case fields (see the [case-file specification](../_generated/model/specification/05-software-design/03-1-case-file.md)) |

### Composing a model from its terms {#composing-a-model}

Use `physics.terms` to choose the terms that a coupled model (`epnp-ns`, `pnp-ns` or `pnp`) solves.
List every term that the model keeps, by the name that the *Equations* screen shows (*Nernst–Planck*
takes an en dash). This case solves PNP-NS without the flow carrying the ions, by leaving out
*Advection*:

```yaml
physics:
  model: pnp-ns
  terms:
    - Poisson
    - Nernst–Planck
    - Momentum
    - Inertia
    - Velocity continuity
    - Body force
    - No corrections
numerics:
  continuation: none
```

- **Terms you can leave out:** *Advection* (the flow carrying the ions) and *Body force* (the ions
  driving the flow). Every other term must stay in the list. Most have a switch or a correction of
  their own, and `nanopnp` then names the setting to change instead.
- **Terms you can add:** any single term that an installed package registers. You can mix the terms
  of several packages. A term that adds a force needs the flow, so it has no effect while
  `physics.flow` is `false`.
- **Continuation:** a composed model is solved in one stage, so set `numerics.continuation: none`. A
  strongly charged pore may then not converge; `nanopnp` stops and says so.
- **The record:** the run's manifest names the terms that you left out and added. No reference
  verifies a composed model as a whole.

### Customising solved field names {#the-names-of-the-solved-fields}

Use `physics.names` to give solved fields custom names in user-defined expressions and formulas.
Keys are the library's default field names (`phi`, `u`, `p`, `c_Na`, `j_Na`), and values are your
chosen names:

```yaml
physics:
  model: epnp-ns
  names: {phi: V, c_Na: sodium}
```

Formulas evaluated on runs of this model then reference `V` and `sodium` instead of `phi` and
`c_Na`. Vector fields inherit `_r` and `_z` suffixes (for example, `names: {u: w}` exposes `w_r`
and `w_z`), while a current-density name refers to its magnitude.

Field names must start with a letter and contain only letters, digits, and underscores. Duplicate
mappings, collisions with reserved symbols (`r`, `z`, `F`, `speed`, `space_charge`), or collisions
with scalar output names (such as `bias` or `current`) are rejected before solving. Unused keys are
ignored and reported via `Definitions.unused`.

Renaming fields does not change any cache key—a renamed case reuses cached stages from its
unrenamed counterpart—and plot/map labels continue to display the standard library names. If a
study defines its own `physics.names`, it replaces the underlying physics model's mapping entirely.

### Idealised pore shapes

Set `geometry.pore.shape` to a registered shape (`cylinder`, or any custom shape provided by an
extension package) and place its geometric parameters beside it in `geometry.pore`. For example,
`cylinder` requires `radius_nm`; extension shapes declare their own parameters (see
[Extensions](extensions.md#a-pore-shape-a-charge-form-and-a-stage)).

Missing or unrecognised shape keys are rejected when the case is validated. All shape parameters
are numeric, so they can be driven by `variables` expressions or varied in a parameter sweep.

### Unequal reservoirs

Set `electrolyte.trans_concentration_M` to simulate an asymmetric salt gradient where the *trans*
reservoir has a different bulk concentration from the *cis* reservoir (`concentration_M`):

```yaml
electrolyte:
  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]
  concentration_M: 1.0
  trans_concentration_M: 3.0
```

When `trans_concentration_M` is set, the applied bias represents the potential between two Ag/AgCl
electrodes, so the potential difference between the trans and cis solutions is
`φ_S,trans − φ_S,cis = V_bias + V_T ln(c_Cl,trans / c_Cl,cis)`
([specification §4.2](../_generated/model/specification/04-physics.md#42-governing-equations)). Here
`V_bias` is the cis-referenced bias, `V_T` the thermal voltage, and `c_Cl` each reservoir's chloride
concentration, standing in for its activity. Under `ground: trans`, `bias_V` carries the opposite
sign to the cis-referenced bias, so the physics is the same whichever electrode is grounded. The
uncharged thin-double-layer reversal-potential limit follows the liquid-junction theory of [Planck
(1890)][planck1890].

Because asymmetric reservoirs go beyond the symmetric reference model, setting
`trans_concentration_M` is recorded as a deviation in the manifest and enters the case hash. It
must be finite, positive, and distinct from `concentration_M`, and it requires a transport model
with `Cl-` present (it is rejected for `pb`, `pb-linear`, and `poisson`). The continuation ladder
handles both reservoir concentrations automatically. See
[Outputs and quantities](outputs.md#unequal-reservoirs) for the additional quantities reported
under salt gradients.

### Analytic fixed-charge forms

Instead of pointing `inputs.charge` at a file, you can define an analytic fixed-charge distribution
directly in the case file using a registered `form` (`uniform`, `gaussian_ring`, `slab`, or a
custom extension form) evaluated on a specified `(r, z)` grid:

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

Here `origin_nm` and `spacing_nm` are `(r, z)` pairs and `shape` is `(n_r, n_z)`. When `q_net_e` is
provided, `nanopnp` verifies that the integrated grid charge matches it. Form parameters enter
stage 7's cache key and can be swept like any other case field. `form` cannot be combined with
`path`, `artefact`, or `format`.

## Validation

Every case file is validated before meshing or solving begins. Unknown keys are rejected with a
suggestion for the closest valid name, and type mismatches report their exact dotted path.
Validation also catches unavailable correction models, unsupported outputs (such as `rectification`
on a single-bias run), unregistered physics models or solvers, and unstable velocity–pressure
element pairs. Any validation failure exits with code `3`.

To check a case file without loading external data or running any stage:

```bash
nanopnp validate case case.yaml
```

This validates the schema and parameter file references and prints the stages the case will run.

## Dotted field paths

Every case field can be addressed by its dotted path—such as `electrolyte.concentration_M`,
`boundary_conditions.bias_V`, or `electrolyte.corrections.diffusivity.wall`—with list items indexed
from zero (e.g. `electrolyte.species.0.name`). Sweeps, Python edits, and the browser workbench all
use the exact same schema-derived paths, ensuring consistent naming everywhere.

## How relative file paths resolve

Relative paths inside a case file (`inputs.*.path`, `structure.source.path`,
`structure.ensemble.trajectory`, and custom correction files) always resolve **relative to the
directory containing the case file**, regardless of your current working directory. This guarantees
that a case file, its sweep points, and `nanopnp reproduce` always load the same input files from
any directory.

Each run keeps its own copy of every custom correction file in the `corrections/` folder of its run
directory. The fields and section currents of a finished run are computed with the coefficients in that
copy, so you can edit, move, or delete your own file afterwards without changing an old run. Leave the
copy itself unedited: `nanopnp` rejects the fields of a run whose copy has changed, or whose artefact
store no longer holds the record of what the file contained. Runs made by an earlier version of
`nanopnp` have no copy, so keep the correction files of those runs as they were.

In Python, `Case.load()` remembers the case file's directory, and `Case.with_()` resolves any new
relative paths against that same directory so the manifest always records unambiguous absolute
paths. Only in-memory cases without a backing file (created via `Case.cylinder()` or
`Case.loads()`) resolve relative paths against the current working directory.

## Electrolyte parameter files

`electrolyte.parameters` selects the versioned YAML parameter file containing fitted electrolyte
properties and correction coefficients. See [Correction data files](../reference/corrections.md)
for details on shipped and custom parameter sets.

<!-- bibliography-refs:start -->
[borukhov1997]: ../reference/bibliography.md#borukhov1997
[planck1890]: ../reference/bibliography.md#planck1890
[willems2020]: ../reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
