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
| `slope_conductance` | `slope_conductance_S`, the slope of current against bias, and `slope_step_V`; any run that solves transport | `run.json`, and printed |
| `analyte_force` | the axial force on an embedded analyte, by more than one route (§6.7) | as above |
| `fields` | the solution fields as XDMF with HDF5 heavy data (IF-07) | the report artefact, listed under `file` |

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

With `fields` among the outputs, the report stage writes two XDMF files with HDF5 heavy data:
`fields_omega` over the whole domain and `fields_omega_w` over the fluid alone. A concentration of
zero inside a wall would look like a converged depletion, so fluid fields are never padded over a
solid. Values are SI, at the P2 node set, with each unit in the attribute's name: `phi_V`,
`c_<species>_mol_m3`, `u_m_s`, `p_Pa`, and `wall_distance_nm`. Coordinates are in nm. The
azimuthal `2π` is not applied, because exported fields are pointwise (the IF-07 NOTE). ParaView and
meshio read them; [example 04](../_generated/examples/04-python-api.md) does so from Python.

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
