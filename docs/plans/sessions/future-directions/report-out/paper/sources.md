# The sources of the report

**Status:** beside [report.md](report.md), for its reader who wants to verify a number or an equation.

[The old source list](https://github.com/willemsk/nanopnp-spikes/blob/main/reports/2026-12-fd-future-directions/record/sources.md) traces every number of the old report, and it holds for those
numbers here too. This list gives what it does not hold: the equations, the parameters and the new
numbers, chapter by chapter. A path without a folder is relative to the spike's own folder under
`spikes/` in [willemsk/nanopnp-spikes](https://github.com/willemsk/nanopnp-spikes), as Table E.3 of
the report names it. `SPECIFICATION.md`, `src/`, `data/` and `knowledge/` are read on this branch at
`b35df683`. *Derived* marks what was computed for this report, with its arithmetic, or derived for it
from a recorded equation.

## Common ground

| Statement | Source |
|---|---|
| Eq. (G.1) | `PHY-03` |
| Eq. (G.2) | `PHY-04`, with `PHY-14`'s molar mobility, so that the tabulated mobility is $F\mu_i$ |
| Eq. (G.3); 0.5 and 0.311 nm | `PHY-05`; `physics/nernst_planck.py`, `steric_flux` |
| Eqs. (G.4) and (G.5) | `PHY-07`, `PHY-08` and `NUM-04` with their NOTEs: the validated default assembles `ϱ ∇·u = 0` |
| 2.3 × 10⁻⁴; less than 5 × 10⁻⁶ | `NUM-04`'s NOTE on the density continuity: 2.25 × 10⁻⁴ for the flow and at most 4.13 × 10⁻⁶ for the others |
| Eqs. (G.6) and (G.7); Tables C.G1 and C.G2 | `PHY-01`, `PHY-10` to `PHY-12`; `data/corrections/willems2020_nacl.yaml` |
| Permittivity of 77.0 and 67.0; ratios 1.17, 1.47, 1.11 and 1.22 | *Derived* from Table C.G2 at 0.1 and 1 M: $f^c_D/f^c_\mu$ is 0.9615/0.8200 and 0.9217/0.6278 for Na⁺, 0.9584/0.8601 and 0.8712/0.7133 for Cl⁻ |
| 6% and 99% within 0.75 nm; 2.6 times and 1% at 1.5 nm | `PHY-12`: $f^w_D(0)$ = 0.06, $f^w_D$(0.75 nm) = 0.99, $\eta^0/\eta^w(0)$ = 0.379. *Derived* from the fit in Table C.G1: $\eta^w/\eta^0$ is 1.0125 at 1.45 nm and falls to 1.01 at 1.52 nm |
| Table G.1; Eqs. (G.8) and (G.9) | `PHY-09` with its NOTEs on the wall charge and on unequal reservoirs; the edges' names in `geometry/pore.py` |
| −49 mV | *Derived*: 25.693 mV × ln 0.15; Spike 5a's brief gives "about −49 mV" |
| Eq. (G.10); the sign; 0.1% | `NUM-23` to `NUM-27`; `ROUTE_AGREEMENT_TOLERANCE` in `post/qoi.py` |
| Eq. (G.11); the elements | `NUM-01`, `NUM-04` |
| Newton's method; Table C.G3 | `NUM-16`, `NUM-17`; `numerics/newton.py`; `NUM-34` for the smallest distance |
| The ladder | `NUM-18`; Spike 5a, `brief.md`, *How C is built* |
| Eq. (G.12); 0.2 and 3 nm | `PHY-02`, `NUM-31`; `physics/distance.py` |
| The base pore | Spike 5a, `cases/k1.case.yaml` |
| One charge per 3.2 nm² | *Derived*: 1.602 × 10⁻¹⁹ C / 0.05 C m⁻² |
| Eq. (G.13); 0.96 and 0.30 nm | `NUM-09`; *derived* at 78.15 and 298.15 K |
| About 0.5 M | *Derived*: $2\sigma_s/(RF)$ = 0.52 M for a radius of 2 nm, which neglects the ends |
| Table G.2 | Spike 5a, `results/shift.csv`, model A at +50 mV |
| 2,890 triangles; 0.05 nm; a fifth of the Debye length | Spike 5a, `results/runs.csv`; `NUM-30`; `mesh/sizing.py` |

## Spike 5a

| Statement | Source |
|---|---|
| 3.8-fold and 7.4-fold | `first-principles-electrolyte-models.md`, *Where v1 stands*, point 3 |
| Eq. (5a.1) | The same note, *The structure*, for a permittivity that does not depend on the field. The explicit $f_\mathrm{st}$ is *derived*: its derivative is `PHY-05`'s flux, and its potential is the one in Spike 5a's `brief.md`, *The cases, the meshes and the measures* |
| Eqs. (5a.2) to (5a.4) | Spike 5a, `brief.md`, *The models compared*; `extension/nanopnp_spike5a.py` |
| Eq. (5a.5) | The note, *Rest at equilibrium*. The algebra and the explicit $\Pi$ are *derived*, Appendix B.5a |
| Eq. (5a.6) | *Derived*, Appendix B.5a. No record holds it. The note states only that the velocity vanishes where the potentials are uniform |
| Eq. (5a.7); 0.15 nm | Spike 5a, `brief.md`, case K2; `scripts/lab.py`, `write_solid_fraction` |
| Table 5a.1 | Spike 5a, `report.md`, *How the models were built*; `brief.md`, *The models compared* |
| 10⁻⁹ and 10⁻¹⁴ | Spike 5a, `report.md`, *The checks* |
| Table 5a.2 | Spike 5a, `brief.md`, *The cases*; the triangles from `results/runs.csv` and `results/after-check.csv` |
| Eq. (5a.8) | Spike 5a, `brief.md`, *The spread*; `scripts/lab.py`, `rest_measures` |
| The criteria | Spike 5a, `brief.md`, *Marks, on the prototype C* |
| Table 5a.3; 0.0005; 0.0097 | Spike 5a, `results/runs.csv`, `level4` and `level1` |
| 0.84 to 1.08; 10.8 to 26 times; 0.4% of $Q_\Pi$ | Spike 5a, `report.md`, *The marks* and *The registered expectations* |
| 3 × 10⁻⁵ | Spike 5a, `results/marks.csv`, L1: 7 × 10⁻⁶, 2 × 10⁻⁵ and 2.4 × 10⁻⁵ |
| Table 5a.4; 15 to 33% | Spike 5a, `results/shift.csv` |
| The likely reason for the weaker flow | An interpretation written for this report. No record holds it |
| 16% and 29% | The note, *Step 3*, a review estimate |
| 6 iterations; 0.01%; 0.0001; 19%; 200 times | Spike 5a, `report.md`, *K4*; `results/k4.csv` |
| 3.2 to 6.3 times; about 7 times | Spike 5a, `report.md`, *The cost of the solve* |
| 1.55 and 1.34 at 1 M | Spike 5a, `results/marks.csv`; `report.md`, *After the independent check*, point 1 |
| The unbalanced force falls on the smoothed wall | Spike 5a, `results/after-check-source.csv`: 0.71 to 0.27 at 0.1 M and 2.28 to 0.86 at 1 M |
| 98.5% and 15% (Figure 5a-b) | Spike 5a, `results/after-check-source.csv`, `level4` at 0.1 M: 0.985 on the base pore and 0.150 with the blended wall |
| 7%, 13 to 19% within 0.5 nm | Spike 5a, `report.md`, *C's potentials are constant at rest* |
| "Almost half"; 2 to 8% | Spike 5a, `report.md`, *After the independent check*, point 4 |
| 10⁻⁹, 10⁻⁶ and 0.2 | Spike 5a, `check.md`, *What was checked* |
| Current densities at zero bias; 0.04% | Spike 5a, `report.md`, *C's potentials are constant at rest*: 4 × 10⁻⁴ |
| 0.61, 0.82 and 1.19 | Spike 5a, `check.md`, *The spike's own answer* |

## Spike 1

| Statement | Source |
|---|---|
| Three to fifteen, and 20 to 200 or more parameters; the two levels | `reverse-design-tier-b.md`, *Two-level hybrid architecture* |
| Eqs. (1.1) to (1.3) | Spike 1, `brief.md`, *What is differentiated*, 1, for the last line; the rest is the standard derivation (Giles and Pierce) |
| The meaning of the adjoint state | *Derived* from Eq. (1.3) |
| Eq. (1.4) | The same, 2; `shape.py` |
| Eq. (1.5) | *Derived*, Appendix B.1. The spike took the derivative of every term from `DiffShape` and holds no written-out expression |
| Eq. (1.6) and $\mathbf P$ | The same, 3; `chain.py` |
| Eq. (1.7) | The same, 4 |
| Eq. (1.8) | The same, *The tests* |
| Eq. (1.9) | `shape.py`, `Extension`, `STIFFNESS_POWER`; `report.md`, *Choices the brief left open* |
| 1 nm behind the wall | *Derived*: 3.0 nm less the radius |
| 154.5, −159.1 and 1,024 pA | `results/marks-taylor-<state>-s1.json`, `base` |
| 1.84, 1.43, 0.67, 0.39, 29% and 0.2% | *Derived* from the gradients and the bases |
| 1.66 and −0.66 | *Derived*: $L/(\pi R^2)$ in series with $1/(2R)$, for $R=2$ and $L=6$ nm |
| The shape derivative's 0.425 and 0.878 s | *Derived*: the sum of its two rows in `report.md`, *The cost* |
| A further quantity costs about half of the first | *Derived* from the same table: transposed solve, shape derivative and chain |
| Everything else | Spike 1, `report.md` and `check.md`, under the headings that the old `sources.md` lists |

## Spikes 2 and 2b

| Statement | Source |
|---|---|
| Eq. (2.1) | Spike 2, `brief.md`, *The models compared*, V1 and V2; `rom.py`, `solve_profile` |
| Eqs. (2.2) and (2.3) | The same, `lumen`; Spike 2b, `brief.md`, *The models* |
| $1/(2\pi R\kappa)$ for hemispherical shells | *Derived* |
| Eqs. (2.4) and (2.5) | Spike 2, `brief.md`, V0 and V1; `rom.py`, `maxwell_hall` and `evaluate` |
| Eq. (2.6) | Spike 2b, `brief.md`, *W1* |
| Eqs. (2.7) and (2.8) | The same, *W2*. The picture of the shells is *derived*, Appendix B.2 |
| Eq. (2.9) | Spike 2b, `brief.md`, *The models* |
| Eq. (2.10) | The same, *The reservoir's correction* |
| $2\lvert\sigma\rvert/(FR)$ and the meaning of the index | *Derived* |
| 2.55 | Spike 2, `report.md`, *The cause was misnamed* |
| 60 to 630 nm | *Derived* from Spike 2, `brief.md` (20 to 211 nm) and `report.md`, *The pilot* (tripled) |
| 91% and 98% within 20% | Spike 2b, `report.md`, *The errors in value* (9% and 2% outside) |
| 0.35 to 0.9 of the resistance | Spike 2b, `results/series.md`, W1 at −0.1 C/m² |
| 0.63% | Spike 2b, `report.md`, *The classes with every cell scored*: 0.627% |
| 0.56 and 0.74 at 0.6 M and 4 nm | Spike 2b, `check.md`, finding 1 and *What a plan should carry* |
| 1.5 to 12% | Spike 2b, `brief.md`, *W2* |
| 0.028% and 0.125% | Spike 2, `report.md`, *The cause was misnamed* |
| 12% for the single series in the first study | The same, *One series for the total current*: 0.112 in the logarithm |
| 0.22, 0.09, 0.22 and 0.19 nS (Figure 2-b) | The 2D value from Spike 2, `results/reference.csv`, 2.213 × 10⁻¹⁰ S, and that of the original term from `results/rom.csv`, `V3_G_S`, 9.03 × 10⁻¹¹ S, at 0.01 M, 1 nm, 6 nm and −0.1 C/m². The other two are *derived* from Eqs. (2.6) and (2.8) when the figure was drawn |
| Everything else | The reports, checks and `results/` of the two spikes, under the headings that the old `sources.md` lists |

## Spike 3

| Statement | Source |
|---|---|
| Eq. (3.1) | `NUM-28`; `PHY-08`; Landau, Lifshitz and Pitaevskii for the electric stress |
| Eq. (3.2) | Spike 3, `brief.md`, *The routes compared*, O1 |
| Eq. (3.3) | The same, *The mobility*; `open_pore_routes.py`, `henry_function` |
| Eq. (3.4) | The same, O2; the derivation is *derived*, Appendix B.3 |
| Eqs. (3.5) and (3.6) | The same, *The measures* and *The current's routes*; `report.md`, *Choices the brief leaves open*, for the blockade |
| The derivation of the factor 3/2 | *Derived*, Appendix B.3 |
| 7.5 nm, 3.5 nm | *Derived* from ±14, ±10 and ±6.5 nm |
| The direction of the two forces | *Derived* from the signs in `results/reference.csv` and `results/routes.csv` |
| 2.7 | `multiscale-bd-md-qc.md`, *BD-1* |
| Four times $RT/F$ | *Derived* from −100.4 mV and 25.7 mV |
| The report and pages of Haberman and Sayre | Spike 3, `report.md`, *The checks* |
| Why the drift estimate is too large for large spheres | An interpretation written for this report, from `results/routes.csv` and `reference.csv`: at the centre, a ratio of 0.7, −4 $e$ and +50 mV the drift estimate gives −1.263 pN, the second calculation −0.608 pN and the explicit solve −0.836 pN |
| Everything else | Spike 3, `report.md`, `check.md` and `results/`, under the headings that the old `sources.md` lists |

## Spike 4

| Statement | Source |
|---|---|
| Eq. (4.1) | Spike 4, `brief.md`, *The measures*; `scripts/analyse.py`, `box_term`; Yeh and Hummer (2004) |
| 0.20 × 10⁻⁹ m²/s; 15% | `results/analysis/bulk-M.json`, `box correction`, 1.97 × 10⁻¹⁰; *derived*, 0.197/1.316 |
| Eqs. (4.2) and (4.3); the left-hand side of Eq. (4.4) | `brief.md`, *The measures*; `scripts/analyse.py`, `onsager_rules`. The derivations are *derived*, Appendix B.4 |
| The right-hand side of Eq. (4.4) | *Derived*, Appendix B.4; 0.0968 from the three coefficients in `bulk-M.json`, as stored there |
| Eq. (4.5) | `brief.md`, *The measures*; `scripts/analyse.py`, `permittivity` and `stress` |
| Eq. (4.6); 0.77 and 1.35 | `brief.md`, *The cost model*; the $\chi^2$ quantiles are *derived* |
| 1.78 and 0.75 | *Derived* as $1/\sqrt{1.78}$; the argument is that of Leontyev and Stuchebrukhov (2011), cited by `multiscale-bd-md-qc.md`, MD-2 |
| Eq. (4.7) | `brief.md`, *The wall*; `scripts/analyse.py`, `wall`. That the share is 1 at mid-slit: `results/analysis/wall-profiles.csv` |
| 20 to 200 ns; Modes A and B; the warning about walls | `multiscale-bd-md-qc.md`, MD-2 |
| The force fields, Table C.4a | `forcefields/madrid-transport-tip4p2005.xml`; `results/jobs/check.check.json`; `amber14/opc.xml` of OpenMM 8.6.1 for the geometry of OPC. O–M is *derived* from the weight of the virtual site |
| 2.31 and 2.48 D | *Derived* as $2q_\mathrm H(d_\mathrm{OH}\cos(\theta/2)-d_\mathrm{OM})$ |
| Boxes and protocol, Tables C.4b and C.4c | `brief.md`, *The models and the protocol*, *The systems*; `choices.md`; `runtime/md.py`; `results/jobs/equil-*.json` for the edges, the water in the slit and its density |
| 0.07 and 0.6 ns | `brief.md`, *The measures* |
| 18 minutes | `ruling-2.md`, *Stage 0's outcome* |
| 0.163 and 0.063 anions; 23% and 11% | `report.md`, *Calibration* |
| Table C.4e | `results/analysis/bulk-M.json` and `bulk-O.json`, `estimates` |
| 39, 15 and 11% | `choices.md`, *The runs* |
| 4.4 and 5.3 waters; 0.29 and 0.355 nm (Figure 4-b) | *Derived* from `rdf` in `results/series/b1-M-*.npz`: the counts up to the first minimum, over 100,000 frames and 20 ions of each kind. The minima lie at 0.291 and 0.353 nm |
| 4 and 5 waters around the two ions drawn; 1.6 nm (Figures 4-a and 4-b) | The drawing of the figures, from `results/equil/equil-M-b1.npz`, `equil-M-b01.npz` and `equil-M-large.npz` |
| Reasons for the slow ions of the unscaled model and for the smaller friction in the scaled one | Our interpretation. The text says that neither was tested |
| The dipole moment accounts for about half of the difference in permittivity | *Derived*: $(2.48/2.31)^2$ = 1.15, where $\varepsilon_r-1$ of the two pure waters differs by a factor of 1.29 in our runs, whose permittivities are 76.4 and 59.4 |
| Everything else | Spike 4, `report.md` at `9d404b2`, `check.md` at `5c3efe9` and `results/`, under the headings that the old `sources.md` lists |

## Summary, the last chapters and Appendix E

| Statement | Source |
|---|---|
| The numbers of the Summary | The chapters that they summarise |
| The open decisions | The old `report.md`, *Decisions open*, with the numbers of the chapters |
| The label of an electrode | Spike 1, `brief.md`, ll. 119 to 125, and `report.md`, *The one patch*; its correction in the program, `docs/code_reviews/pr1033.md` on `main` |
| The diagnostic; the missing species | `docs/code_reviews/pr1031.md` and `pr1032.md` on `main`; for the third to two thirds, the chapter on Spike 5c |
| The safety checks and the original coordinates | The chapter on Spike 1 |
| Tables E.1 and E.3 | The old `report.md`, *How the spikes were run* and *Where everything is* |
| Table E.2 | Spike 4, `report.md`, *The runtimes* |

## Spike 5b

| Statement | Source |
|---|---|
| Eqs. (5b.1) to (5b.4) | Spike 5b, `brief.md`, *The law and its data*, in the solve's units, where $RT=1$ |
| The derivation of Eq. (5b.4) and the inverse | *Derived*, Appendix B.5b. The last lines are the brief's definitions |
| The dissipation $\sum_{ij}L_{ij}\nabla\tilde\mu_i\cdot\nabla\tilde\mu_j/RT$ | *Derived* from Eqs. (5a.6) and (5b.2). No record holds it |
| $D_s$; 0.87, 0.79 and 0.74; 13% and 26%; the thermodynamic factors; 1.6, 2.0 and 2.5; 1.5; 1.8 | Spike 5b, `brief.md`, *What the data are, and what they are not* and *The friction's size* |
| 14% and 34% | The same, *What changes against C and against v1* |
| Eqs. (5b.5) to (5b.7) | `physics/stabilisation.py`: `cell_peclet`, `approximate_residual`, `streamline_parameter`, `crosswind_projector`, `crosswind_viscosity`; `NUM-14` with its NOTEs; for the coupled law Spike 5b, `brief.md`, *candidate P* |
| $\mathbb D_i(1+\mathrm{Pe}_K^2)$ | *Derived*: $\tau_i\lvert\mathbf b_i\rvert^2 = \mathbb D_i\mathrm{Pe}_K^2$ for $\mathrm{Pe}_K\le1$ |
| −1.5% at the wall (Figure 5b-a) | The solve made for the figure, which returns the least Cl⁻ that Spike 5b recorded |
| 10⁻¹⁵, 2 × 10⁻¹⁵ and 3 × 10⁻¹⁶ | Spike 5b, `results/checks.txt` |
| The cases, the criteria and the list of five | Spike 5b, `brief.md`, *The cases, the paths and the pilot* and *Marks, on the prototype S* |
| 0.43 nm | *Derived* from Eq. (G.13) at 0.5 M and 78.15 |
| Negative by up to 1.2 nm | Spike 5b, `ruling-1.md`, *What could not be followed*: −0.92 to −1.17 nm |
| +0.7% and −0.6% | Spike 5b, `results/own-distance.csv` |
| 4 to 6% and 14 to 25%; 33.71, 32.87 and 32.91 mV | Spike 5b, `report.md`, *What the runs show*; `results/k3.csv` |
| Table 5b.1; 16% and 0.1% | Spike 5b, `report.md`, *The shift from v1* |
| 13.6, 4.4 and 1.1%; 1.34 and 1.33 | Spike 5b, `results/modes.csv` |
| 81, 93 and 92 iterations | Spike 5b, `report.md`, *The rescue (T2)* |
| Table 5b.2 | Spike 5b, `report.md`, *The cost of a step is a range* |
| The variation of the potentials under stabilisation | Spike 5b, `results/rest-modes.csv`. The spike's report, *What a stabilised mode costs the state of rest*, says that a mode "costs C⁺ and S nothing at rest", which holds for the residual flow and for Na⁺ and not for Cl⁻ |
| 4 to 12% and 2 to 38% | The same section of the report |
| 346, 708, 1,491 and 313 triangles | Spike 5b, `results/runs.csv` |

## Spike 5c

| Statement | Source |
|---|---|
| 109,007, 128,581 and 148,155 unknowns | Spike 5c, `report.md`, *Part I* |
| Eqs. (5c.1), (5c.2), (5c.5), (5c.6), (5c.8) and (5c.9) | Spike 5c, `brief.md`, *Part II*, and mark Q1; `extension/nanopnp_spike5c.py`, `trace_flux`, `trace_state`, `conserved_fluxes`, `RegulatedWall` |
| Eqs. (5c.3) and (5c.4) | Spike 5c, `brief.md`, *F4*; `extension/nanopnp_spike5c.py`, `_sources` and `_rates` |
| Eq. (5c.7) and its derivation | *Derived*, Appendix B.5c. No record holds the formula. The brief gives a length "near 14 nm" and the check 7 to 9 nm; the formula gives 9.2 nm with the reservoir's concentrations, 7.0 nm with $c_\mathrm H$ 4.5 times higher and $c_\mathrm B$ 4.5 times lower (a pH lower by 0.65), and 14.5 nm without $k_\mathrm ac_\mathrm B/D_\mathrm H$ |
| 1 ns, 8 ns, 15 ns and 1,280 ns | Spike 5c, `check.md`, *Caveats*, 2; *derived* again in Appendix B.5c |
| What the input files cannot state | Spike 5c, `report.md`, *What a case could not state* |
| The iterative solver | `NUM-22` |
| Tables 5c.1 and C.5c2 | Spike 5c, `data/buffers.yaml`; `report.md`, *The constants* |
| 10⁻¹¹ for the clean build | Spike 5c, `report.md`, *The checks*: 3 × 10⁻¹⁶, 5 × 10⁻¹² and 3 × 10⁻¹⁴ |
| 13 to 61 repeats; three sets repeated | Spike 5c, `report.md`, *Void sets*, and Part I's counts. A fourth void set was not retaken, because no mark reads it |
| 2.7 and 1.2 times; 14 to 44% | Spike 5c, `report.md`, *Part I* |
| 0.60 and 0.65; 45 and 42; 1.11; Table 5c.3 | Spike 5c, `report.md`, *The marks*, *The registered expectations* and *Part II* |
| Table 5c.4 | Spike 5c, `report.md`, *Is the reaction fast enough?* |
| 0.052 and 4 × 10⁻⁴ | The same section |
| 1.60, 0.59 and 0.44 s | Spike 5c, `results/share-of-the-decrement.csv` |
| Table 5c.5 | Spike 5c, `report.md`, *Part III* |
| Table 5c.6; about 0.014 | Spike 5c, `report.md`, *The scan over thickness* and *A longer membrane helps slowly* |
| The profiles come closer because the field is weaker | An interpretation written for this report. The records state only that the gain comes without a reaction |
| A run longer by a third to two thirds | Spike 5c, `report.md`, *Part III*: 20.0 against 12.3 s and 20.1 against 15.1 s, for the two models with dielectric terms |
| 2.27 to 2.99 | Spike 5c, `report.md`, *Part III: Y2 holds with a thin margin* |
| 0.58 and 0.09 of a charge | Spike 5c, `report.md`, *For step 2 of Phase A* |
