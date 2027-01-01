# Case files

A case file is a YAML document starting with `schema: nanopnp/case/v0.10` and a `name`. Every
available field—along with its type, schema default, valid values, and validated ePNP-NS default—is
documented in the auto-generated [case-file reference](../_generated/reference/case-file.md). This
page explains how the sections fit together in practice.

## A minimal example

```yaml
schema: nanopnp/case/v0.10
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
for steric exclusion ([Borukhov et al. (1997)][borukhov1997]; see the *Validated default* column in
the [case-file reference](../_generated/reference/case-file.md)). Because the corrections are
omitted here, the run manifest will explicitly list them as deviations. To run the full validated
ePNP-NS model, include the `electrolyte.corrections` block as shown in
[example 01](../_generated/examples/01-quickstart.md).

## Top-level sections

| Section | Purpose |
|---|---|
| `inputs` | External inputs supplied by `path` and `format`: a `mesh`, a pore `profile` (meshed by stages 5–6), an optional `charge` field (from a file or an analytic `form`), a dielectric field `eps_r`, or a pre-computed `pqr` file replacing PDB2PQR/PROPKA (see [Supplying a PQR](charge.md#supplying-a-pqr)) |
| `electrolyte` | Ion species and valences, bulk concentration, temperature, parameter file, and individual correction switches |
| `boundary_conditions` | Applied bias, grounded electrode (`cis` or `trans`), and wall boundary conditions |
| `physics` | Governing model (`epnp-ns`, `pnp-ns`, `pnp`, `pb`, `pb-linear`, `poisson`), switches for the flow and for ion `migration` (see [Switching off migration](#switching-off-migration)), the `density_continuity` that keeps the mass of the flowing water (on by default where the density varies; `false` keeps its volume instead), solid permittivities, an optional list of the model's `terms`, and optional custom field `names` |
| `numerics` | Finite-element orders, nonlinear and linear solver settings, continuation ladder, stabilisation mode, wall-distance options, and generated mesh sizes (`numerics.mesh`) |
| `outputs` | Requested outputs: `current`, `transport_numbers`, `eof_rate`, `rectification`, `reversal_potential`, `reversal_crossing`, `slope_conductance`, `mesh_error`, `analyte_force`, `pore_averages`, `pore_charge`, `pore_potential`, `water_conductance`, and `fields` (see [Outputs and quantities](outputs.md)) |
| `structure`, `geometry` | Protein structure/trajectory inputs and symmetry, density smearing, contour extraction, membrane and reservoir dimensions, or an idealised `geometry.pore` shape (see [Structures and trajectories](structures.md) and [From a structure to a mesh](geometry.md)) |
| `charge` | Protonation pH, force field, titration method, per-residue protonation overrides (`edits`), charge smearing, and optional ion-exclusion shell / derived dielectric switches (see [From a structure to a charge](charge.md)) |
| `models` | Separate molecular, continuum, and physics model files merged into a study (see the [case-file reference](../_generated/reference/case-file.md#models)) |
| `variables` | Named constants and expressions that can be referenced across case fields (see the [case-file specification](../_generated/model/specification/05-software-design/03-1-case-file.md)) |

### Composing a model from its terms {#composing-a-model}

Use `physics.terms` to customise which equation terms a coupled model (`epnp-ns`, `pnp-ns`, or
`pnp`) solves. List every active term using the exact names shown on the workbench's **Equations**
screen (note that *Nernst–Planck* uses an en dash). For example, the case below solves PNP-NS
without convective ion transport by omitting *Advection*:

```yaml
physics:
  model: pnp-ns
  terms:
    - Poisson
    - Nernst–Planck
    - Migration
    - Momentum
    - Inertia
    - Velocity continuity
    - Body force
    - No corrections
numerics:
  continuation: none
```

- **Omitting built-in terms:** Only *Advection* (fluid flow carrying ions) and *Body force*
  (electrostatic forcing on the fluid) may be omitted here. `nanopnp` refuses a list without any
  other built-in term, and names the switch or correction setting that governs it, where one does.
- **Adding extension terms:** Include any single term registered by an installed extension package
  ([A single term](extensions.md#a-single-term)); you can combine terms from multiple packages.
  Body-force terms require fluid flow and are inactive when `physics.flow: false`.
- **Continuation:** Composed models solve without a continuation ladder, so set
  `numerics.continuation: none`. Strongly charged pores may then fail to converge, in which case
  `nanopnp` aborts with a diagnostic.
- **Provenance:** The manifest records all omitted and added terms under `deviations`. No benchmark
  verifies an arbitrary composed model as a whole.

Up to `nanopnp/case/v0.8`, the drift of the ions in the electric field was part of *Nernst–Planck*.
When you bring such a file up to date, add *Migration* to its list
([Files from earlier versions](#files-from-earlier-versions)).

### Switching off migration {#switching-off-migration}

Set `physics.migration: false` to remove the drift of the ions in the electric field from their flux.
This setting is for teaching: the solution compares with no published result, and the manifest
records it as a deviation.

- **Continuation:** The continuation ladder does not support it, so set `numerics.continuation:
  none`.
- **Convergence:** Without migration no ion screens the fixed charge, and the potential can become
  very high. If the solve stops at its iteration limit, raise `numerics.nonlinear.max_iter`.
- **Currents:** Between equal reservoirs nothing then drives an ion, so every current is numerical
  noise at any bias. `nanopnp` reports no conductance, transport number, or rectification ratio for
  such a run. The exceptions are `physics.dielectric_gradient_forces: true` and a term from an
  extension package. Either can still drive a current, so `nanopnp` checks that current and reports
  these quantities where it can resolve them.
- **Reversal potential:** `reversal_potential` and `reversal_crossing` are rejected unless one of
  those two exceptions applies, because no bias then brings the current to zero.
- **Models:** `epnp-ns`, `pnp-ns`, and `pnp` accept this setting. The electrostatic models (`pb`,
  `pb-linear`, and `poisson`) solve no ion flux and reject it.

### Logarithms and element orders of the ions {#log-concentrations}

With no voltage between equal reservoirs, the water of the classical model (`pnp-ns`) must stand
still. On a finite mesh the ions' osmotic pressure is not balanced exactly, and what is left drives a
small false flow beside a charged wall. Two settings make it smaller:

- **Logarithms:** With `numerics.log_variables: true`, `nanopnp` solves for the logarithm of each
  concentration in place of the concentration itself.
- **Third-order ions:** With `P3` for `phi` and `c` under `numerics.elements`, it solves for the
  potential and the concentrations with third-order elements.

Leave the three keys unset and `nanopnp` chooses as follows:

| Case | Ions | `phi` and `c` |
|---|---|---|
| `epnp-ns` or `pnp-ns` with the flow, stabilisation `none` or `supg` | Logarithms | `P2` |
| The same, with a setting that refuses logarithms | Concentrations | `P3` |
| No flow, or stabilisation `willems2020` | Concentrations | `P2` |

Two settings refuse logarithms: `physics.dielectric_gradient_forces: true`, and the output
`analyte_force` beside a fitted permittivity. A case that sets `numerics.log_variables: true` with
either of them is rejected.

A value you set always holds. To use third-order ions in place of logarithms, set both parts:

```yaml
numerics:
  log_variables: false
  elements: {phi: P3, c: P3}
```

On the default mesh of the ClyA pore, the classical model's fastest false flow at 0 mV was 0.0007 %
of its flow speed at +10 mV with logarithms, and 0.24 % with third-order ions. Third-order ions took
2.2 to 2.4 times as long as second-order ones, and 1.9 times the memory. Logarithms took at most 7 %
longer and no more memory. The [record of these solves](../project/water-at-rest.json) holds every
number.

The manifest names the unknown and the element orders that were solved. It lists
`numerics.log_variables` under `deviations` where the case solved for the other unknown than the
default, as a case that refuses logarithms does.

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

When `trans_concentration_M` is set, the applied bias represents the voltage between two Ag/AgCl
electrodes, including the Nernstian chloride offset between the two reservoirs. Because asymmetric
reservoirs depart from the symmetric reference model, setting `trans_concentration_M` is recorded
as a deviation in the manifest and enters the case hash. It must be finite, positive, and distinct
from `concentration_M`, and requires a transport model containing `Cl-` (rejected for `pb`,
`pb-linear`, and `poisson`). The continuation ladder handles both reservoir concentrations
automatically.

See [Unequal reservoirs](outputs.md#unequal-reservoirs) for the electrode-offset equation,
Planck's liquid-junction limit, differential conductance (`slope_conductance`), and reversal
potential calculations.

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

## Relative file paths

Relative paths inside a case file (`inputs.*.path`, `structure.source.path`,
`structure.ensemble.trajectory`, and custom correction files) always resolve **relative to the
directory containing the case file**, regardless of your current working directory. This guarantees
that a case file, its sweep points, and `nanopnp reproduce` always load the same input files from
any directory.

Each run saves an archived copy of every custom correction file inside `<run-dir>/corrections/`.
Post-processing (exported fields and section currents) reads coefficients from that copy, so you
can safely edit, move, or delete your original parameter file afterwards without affecting archived
runs. Do not edit the archived copy itself: `nanopnp` refuses to load fields if the archived file
has been altered or if the artefact store no longer holds its hash record.

In Python, `Case.load()` remembers the case file's directory, and `Case.with_()` resolves any new
relative paths against that same directory so the manifest always records unambiguous absolute
paths. Only in-memory cases without a backing file (created via `Case.cylinder()` or
`Case.loads()`) resolve relative paths against the current working directory.

## Files from earlier versions {#files-from-earlier-versions}

`nanopnp` opens the cases, physics models, and projects of the current format only. It refuses a case
or physics model made with version 0.9.0 or earlier, and a project made with version 0.10.0-alpha.1
or earlier. It leaves the file unchanged and names the lines to edit. Make a copy first if you still
use the file with the earlier version.

| File | Lines to edit |
|---|---|
| Case, `nanopnp/case/v0.6` or `v0.8` | Set `schema: nanopnp/case/v0.10`. If the file lists `physics.terms`, add *Migration* after *Nernst–Planck*. |
| Case, `nanopnp/case/v0.5` | As above. If the case has a `structure:` section, also set `geometry.density.atoms: as_loaded` to keep the same pore outline. |
| Physics model, `nanopnp/physics-model/v0.6` or `v0.8` | Set `schema: nanopnp/physics-model/v0.10`, and add *Migration* to `physics.terms` as for a case. A model taken from a library may hold a second list under `origin.values.physics.terms`; edit it in the same way. |
| Project, `nanopnp/project/v0.6` or `v0.9` | In `nanopnp-project.yaml`, set `schema: nanopnp/project/v0.10` and delete the `comparisons` line under `library`, and `layout` if the file has it. |

Molecular and continuum model files need no change.

**To bring a project up to date:**

1. Copy the project folder.
2. If `library.comparisons` in `nanopnp-project.yaml` names any comparison, open the project's
   results once in version 0.9.0, for example in **Analysis**. That version moves the comparisons
   into `results.yaml`. The current version does not read the `comparisons/` folder.
3. Edit `nanopnp-project.yaml` as the table says, then open the project.
4. Edit each study and physics model that the project's list of problems names.

Your own library of models is a project folder too, so bring it up to date in the same way. Until you
do, the workbench leaves it out and still offers the project's own and the built-in models.
[The Library suite](workbench/library.md) says where the folder is.

**A finished run** cannot be brought up to date, because its record must match the case that was
solved. Open the run in the version that solved it, or solve its study again. The workbench marks
such a run as out of date once the project's models are edited.

## Electrolyte parameter files

`electrolyte.parameters` selects the versioned YAML parameter file containing fitted electrolyte
properties and correction coefficients. See [Correction data files](../reference/corrections.md)
for details on built-in and custom parameter sets.

<!-- bibliography-refs:start -->
[borukhov1997]: ../reference/bibliography.md#borukhov1997
[willems2020]: ../reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
