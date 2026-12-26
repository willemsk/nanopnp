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
| `fields` | 2D spatial solution fields written during the report stage ([below](#exported-fields)) | Report artefact (`file`) |

`eof_rate` and `analyte_force` need the flow, so a case with `physics.flow: false` must leave them
out of `outputs:`.

Every run also records the applied bias, the dual-route current agreement (below), how many times
concentration clamping was triggered, and (when stabilisation is active) the stabilisation
contribution to each species' current.

## Sign convention

Current is referenced to the grounded electrode (`boundary_conditions.ground`, which defaults to
`cis`), with the bias applied to the opposite electrode. Under `ground: cis`, a positive applied
bias drives a positive ionic current, so conductance `I / V` is positive at both positive and
negative biases.

## Dual-route current verification

`nanopnp` extracts every species' ionic current through **two independent finite-element routes**:
a domain-indicator functional and a variational reaction flux
([Hughes et al. (2000)][hughes2000]). Both routes must agree species by
species within tolerance before a result is accepted. If they disagree, `nanopnp` aborts with exit
code `4` rather than reporting an untrustworthy current. Both values and their relative discrepancy
are stored under `route_agreement`.

Because this check is relative, an exactly zero bias on symmetric reservoirs (where true current is
zero and both routes return floating-point noise) will fail—use a small nonzero bias instead. Under
unequal reservoirs, a nonzero diffusion/electrode current flows even at zero bias, so `bias_V: 0`
works cleanly there (see below).

`nanopnp` intentionally avoids integrating flux across a 1D cross-section cut: on continuous
finite-element spaces, cutline flux integrals converge slowly and depend sensitively on where the
cut is placed (see the
[flux trap note](../_generated/model/knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md)).

### The current through a section {#the-current-through-a-section}

To see the current pass through the pore section by section, `nanopnp` moves the domain-indicator
route's band to each section rather than summing the sampled current density across it. Each
section's current then equals the run's reported current to within the nonlinear solver's
tolerance, total and ion by ion. This works only where a section separates the two electrodes,
strictly between the membrane's two faces; a section at or beyond a face is refused, naming the
faces' positions, and no current is offered through a section of a reservoir.

```python
from nanopnp.api.results import RunData

run = RunData.open("run")
found = run.section_currents()  # nine sections evenly between the faces
print(found.span_nm, found.z_nm, found.total_A)
print(found.departure(run.record.quantities))  # largest gap over the largest ion current
```

Pass your own heights as `section_currents([z1_nm, z2_nm])`, and `store=` if the run used a
non-default store. A workbench project offers the same through
`Project.results.section_currents(run_folder)`, and Analysis draws it in a section plot
([The workbench](workbench.md#analysis)). The solved state is restored from the store, so a run
whose solve has been cleaned from the store has no section currents until it is solved again.

## Unequal reservoirs

When `electrolyte.trans_concentration_M` is set ([Case files](case-files.md#unequal-reservoirs)),
four output details change to match asymmetric electrophysiology:

- **Chord conductance is `null`.** Simple `I / V_bias` diverges at zero bias and flips sign across
  the reversal potential. Request `slope_conductance` instead to compute the differential
  conductance `G_d`, the central-difference slope of the current between `V_bias ± δ` with
  `δ` = 1 mV
  ([specification §6.7](../_generated/model/specification/06-numerics.md#67-quantity-of-interest-extraction)),
  via two warm-started solves (available for equal reservoirs too).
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
- `corrections/` (the run's own copies of any custom correction files the case names).

Included point and cell fields use SI units with explicit unit suffixes in their names (coordinates
in nm): `phi_V`, `c_<species>_mol_m3`, `u_m_s`, `p_Pa`, `j_<species>_A_m2`, `rho_fixed_C_m3`,
`wall_distance_nm`, plus cell-wise `material_id` and `eps_r`. Vector fields carry `(r, z, 0)`
components for 3D viewers, and pointwise fields are not multiplied by `2π`. Export metadata
(`schema: nanopnp/export/v0.8`) records the model, materials, nondimensionalisation scales, each
field's polynomial order and `logarithmic` flag, and `wall_current_A`.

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
cutlines, but remember that reported scalar currents never read it (see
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

A workbench project's plot groups, kept in its `results.yaml`, are saved as figures sized for a
journal and as data files, from the command line, from Python, or from *Export* in Analysis:

```console
$ nanopnp project figure my-project potential-map --out potential.pdf --width-mm 85
$ nanopnp project data my-project potential-map --out potential.vtu
```

- **Figures:** the suffix of `--out` chooses PDF, SVG, or PNG. Each figure is drawn by Matplotlib on
  white, 85 mm (one journal column) or 175 mm (a full page) wide, a PNG at 300 or 600 dpi, and the
  width and resolution default to those saved with the group. On a map that crosses zero, a positive
  value is blue; `--positive red` swaps the two colours. The file's metadata (`Description` in
  a PNG or SVG, `Subject` in a PDF) names the `nanopnp` version and, for each run drawn, its folder
  and its manifest, case and mesh hashes, so the figure leads back to the runs that made it.
- **Data:** a line, point, section or global plot is written as CSV (a `#` line naming the runs,
  then a header and one row per sample) or as NPZ (the same columns and a `header` array of JSON); a
  map is written as NPZ, or as VTU on its run's own nodes and cells for ParaView. Values are in SI
  under their stored keys, and positions in nm. The data of two runs' difference are arrays `[z, r]`
  on cells that are small over the pore and larger in the reservoirs: `r_nm` and `z_nm` hold the
  cells' centres, and `r_edges_nm` and `z_edges_nm` their edges, which give each cell's own size for
  an integral.

From Python, call
`project.results.export_figure(group, path, width_mm=None, dpi=None, positive="blue")` and
`project.results.export_data(group, path)`; each returns the path written.

### Measured data

A measured current–voltage file can be laid over a sweep in a project's plot against the bias.
`Project.results.add_dataset` reads a CSV (comma, semicolon, or tab delimited; lines starting with
`#` are skipped) by its column headers, converts each column into SI units, and copies the file into
the project's `inputs/` folder:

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
measured = project.results.dataset(entry)  # x, y and error in SI
```

A missing column, a cell that is not a number, and a unit of the wrong kind are each rejected,
naming the column, and a rejected file leaves nothing in the project. The bias must follow the
run's [sign convention](#sign-convention). Once a global plot group lists the entry under its
`data`, `project.results.residuals(group)` gives, for each measured file and each line of a sweep,
the simulation less the measurement at each measured bias (read on straight lines between the
solved points), with its RMSE, MAE, largest residual and, where the file has error bars, χ². A
measured point outside the solved biases is counted as left out rather than extrapolated.

<!-- bibliography-refs:start -->
[hughes2000]: ../reference/bibliography.md#hughes2000
[planck1890]: ../reference/bibliography.md#planck1890
<!-- bibliography-refs:end -->
