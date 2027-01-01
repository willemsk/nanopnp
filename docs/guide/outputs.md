# Outputs and quantities

The `outputs:` list in your case file selects which quantities `nanopnp` extracts and reports. All
scalar outputs are extracted in a single pass from the same converged solution so reported numbers
are always mutually consistent.

| `outputs:` entry | What it reports | Where it is written |
|---|---|---|
| `current` | `current_A`, per-species `currents_A`, and `conductance_S` | `run.json` and stdout |
| `transport_numbers` | `transport_number` (cation fraction of total current) and `currents_A` | `run.json` and stdout |
| `eof_rate` | `eof_m3_s` (electro-osmotic volume flow rate) | `run.json` and stdout |
| `rectification` | Ratio of current magnitudes at opposite biases (`+V` vs `−V`); requires `current` | Sweep `dataset.json` |
| `reversal_potential` | `reversal_potential_V` (zero-current bias found from the converged state), `electrode_offset_V`, and `reversal_search`; requires unequal reservoirs | `run.json` and stdout |
| `reversal_crossing` | Zero-current bias linearly interpolated across sweep bias points; requires unequal reservoirs | Sweep `dataset.json` (`reversal`, `reversal_notes`) |
| `mesh_error` | Convergence order, discretisation error bar, and verdict per quantity; invoked by `nanopnp mesh-error` | Sweep `dataset.json` (`mesh_error`, `mesh_error_notes`; see [Sweeps](sweeps.md#the-mesh-error)) |
| `slope_conductance` | Differential conductance `slope_conductance_S` and step size `slope_step_V` | `run.json` and stdout |
| `analyte_force` | Axial force on an embedded analyte computed by multiple routes | `run.json` and stdout |
| `pore_averages` | Mean concentration of each ion inside the pore (`pore_concentrations_M`), the pore's volume `pore_volume_nm3`, and the volume of the layer beside its wall `pore_wall_layer_nm3` ([below](#pore-averages)) | `run.json` and stdout |
| `pore_charge` | Charge carried by the ions inside the pore (`pore_charge_e`), split into the part beside the wall (`pore_wall_charge_e`) and the rest (`pore_bulk_charge_e`) | `run.json` and stdout |
| `pore_potential` | Potential averaged over each cross-section of the pore (`pore_potential_profile`), its peaks and wells (`pore_potential_peaks`), and the largest of these (`pore_potential_peak_V` at `pore_potential_peak_z_nm`) | `run.json` and stdout |
| `water_conductance` | Electro-osmotic flow rate divided by the applied bias (`water_conductance_m3_Vs`); `null` at zero bias and between [unequal reservoirs](#unequal-reservoirs) | `run.json` and stdout |
| `fields` | 2D spatial solution fields written during the report stage ([below](#exported-fields)) | Report artefact (`file`) |

Because `eof_rate`, `water_conductance`, and `analyte_force` depend on fluid flow, omit them when
`physics.flow: false`.

Every run also records the applied bias, the dual-route current agreement (below), how many times
concentration clamping was triggered, and (when stabilisation is active) the stabilisation
contribution to each species' current.

## Averages inside the pore {#pore-averages}

`pore_averages`, `pore_charge`, and `pore_potential` work on any pore whose mesh names its surface
`wall`, which every mesh that `nanopnp` generates does. The pore is the fluid between the lowest and
the highest point of that surface, and nearer the axis than the surface at each height, so neither
reservoir nor the fluid around the outside of a protein is counted. A mesh without a `wall`
boundary, or with a gap in it, is refused.

- **Volume averages.** Each mean is taken over the pore's three-dimensional volume, so a ring of
  fluid counts in proportion to its radius
  ([specification §6.7](../_generated/model/specification/06-numerics.md#67-quantity-of-interest-extraction)).
- **Wall layer.** The charge beside the wall is the charge within 0.5 nm of it, measured as the exact
  distance to the surface.
- **Potential profile.** The potential is averaged over each of 201 cross-sections, evenly spaced
  between the two ends of the pore, and is relative to the grounded electrode. A peak or a well is
  listed when it stands out by at least 1 % of the profile's range and 1 µV. When the profile has none, as
  in a pore without fixed charge, the two scalars are `null`.

The workbench shows these numbers under names that say what each one measures, for example *ion charge
in pore*, *ion charge near wall* and *ion charge away from wall* for the three charges, and *mean Cl⁻
concentration in pore*. It gives the number of points in the potential profile, whose values are in
`run.json`, and writes *no peak* where the profile has none. Where the water conductance is `null`, it
says whether the bias is zero or the reservoirs are unequal.

None of these is reported by default; add the words you need to `outputs:`. In a sweep, every single
number becomes a column of the dataset.

## Sign convention

Current is referenced to the grounded electrode (`boundary_conditions.ground`, which defaults to
`cis`), with the bias applied to the opposite electrode. Under `ground: cis`, a positive applied
bias drives a positive ionic current, so conductance `I / V` is positive at both positive and
negative biases.

## Dual-route current verification

![Three ways to obtain a current: one cross-section cut, which is not used, a domain indicator, and the reaction flux on the cis boundary](../assets/figures/dual-route-current-light.svg#only-light)
![Three ways to obtain a current: one cross-section cut, which is not used, a domain indicator, and the reaction flux on the cis boundary](../assets/figures/dual-route-current-dark.svg#only-dark)

`nanopnp` evaluates each current two ways and, except at zero bias with equal reservoirs, stops the run if they disagree ([definitions](../_generated/model/specification/06-numerics.md#67-quantity-of-interest-extraction)).
{ .np-caption }

`nanopnp` computes every species' ionic current **two ways**: a domain-indicator functional and a
variational reaction flux ([Hughes et al. (2000)][hughes2000]). Both are the same integral, so
their agreement checks the implementation and the solve. Both must agree species by species within
tolerance before a result is accepted. If they disagree, `nanopnp` aborts with exit code `4` rather
than reporting an untrustworthy current. Both values and their relative discrepancy are stored under
`route_agreement`.

At zero bias between equal reservoirs both routes return round-off, so the check is skipped and
`conductance_S` and `transport_number` are `null`. Under unequal reservoirs a current flows even at
zero bias, so the check applies there (see below).

`nanopnp` intentionally avoids integrating flux across a 1D cross-section cut: on continuous
finite-element spaces, cutline flux integrals converge slowly and depend sensitively on where the
cut is placed (see the
[flux trap note](../_generated/model/knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md)).

### Section currents {#the-current-through-a-section}

To inspect how ionic current is conserved along the pore axis without suffering from cutline flux
errors, `nanopnp` shifts the domain-indicator integration band to each axial section rather than
summing pointwise sampled current density. Every section's total and per-ion current matches the
run's reported current to within the nonlinear solver tolerance. Sections must lie strictly between
the membrane's two faces so they separate the two electrodes—requesting a section at or outside a
membrane face (or in a reservoir) is rejected with the membrane face coordinates.

```python
from nanopnp.api.results import RunData

run = RunData.open("run")
found = run.section_currents()  # nine evenly spaced sections between membrane faces
print(found.span_nm, found.z_nm, found.total_A)
print(found.departure(run.record.quantities))  # largest gap over the largest species current
```

Pass custom axial positions as `section_currents([z1_nm, z2_nm])` (and `store=` for a non-default
store). In a project, call `Project.results.section_currents(run_folder)` or enable *Current* in a
section plot in **Analysis** ([Analysis](workbench/analysis.md#sections-sweeps-and-measured-data)).
Because section currents reload the solved state from the artefact store, re-solve the run first
if its solve artefact has been pruned.

Pass `by_term=True` to see what carries that current. `found.terms_A["Na+"]["Migration"]` then holds
the part that electric migration carries through each section, beside `Diffusion`, `Steric flux`,
`Advection` and `Stabilisation` where the model has them. The parts add up to the ion's current, and
only their sum stays the same from section to section. Read a single part as a mean over the section's
band, which reaches `found.half_nm` to each side.

## Unequal reservoirs

When `electrolyte.trans_concentration_M` is set ([Case files](case-files.md#unequal-reservoirs)),
five output details change to match asymmetric electrophysiology:

- **Chord conductance is `null`.** Simple `I / V_bias` diverges at zero bias and flips sign across
  the reversal potential. Request `slope_conductance` instead to compute the differential
  conductance `G_d`, the central-difference slope of the current between `V_bias ± δ` with
  `δ` = 1 mV
  ([specification §6.7](../_generated/model/specification/06-numerics.md#67-quantity-of-interest-extraction)),
  via two warm-started solves (available for equal reservoirs too).
- **Water conductance is `null`.** The difference in salt moves water even without a voltage, so
  `eof_m3_s` over the bias diverges near zero bias. The flow rate itself is still reported.
- **Transport number works at zero bias** (where genuine junction/electrode current flows), and
  returns `null` very close to the reversal potential (when total current drops below `10⁻³` of the
  summed species currents, where the ratio would amplify solver noise).
- **Dual-route agreement scales by the larger of `|I|` and the largest single-species current**, so
  valid runs near the reversal potential (where opposing ion currents cancel) are checked cleanly.
- **Electrode offset is included in the bias.** Applied bias represents the voltage between Ag/AgCl
  electrodes, so the potential difference between the trans and cis solutions is
  `φ_S,trans − φ_S,cis = V_bias + V_T ln(c_Cl,trans / c_Cl,cis)` for the cis-referenced bias
  `V_bias`
  ([specification §4.2](../_generated/model/specification/04-physics.md#42-governing-equations);
  under `ground: trans`, `bias_V` carries the opposite sign). The logarithmic term is reported as
  `electrode_offset_V`. The reported `reversal_potential_V` is the full cis-referenced
  electrode-to-electrode reversal bias, `E_rev = E_j − V_T ln(c_Cl,trans / c_Cl,cis)`
  ([specification §4.2](../_generated/model/specification/04-physics.md#42-governing-equations)),
  where `E_j` is the junction's zero-current potential. For an uncharged pore, a 1:1 salt whose
  double layer is thin, and the classical model (`pnp` or `pnp-ns`, with constant diffusivities),
  `E_j = −t V_T ln(c_trans / c_cis)` with `t = (D₊⁰ − D₋⁰) / (D₊⁰ + D₋⁰)`, where `D₊⁰` and `D₋⁰`
  are the ions' diffusivities at infinite dilution, so `E_rev = −(1 + t) V_T ln(c_trans / c_cis)`
  ([specification §4.2](../_generated/model/specification/04-physics.md#42-governing-equations)).
  The default `epnp-ns` model varies the diffusivities with concentration, so its reversal potential
  can differ from this limit.
  **Add** `electrode_offset_V` when comparing against literature values that already removed the
  electrode offset. Because concentrations stand in for activities, expect a few millivolts
  difference at molar concentrations (see
  [Planck's limit and the reversal potential](../_generated/model/knowledge/02-electrokinetics-background/plancks-limit-and-the-reversal-potential.md)
  and [Planck (1890)][planck1890]).

**Finding the reversal potential:**

- `reversal_potential` runs a secant search from the converged run (typically 3–10 warm solves, up
  to 20, capped at 25 mV per step, stopping within `rtol · V_T`). Start within ~0.4 V of the
  expected reversal potential; iterates are saved in `reversal_search`, and a search where current
  fails to increase with bias is refused, reporting its iterates.
- `reversal_crossing` performs no extra solves—instead, it linearly interpolates zero crossings of
  `current_A` across sweep bias points and records `reversal` and `reversal_notes` in
  `dataset.json`.

## Exported fields

Export any completed run's 2D spatial fields—along with an exact copy of its `case.yaml`—for
inspection in ParaView, `meshio`, or Python:

```console
$ nanopnp run quickstart.case.yaml --store store --run-dir run
$ nanopnp export run --store store
```

`nanopnp export <run>` writes into `<run>/export` (or `--out <dir>`), reading the solved state from
`--store` (default store if omitted). It prints each written path (`export <path>`) and each
species' wall-current diagnostic (`wall <species> <share>`); pass `--json` for machine-readable
output. From Python, call `RunData.export()`
([Export a run's fields](python.md#export-a-runs-fields)). Adding `fields` to `outputs:` in the
case file writes the same files automatically during the `report` stage.

Each export contains:

- `fields_omega` (whole domain, including solid protein and membrane) and `fields_omega_w` (fluid
  domain only—concentrations and velocities are never padded with misleading zeros inside solid
  walls);
- `case.yaml` (exact copy from the run directory);
- `corrections/` (archived copies of any custom correction files referenced by the case).

Included point and cell fields use SI units with explicit unit suffixes in their names (coordinates
in nm): `phi_V`, `c_<species>_mol_m3`, `u_m_s`, `p_Pa`, `j_<species>_A_m2`, `rho_fixed_C_m3`,
`wall_distance_nm`, plus cell-wise `material_id` and `eps_r`. Vector fields carry `(r, z, 0)`
components for 3D viewers, and pointwise fields are not multiplied by `2π`. Export metadata
(`schema: nanopnp/export/v0.10`) records the model, materials, nondimensionalisation scales, each
field's polynomial order, `logarithmic` flag and `osmotic_Pa_m3_mol` factor, and `wall_current_A`.
The exported pressure `p_Pa` is always the physical pressure. The factor is `R T` where the solver
held the pressure without the ions' osmotic part, and 0 otherwise.

### Interpolation and file formats

- **Second-order elements (default):** Exported as XDMF + HDF5 using 6-node quadratic triangles
  (vertices plus edge midpoints), which represent the solved P2 fields exactly. ParaView and
  `meshio` load them natively.
- **Third-order elements (`P3`):** Exported as VTK Unstructured Grid (`.vtu`) with 10-node cubic
  triangles plus a canonical JSON sidecar (`<stem>.json`, readable via
  `nanopnp.post.export.read_export_metadata`), because XDMF does not support 10-node triangles.
  Exporting into a directory containing the other format removes the stale pair automatically.

In ParaView/VTK, raise *Nonlinear Subdivision Level* to 1 or higher so curved/quadratic fields are
sampled at edge midpoints rather than corners alone. For runs solved in log-concentration mode
(`logarithmic: true`), values agree exactly at all nodes while viewers interpolate `c` rather than
`ln c` between nodes. See
[Exported fields in VTK and ParaView](../_generated/model/knowledge/07-software-stack/exported-fields-in-vtk-and-paraview.md)
for viewer tips.

### Wall-normal current diagnostic {#the-current-into-the-wall}

The exported current density `j_<species>_A_m2` is useful for visualising streamlines, arrows, and
cutlines, but reported scalar currents never read it (see
[Species current density](python.md#a-species-current-density)). Although the physical model
enforces zero flux across the pore wall, discrete flux sampling right next to a highly charged wall
retains a cancellation error between large drift and diffusion terms that shrinks as the wall mesh
is refined.

`nanopnp` quantifies this visual artefact by integrating `2π ∫ |j_i · n| r ds` along the `wall`
boundary as `wall_current_A`, and reports its ratio to the species' total current via
`nanopnp export` and `RunData.wall_current_shares()`. This diagnostic never alters or gates the
reported scalar currents—it simply tells you how well your wall mesh resolves the local flux vector
map. On example 02's charged pore, the Na⁺/Cl⁻ wall-current share drops from 9.5 % / 5.1 % at
`wall_h_nm = 0.35 nm`, to 2.2 % / 1.7 % at `0.1 nm`, to 0.86 % / 0.72 % at `0.05 nm`.

## Figures

With the `plot` extra installed, `nanopnp plot` renders publication-ready figures directly from a
run directory, case file, or sweep directory to PNG, SVG, or PDF (chosen by the `--out` extension):

```console
$ nanopnp plot run solve --out solve.png
$ nanopnp plot quickstart.case.yaml mesh --out mesh.svg --store store
```

For a run directory, `solve` is plotted by default; for a case file, specify the stage name (any
stage except `case` and `report`); for a sweep directory, omit the stage name to plot the collected
dataset. In Python, the same plots are available directly as methods on `RunResult` and
`SweepResult` ([Plotting figures](python.md#draw-its-figures)).

### A project's plot groups

Export any plot group stored in a workbench project's `results.yaml` as a journal-sized figure or
raw data file from the CLI, Python, or **Analysis → Export**:

```console
$ nanopnp project figure my-project potential-map --out potential.pdf --width-mm 85
$ nanopnp project data my-project potential-map --out potential.vtu
```

- **Figures (PDF, SVG, or PNG):** Rendered by Matplotlib on white at 85 mm (single journal column)
  or 175 mm (full page) wide, with PNGs at 300 or 600 dpi (defaulting to the group's saved width
  and DPI). On diverging maps crossing zero, positive values default to blue; pass `--positive red`
  to swap positive and negative colours. Embedded file metadata (`Description` in PNG/SVG,
  `Subject` in PDF) records the `nanopnp` version plus each plotted run's folder and manifest,
  case, and mesh hashes for full traceability.
- **Data (CSV, NPZ, or VTU):** Line, point, section, and global plots export as CSV (a `#` comment
  naming the runs, column header, and sample rows) or NPZ (matching columns plus a JSON `header`
  array). Maps export as NPZ or as VTU on the run's finite-element mesh for ParaView. All values
  use SI units under their stored keys, with positions in nanometres. Two-run difference maps export
  `[z, r]` arrays on non-uniform cells, smaller over the pore (`r_nm`/`z_nm` centres and
  `r_edges_nm`/`z_edges_nm` cell edges for integration).

In Python, call
`project.results.export_figure(group, path, width_mm=None, dpi=None, positive="blue")` and
`project.results.export_data(group, path)`; each returns the written path.

### Measured data

Overlay experimental current–voltage datasets onto simulated sweeps using
`Project.results.add_dataset()`, which parses comma-, semicolon-, or tab-delimited files (skipping
`#` comment lines), converts columns to SI units, and copies the file into `inputs/`:

```python
from nanopnp import Project
from nanopnp.io.results import Column, ErrorColumn

project = Project.open("my-project")
entry = project.results.add_dataset(
    "measured.csv",
    x=Column(column="bias", key="bias_V", unit="mV"),
    y=Column(column="current", key="current_A", unit="pA"),
    error=ErrorColumn(column="sd", unit="pA"),
)
measured = project.results.dataset(entry)  # x, y, and error in SI
```

Missing or repeated columns, non-numeric cells, and incompatible units are rejected with a
diagnostic naming the offending column without modifying the project. A row with a value past the
header's last named column is rejected too, naming its line, so write decimals with a point.
Experimental biases must match the run's [sign convention](#sign-convention). Once a global plot
group references the dataset,
`project.results.residuals(group)` computes simulation-minus-measurement residuals (linearly
interpolated between solved sweep points) and returns RMSE, MAE, maximum residual, and—when error
bars are present—χ². Measured points outside the simulated bias range are counted as excluded
rather than extrapolated.

<!-- bibliography-refs:start -->
[hughes2000]: ../reference/bibliography.md#hughes2000
[planck1890]: ../reference/bibliography.md#planck1890
<!-- bibliography-refs:end -->
