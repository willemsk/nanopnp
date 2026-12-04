# Outputs and quantities

`outputs:` in the case selects what a run reports. The extraction is one calculation (NUM-27), so
quantities reported together always come from the same solution by the same route.

| `outputs:` entry | Reports | Where |
|---|---|---|
| `current` | `current_A`, per-species `currents_A`, `conductance_S` | `run.json`, and printed |
| `transport_numbers` | `transport_number`, the cation fraction of the current, and `currents_A` | as above |
| `eof_rate` | `eof_m3_s`, the electro-osmotic volume flow rate | as above |
| `rectification` | the ratio of the current magnitudes at opposite biases. Needs `current` | a sweep's `dataset.json` (below) |
| `reversal_potential` | `reversal_potential_V`, the bias at which no current flows, searched from the run's converged state; `electrode_offset_V`; `reversal_search`. Needs differing reservoirs | `run.json`, and printed |
| `reversal_crossing` | the same bias, read from a sweep's members by linear interpolation. Needs differing reservoirs | a sweep's `dataset.json` as `reversal`, with `reversal_notes` (below) |
| `mesh_error` | each number the run reports, with the order at which it converges on finer meshes, an error bar and a verdict. `nanopnp mesh-error` asks for it | a sweep's `dataset.json` as `mesh_error`, with `mesh_error_notes` ([Sweeps](sweeps.md#the-mesh-error)) |
| `slope_conductance` | `slope_conductance_S`, the slope of current against bias, and `slope_step_V`; any run that solves transport | `run.json`, and printed |
| `analyte_force` | the axial force on an embedded analyte, by more than one route (§6.7) | as above |
| `fields` | the solution fields, as `nanopnp export` writes them (IF-07; [below](#exported-fields)) | the report artefact, listed under `file` |

Every run also records the bias and the route agreement (below). It records how many times the
concentration clamp of PHY-13 was active, and, where a stabilisation mode is on, that mode's own
contribution to each current. These are the context that makes the quantities readable.

## Sign convention

The current is referenced to the grounded electrode: `boundary_conditions.ground`, `cis` by
default, with the bias applied to the other one. With `ground: cis`, a positive bias drives a
positive current, and the conductance `I / V` is positive at either sign of the bias (NUM-24).

## Two routes to the current

The ionic current is extracted twice, by the domain-indicator form (NUM-24) and by the variational
reaction flux (NUM-25), and the two must agree to a declared tolerance, species by species (NUM-26,
QR-04). If they do not, one of them is wrong and there is no telling which from the numbers, so no
current is reported and the run exits with code `4`. Each run records the pair and their relative
difference under `route_agreement`. The agreement is relative, so a run at exactly zero bias, where
the current is zero and both routes return round-off, fails it. Use a small nonzero bias instead. Where the
reservoirs differ the current at zero bias is not zero, and the check runs there too (below).

The current is never taken from a cross-section integral of the flux: on a continuous finite-element
space that route converges more slowly and depends on where the cut is placed
(`knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md`).

## Unequal reservoirs

With `electrolyte.trans_concentration_M` set ([Case files](case-files.md#unequal-reservoirs)) the quantities
change in four ways.

- **The chord conductance is `null`.** `I / V_bias` is meaningless where the current does not vanish at zero bias:
  it diverges there and changes sign at the reversal potential. `slope_conductance` is the replacement,
  `G_d = (I(V + δ) − I(V − δ)) / (2δ)` at the run's cis-referenced bias with `δ` = 1 mV, from two warm solves. It
  is the same under either ground, and a run with equal reservoirs may ask for it too.
- **The transport number is reported at zero bias**, where the current is the junction's and the electrodes', not
  round-off. It is `null` where the total is at most 10⁻³ of the summed species currents, as near the reversal
  potential, where it would be a ratio over the solve's error in a vanishing total.
- **The route check is relative to the larger of `|I|` and the largest species current.** At the reversal
  potential the total vanishes while each species still carries a current, so a check against the total would
  fail a right solution. The route agreement names the scale it used.
- **The electrodes' term is in the bias.** The bias is applied between Ag/AgCl electrodes (PHY-09), so
  `electrode_offset_V`, `V_T ln(c_trans/c_cis)`, is part of the potential difference between the solutions. The
  reversal potential the run reports is a bias between the electrodes: for an uncharged pore it is
  `−(1 + t) V_T ln(c_trans/c_cis)`, the junction's `−t V_T ln(c_trans/c_cis)` and the electrodes' term. A measured
  reversal potential from which that term was subtracted is compared with the junction's share alone; one read off
  between real electrodes is compared with `reversal_potential_V`. Concentrations stand for activities, so at molar
  salt the term is a few millivolts off. The measured agreement with the closed form is in [Planck's limit and the
  reversal potential](../_generated/model/knowledge/02-electrokinetics-background/plancks-limit-and-the-reversal-potential.md).

`reversal_potential` solves from the run's converged state by a secant search over the bias, which takes three to
ten further solves from a bias within a few tens of millivolts of the reversal potential, at most 20, and stops within
`rtol · V_T`. Its steps are capped at 25 mV, so a run whose bias is more than about 0.4 V from the reversal
potential is refused when the 20 solves run out: start it nearer; `reversal_search` holds the iterates, the number of
solves and the tolerance. A search whose current does not rise with the bias is refused, naming its iterates.
`reversal_crossing` solves nothing more: on each line of sweep members that differ only in `bias_V`, it
interpolates linearly each sign change of `current_A` between adjacent biases, and writes `reversal` and
`reversal_notes` into the sweep's `dataset.json`, a note where a line has no crossing. It is refused on one run, as
`rectification` is, on a sweep with no line of two biases, and on a sweep whose case asks for no `current`. Each is refused beside equal reservoirs.

## Exported fields

A finished run's fields are exported by one command, in formats other programs open, with the case
file the run was made from (FR-28):

```console
$ nanopnp run quickstart.case.yaml --store store --run-dir run
$ nanopnp export run --store store
```

`nanopnp export RUN` writes into `RUN/export`, or into `--out DIR`. It restores the run's solve from
the store, so `--store` names the store the run used where that is not the default one; a run whose
store holds no solve is refused, naming the stages the run's record reached and the store. It prints
one line `export <path>` for each file written, and one line `wall <species> <share>` for each
species ([below](#the-current-into-the-wall)); `--json` gives the same as one document.
`RunData.export()` does the same from Python ([The Python interface](python.md#export-a-runs-fields)).
With `fields` among a case's `outputs`, the report stage writes the same field files into its
artefact as the run is made.

The export holds:

- `fields_omega` over the whole domain and `fields_omega_w` over the fluid alone. A concentration of
  zero inside a wall would look like a converged depletion, so fluid fields are never padded over a
  solid.
- `case.yaml`, the run folder's case file, byte for byte.

Each field file holds every field of the run's fields file, `fields.npz`, sampled as that file
samples them: `phi_V`, `c_<species>_mol_m3`, `u_m_s`, `p_Pa` and each species' current density
`j_<species>_A_m2`. It holds four fields more, which the fields file does not: the fixed charge
density `rho_fixed_C_m3`, `wall_distance_nm`, and on the cells `material_id` and `eps_r`. Values are
SI, with each unit in the attribute's name, and coordinates are in nm. A vector has its `r` and `z`
components and a zero third, as a viewer expects. The azimuthal `2π` is not applied, because exported
fields are pointwise (the IF-07 NOTE). The file's attributes name its schema,
`nanopnp/export/v0.8`, the model, the materials, the §6.3 scales that recover the solver's
dimensionless state, and two more:

- `fields`, for each field sampled from the solve, its element `order` and whether it is
  `logarithmic`, the run having solved for `ln c` (NUM-02);
- `wall_current_A`, each species' current into the wall ([below](#the-current-into-the-wall)).

### How a field is read between its points

A run with second-order elements, the default, writes XDMF with HDF5 heavy data on six-node
triangles, the mesh's vertices and its edges' midpoints. Six values determine a quadratic on a
straight-sided triangle, and a first-order field's midpoint value is the mean of its ends, so the
file holds each field exactly as it was solved. ParaView and meshio read it; VTK, on which ParaView
is built, reads each cell as a quadratic triangle and interpolates the quadratic inside it.

A run with third-order elements, `numerics.elements: {phi: P3, c: P3}`, writes `<stem>.vtu` instead,
VTK's own format, of cubic triangles with ten nodes a cell, and the attributes in `<stem>.json`, since
XDMF names no ten-node triangle. It too holds each field as solved. The `.json` is canonical JSON, each
float written exactly as `{"__f__": <hex>}`; `nanopnp.post.export.read_export_metadata` reads it, as it
reads an `.h5` file's attributes, into an `ExportMetadata`. An export into a folder that holds the other
format's pair under the same name removes that pair, so the folder holds one export.

A viewer draws a curved cell as flat triangles: VTK's *nonlinear subdivision level* splits a
quadratic cell into four at level 1 and a cubic into nine, while level 0 draws the corners alone, so a
map at level 0 misses what the midpoints hold. A field marked `logarithmic` was solved as `ln c`:
between its nodes a viewer interpolates `c`, not the solver's `ln c`; at the nodes the two agree.
What VTK and ParaView read of an exported field is in [Exported fields in VTK and
ParaView](../_generated/model/knowledge/07-software-stack/exported-fields-in-vtk-and-paraview.md).

### The current into the wall

Each species' current density `j_<species>_A_m2` is the solver's flux, for a map, an arrow and a cut;
no reported current reads it ([The Python interface](python.md#a-species-current-density)). Near a
wall it is only as accurate as the wall's mesh: the model lets no ion through the pore's wall, but the
sampled density at a charged wall keeps a remainder of two large terms that cancel. Each run
measures that remainder. Sampling a run's fields integrates each species' current density into the
boundary `wall`, `2π ∫ |j_i · n| r ds`, a current that is zero in the model, and records it as
`wall_current_A`, in amperes, in the fields file and the export; a mesh that names no `wall` records
none. `nanopnp export` and `RunData.wall_current_shares()` give it over the species' recorded
current; the method reads the fields file, or with `export=` an export's folder.

The share gates nothing and moves no reported number. It says how far to trust the map near the
wall: on example 02's charged pore under ePNP-NS it is 9.5% for sodium and 5.1% for chloride at the
shipped wall size of 0.35 nm, 2.2% and 1.7% at 0.1 nm, and 0.86% and 0.72% at 0.05 nm. A finer wall
mesh, `numerics.mesh.wall_h_nm`, makes it smaller; a supplied mesh has only this measurement to say
how fine its wall is.

## Figures

`nanopnp plot` draws the figure of a stage to a PNG, SVG or PDF file; the suffix of `--out` names the
format. It needs the `plot` extra.

```console
$ nanopnp plot run solve --out solve.png
$ nanopnp plot quickstart.case.yaml mesh --out mesh.svg --store store
```

The first argument is a run directory, a case file or a sweep directory. A run draws its solve by
default; a case file needs the stage named, and its upstream stages are served from the store or
computed. A sweep directory draws its collected dataset and takes no stage. Every stage has a figure
except `case` and `report`; `nanopnp stage --list` lists the stages. In Python the same figures are
methods of the result ([The Python interface](python.md#draw-its-figures)).
