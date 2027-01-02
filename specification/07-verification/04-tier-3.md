---
type: Specification
title: "7.4 Tier 3 cross-implementation comparison"
description: "Specifies the Tier 3 cross-implementation comparison against the paper's published current–voltage relationships and in-pore averages."
---

### 7.4 Tier 3 cross-implementation comparison

This implementation is compared with the reference on what the paper publishes: the current–voltage
relationships and the in-pore averages of its ePNP-NS results (VAL-16, VAL-17), which gate v0.11, the Phase 12 release (§8.2.5 E2, §8.2.6 F1; §8.2.51 BA5; RUL-p1150-3).
The reference numbers are the paper's tables and the data behind its
figures, which the author supplied on 29 December 2026, kept as test data (§7.1's NOTE on the committed files; §8.2.4 D6;
RUL-P12.1-1, RUL-P12.1-2). The second route, VAL-01 to VAL-04, a field-by-field comparison against exported COMSOL
solutions, runs wherever exports exist, but no release waits on it.

On the field route, frozen cases spanning the envelope are compared field by field against exported
COMSOL reference solutions (`φ`, `c_i`, `u`, `p`) on a common probe grid, together with all scalar
QoIs. Golden files are stored as compressed arrays with the generating model archived alongside.

Tight agreement is not expected at first: the reference uses a different discretisation (linear
velocity and pressure) on a mesh from a different generator, with streamline and crosswind
stabilisation active in both interfaces. Acceptance targets of better than 1 % relative L² error on
fields and 0.5 % on integrated quantities therefore apply only once the matching stabilised mode of
§6.4 exists and the meshes have been convergence-matched. Until both preconditions hold,
differences are recorded and attributed rather than gated on.

| ID | Activity | Acceptance criterion |
|---|---|---|
| **VAL-01** | Field comparison on the common probe grid | **Not required** (§8.2.4 D6); runs where exports exist. < 1 % relative L² error per field, once the preconditions above hold |
| **VAL-02** | Integrated-quantity comparison (`G`, `t₊`, `RR`, EOF rate) against the exports | **Not required** (§8.2.4 D6); VAL-16 compares the same quantities with the published results. < 0.5 % relative error, once the preconditions above hold |
| **VAL-03** | Reference-solution generation and archival, in Phase 1 | **Not required** (§8.2.4 D6), and not generated in Phase 1 (§8.2.3 C1); the harness ingests and refuses as below whenever a set arrives. Full reference set for the frozen cases archived with the generating model, independent of continued licence access, and **declaring** per field its source expression and its unit, and for the current its evaluation boundary and which electrode it references; a golden leaving any of those unstated is refused rather than interpreted. A golden's case identity names a fixed charge that stage 7 deposits by its stage-7 recipe: the stage-1 key's parameters, the protonation key's parameters without its gate tolerances, which move a verdict and never a charge, any input file's digest, and the kernel's parameters. It names a `χ` that stage 7 derives by its derivation parameters and the stage-1 key's parameters, and a non-zero `charge.exclusion_offset_nm` by the offset, because the ion-exclusion shell is a physics switch rather than a refinement of the geometry. It names an idealised pore (`geometry.pore`) by its shape and numbers, the membrane's thickness and centre and the reservoir's radius, which are physical inputs where a mesh is a refinement. A case that builds its mesh from `inputs.profile` or `structure:` it names by the same membrane and reservoir, and by the profile's digest or the stage-1 key's parameters (RUL-p979-2). The outline that it draws from a `structure:` it names by what says where the wall is: the isolevel, the atoms smeared, the kernel and its sharpness, and, where protonated atoms are smeared, the protonation as a deposited charge's recipe names it, with the digest of a supplied PQR file. It leaves out what refines the outline, as it leaves out the mesh: the grid spacing, the smoothing and the simplification's tolerance (RUL-12.04-2). It names a correction file given by its path by the digest of what the file holds, never by its name alone. It leaves out the solve's `algorithm_revision`: raising it changes how this program solves and not what the reference solved, and a golden refused at every solver change could not be used to judge one (RUL-p976-1). For the same reason it leaves out `grad_div`, by which the solve's key says what this program's grad-div term penalises (§5.3.2); PHY-07's density continuity itself stays in the identity. Keys enter by their parameters, never their hashes, so an artefact schema string does not move an identity. A finished run's identity is read from the stage-1, protonation and, with a profile, stage-5 artefacts the run recorded, never from the files its case names (§8.2.5 E3; OPN-07, closed) |
| **VAL-04** | Reference discretisation-error probe | **Not required** (§8.2.4 D6). The reference case re-solved at two refinement levels while licence access lasts, bounding the reference's own discretisation error |
| **VAL-05** | Geometry pipeline against the published boundary | Auto-generated contour compared against the delivered reference pore polygon (§5.2.1): radius profile and constriction radius within a stated tolerance. Measured on two inputs (§8.2.2 B2): the public 2WCD entry, gated at Tier 2 to a looser tolerance, and the author's ClyA-AS ensemble, archived under `NANOPNP_REFERENCE_DATA` and run at Tier 3; the Phase 2 gate requires the ensemble leg. Each leg's metric, registration and tolerance are stated, with their argument, in the NOTE on VAL-05 below (WP22) |
| **VAL-06** | Poisson-only comparison against APBS | Potential from the assembled fixed-charge and dielectric fields agrees with an APBS solve on the same structure within a stated tolerance. Two legs (§8.2.4 D3). The **gated** leg gives APBS, at zero ionic strength, our assembled charge and solid fraction as 3D maps, so that only the two solvers differ. The **recorded** leg runs APBS from the PQR with its own charge assignment and molecular surface, which measures the azimuthal averaging of CON-04. APBS runs from the test-only `apbs-binary` package on every CI leg its wheels cover, so VAL-06 is gated at Tier 2 on 2WCD and skips visibly where no wheel exists; the ensemble is recorded at Tier 3. The tolerance, its argument and the refinement budget are the NOTE on VAL-06 below |
| **VAL-15** | The reference model's own `rhoq_pore` table, on our mesh | The delivered table reads with the grid its header declares, its planar integral is the declared `Q_net` to better than 10⁻⁹, and its boundary ring is negligible against its interior, so the producer leg of §4.4 is exact and the reference's 1.25 % is the consumer's (OPN-06); the consumer leg on the reference mesh is recorded with the mesh it came from, and the quadrature-agreement gate refuses it, per cent-level, rather than reporting a conserved number it cannot defend |
| **VAL-16** | Current–voltage relationships against the published results | The ionic current, conductance `G`, rectification ratio, cation transport number and electro-osmotic flow rate agree with the paper's published ePNP-NS results within a stated tolerance, at the published concentrations and biases. Two legs, as for VAL-06. The **gated** leg solves on the reference inputs, the §5.2.1 geometry and the charge of the paper's 50 frames as §7.1's committed file holds it, so that only the solver differs; the delivered `rhoq_pore` table is refused on our mesh (VAL-15; RUL-P12.1-2). The **recorded** leg solves on the geometry and charge that stages 1–7 generate from the author's ensemble. Gates v0.11, the Phase 12 release (§8.2.4 D6; §8.2.5 E2; §8.2.6 F1; §8.2.51 BA5; RUL-p1150-3). The tolerance comes from the project's own runs in the reference's settings, registered before the comparison is run (the NOTE below; RUL-P12.1-3). The misses that the author accepted stay recorded as misses (the NOTE on them below; RUL-12.03-5) |
| **VAL-17** | In-pore averages against the published results | The pore-averaged ion concentrations, the peak radially averaged equilibrium potential, and the mobile charge in the pore with its wall and bulk split agree with the paper's published values within a stated tolerance. The same two legs, reference sources, tolerance rule and accepted misses as VAL-16. Gates v0.11, the Phase 12 release (§8.2.4 D6; §8.2.5 E2; §8.2.6 F1; §8.2.51 BA5; RUL-p1150-3) |

NOTE (the comparison surface, and why VAL-01 reports two norms; WP13): the probe grid is **this
project's**, a content-hashed document of named tensor-product patches that the reference is
interpolated onto, so the comparison does not depend on the reference's mesh and a re-export cannot
silently move the sample points; the grid's hash is declared in every golden and a mismatch is
refused. A probe point is retained for a field only where the point *and* its four `±0.05 nm`
neighbours lie inside that field's domain — the reference model's own maximum element size on the
pore wall — because a solver returns zero outside a field's domain rather than refusing, and a
concentration norm taken over the membrane is dominated by fabricated zeros and reads as agreement.
Where the two implementations then still disagree about where a field exists, the comparison SHALL
abort naming the worst point and its distance rather than intersecting the two sets.

The VAL-01 quantity is the **`r`-weighted** axisymmetric relative L² error, which is the norm the
axisymmetric weak forms of §6.2 are posed in. It SHALL be reported together with the unweighted
relative L² and with the located maximum, because the `r` weight vanishes on the axis — the weight
is three orders smaller on a near-axis sample than at the pore wall — and the axis is exactly where
the `1/r` forms of §6.2 and the NUM-06 natural condition are fragile. A comparison reporting the
weighted norm alone would be least sensitive precisely where this implementation is most likely to
be wrong. A field whose retained points all lie on the axis SHALL be refused: its weighted norm is zero whatever the
fields hold, and reads as agreement (QR-12). The pressure SHALL be compared **gauge-free**, its `r`-weighted mean removed from both
fields and the removed constants reported: `p` enters the momentum equation only through `∇p`, the
reference's gauge is not in the model report, and a gauge offset compared raw presents as a
discrepancy of order one that is not a discrepancy at all.

NOTE (VAL-16 and VAL-17; §8.2.4 D6): the gated leg solves on the
reference inputs in the validated configuration, so a difference there belongs to the solver or to
the reference's own discretisation (RSK-09). The recorded leg solves some of the same points on the
outline generated from the ensemble, once with the reference's charge and once with the charge generated
from the ensemble; the NOTE on the recorded leg below registers the points and the two columns. Its
difference from the gated leg is what the pipeline adds, and it gates nothing. Every published number compared SHALL be declared with its unit and sign
convention. A current SHALL also declare the boundary it was evaluated on (`knowledge/04-clya-geometry-and-charge/06-validation-targets.md#66-auxiliary-formulas-needed-to-compute-the-targets`),
and an average its weight. The published pore averages may omit the `2πr` Jacobian
(`knowledge/04-clya-geometry-and-charge/08-gaps-and-ambiguities-questions-for-the.md` G6), so the declaration settles G6 and the comparison does not guess it: the author's tables give
the pore's volume as 384.0 nm³, so their averages carry it. The averaged potential is compared with the reference
model's own profile, `radial-potential.csv` of §7.1's committed files, at every salt, and not with the paper's printed
values. At 0.15 M the table prints that profile's peaks, and the text's pair matches its means over the height
(OPN-01). That profile leaves out the 0.1 nm beside the wall, and a
comparison SHALL average alike. A
reference value missing its declaration is refused, as VAL-03 refuses a golden. The tolerances are
not QR-02's 1 % and 0.5 %. The published values carry no discretisation error bar, were solved with
streamline and crosswind stabilisation on, and are quoted to two or three significant figures. Each tolerance is
measured (RUL-P12.1-3). A few points are solved in the validated configuration and again in the reference's settings
(NUM-14's `willems2020` mode with its element orders), and the difference between these two results of the project's own,
with the published value's rounding and the project's own mesh error (FR-46), is the tolerance of that quantity, as the
NOTE below registers it. The verdict SHALL be taken on salts and biases that no earlier comparison covered; the 27 points
of WP7.17 stand beside it and decide nothing. Where the reference's settings do not converge on the pore, the tolerances
are the fixed ones: 2 % for the current, the conductance and the rectification, 5 % for the water flow, 0.01 for the
transport number, 10 % for an in-pore average, 10 % or 0.5 mV, whichever is larger, for the peak averaged potential, and
10 % or 1 e, whichever is larger, for the mobile charge and each of its two parts (RUL-P12.1-12). The published
correction-ablation percentages (`knowledge/04-clya-geometry-and-charge/06-validation-targets.md#65-correction-ablation-targets-t-sectransportcomparison_corrections`) are recorded beside the verdict. A
discrepancy that appears under one correction family alone localises to it, which recovers part of
what a field comparison would have localised.

NOTE (VAL-16 and VAL-17, how a tolerance is made; RUL-12.03-1; from WP12.03; registered on 1 January 2027, before any of
its runs): each quantity has one tolerance, which holds at every salt and bias. It is the sum of five parts, because each
can shift a result the same way: the largest difference between the project's two results over the points below; the
larger of two mesh-error bars (FR-46), at 0.05 M and 3 M, counted twice for the rectification, which divides two currents;
the published rounding, zero where a committed table holds full digits; for VAL-17 alone 0.7 %, the largest difference
read between versions 6 and 8 of the reference model, since the published averages come from version 6 and the currents
from version 8; and for the water flow alone 4.5 × 10⁻⁴, by which the reference's own continuity row sets its flow apart
(PHY-07's NOTE). No tolerance SHALL exceed the fixed one of the NOTE above. The points are 0.005, 0.05, 0.5, 3 and 5 M at
0 and ±150 mV, each solved in the validated default and in the reference's settings: `willems2020`, `φ` and `c_i` of
second order, `u` and `p` of first, and 0.05 nm at the pore's wall at every salt, as the reference's mesh has. A point
that either setting refuses, by a gate or because it does not converge, gives no difference, and where fewer than 8 of the
15 remain the fixed tolerances hold. A run that ended in any other way, or that left no result, is no refusal: no tolerance
SHALL be made until it has run again. The bars are those of a ladder of meshes at +150 mV, and for the averaged potential
of one at 0 mV, where it is compared, on the values that are compared. A difference and a bar are relative to the value,
and both are absolute for the transport number. The averaged potential and the mobile charge with its two parts are judged
relatively or by a floor, whichever is larger. Their relative parts, the difference's and the bar's, are measured where
the value reaches a fifth of its scale, 25.7 mV or 50 e. The floor is the current's tolerance times the scale, or, where
that is larger, the largest difference between the two results below that fifth with the larger bar below it added, both
absolute; it is at most the fixed floor. The averaged potential is compared in its lowest value within each of three parts
of the pore: below z = 1.6 nm, from there to 8 nm, and above. A rectification is judged only where neither of its two
currents was compared before, and stands beside the verdict elsewhere. The tolerances SHALL be committed, each with its
parts, before a run is set beside a published value, and SHALL NOT move after it (RUL-P7.1-8). A solve that is refused is
reported and not judged, and fails the comparison unless a review item holds it. A refused solve of an ablation, which is
recorded beside the verdict, is shown with its reason and fails nothing.

NOTE (VAL-16 and VAL-17, the tolerances measured; RUL-12.03-1; WP12.03, 1 January 2027, before any result was set beside
a published value): both settings solve 12 of the 15 points. At 5 M the packing-fraction gate (PHY-06) refuses each of
them at each of the three biases, so that salt gives no part. The published rounding is zero for every quantity. Each
bar is given as it counts in the sum, twice for the rectification. `data/validation/clya-as-marks.yaml` holds every digit,
the points and the commit that they were solved on, and it is what the verdicts read.

| Quantity | Largest difference, and where | Mesh-error bar | Versions | Continuity | Sum | Fixed | **Tolerance** | Floor |
|---|---|---|---|---|---|---|---|---|
| Current and conductance | 2.189 %, 0.005 M, +150 mV | 0.007 % | — | — | 2.196 % | 2 % | **2 %** | — |
| Rectification | 2.035 %, 0.005 M, 150 mV | 0.014 % | — | — | 2.049 % | 2 % | **2 %** | — |
| Transport number | 0.00072, 0.05 M, +150 mV | 0.00002 | — | — | 0.00074 | 0.01 | **0.00074** | — |
| Water flow | 2.603 %, 0.005 M, +150 mV | 0.018 % | — | 0.045 % | 2.666 % | 5 % | **2.666 %** | — |
| Mean cation concentration | 0.650 %, 0.005 M, 0 mV | 0.001 % | 0.7 % | — | 1.351 % | 10 % | **1.351 %** | — |
| Mean anion concentration | 4.228 %, 0.005 M, −150 mV | 0.003 % | 0.7 % | — | 4.931 % | 10 % | **4.931 %** | — |
| Averaged potential | 1.564 %, 0.005 M, 0 mV, above 8 nm | 0.116 % | 0.7 % | — | 2.380 % | 10 % | **2.380 %** | 0.5 mV |
| Mobile charge | 0.649 %, 0.005 M, 0 mV | 0.001 % | 0.7 % | — | 1.350 % | 10 % | **1.350 %** | 1 e |
| Mobile charge, wall layer | 0.955 %, 0.005 M, 0 mV | 0.120 % | 0.7 % | — | 1.775 % | 10 % | **1.775 %** | 1 e |
| Mobile charge, bulk | 0.408 %, 0.5 M, +150 mV | 0.118 % | 0.7 % | — | 1.226 % | 10 % | **1.226 %** | 1 e |

The sums of the current and of the rectification pass the fixed tolerance, which therefore holds for both. Each floor is
the current's tolerance times the scale: 0.514 mV for the averaged potential, which the fixed 0.5 mV limits, and 1 e for
the charges. Below a fifth of its scale the bulk charge, at 3 M, differs by 0.041 e with a bar of 0.072 e.

NOTE (VAL-16 and VAL-17, the conditions compared; RUL-12.03-4; from WP12.03; registered on 1 January 2027, before any of
its runs): the full model is compared at each of the 21 salts of the published tables, from 0.005 to 5 M, and at no bias
beyond ±200 mV, the end of FR-17's range, though the tables reach ±500 mV. The five measured salts are compared at every
published bias up to there; 0.005 and 5 M at 0, ±50, ±100, ±125, ±150, ±175 and ±200 mV; and the other 14 at 0, ±100 and
±200 mV. The averaged potential is compared at 0 mV, the one bias of its table.

NOTE (VAL-16 and VAL-17, the accepted misses; RUL-12.03-5, RUL-12.04-8; from WP12.03 and WP12.04; ruled on 1 and 2 January
2027, each time after the full set had run): of the 1,835 comparisons judged on new points, 160 miss their tolerance, at
140 of the 258 points that were solved and judged. They are 87 transport numbers, at most 0.0019 out; 40 mean cation
concentrations, at most 2.7 % out; 28 parts of the averaged potential, at most 2.0 mV out; and, at 0.005 M with 175 or
200 mV, two currents with their conductances, at most 2.4 % out, and one rectification, 2.1 % out. RUL-12.03-5 accepts
143 of them, and RUL-12.04-8 the 17 at 4 and 5 M that the first full set had refused to solve. No tolerance moved. Each is
listed with its signed size and the ruling in `src/nanopnp_dev/comparison/accepted.yaml`. A listed miss is reported as *accepted* and fails neither the night
nor a release. A miss that is not on the list, one on the other side of the published value, and one past its listed size
by more than 1 % of the quantity's tolerance each SHALL fail. The 1 % covers the sizes' four digits and the solver's
scatter: two runs of six points on GitHub's machines gave the same differences to 10⁻¹⁰ of the tolerance. An accepted miss
is still a miss wherever a result is read: its point lies outside the range of the solves that match the published
simulation (§7.5's NOTE). Only a ruling of the author adds to the list. The likely cause of the 143 is the fixed charge,
−72.9 e on the reference model's mesh (OPN-06) and −72.0 e on ours, which no run has tested (REV-12.03-1). The cause of
the 17 is not known (REV-12.04-1). Wherever the misses are reported, that SHALL be said beside them. The documentation's page
*Validation against published results* reports them, with every other compared number. Each build of the documentation
SHALL write that page and the data of its plots from the committed record, judged again with the committed tolerances,
tables and list, and no copy of either is committed (RUL-12.04-9; `src/nanopnp_dev/comparison_page.py`).

NOTE (VAL-16 and VAL-17, the salts that were refused; from WP12.04; 2 January 2027, after the full set had run again):
the set refuses no solve, and no result that the first run held has moved. Its 54 refused solves now converge: 17 of
the full model at 4 and 5 M, 29 of the classical model, and 8 of the models without one correction. The full model's 17
points add 159 comparisons, which makes 1,835 on 258 points. 17 of them miss: the transport number at each of the 15
that has a bias, 0.0009 to 0.0010 low at 4 M and 0.0014 to 0.0015 at 5 M against a tolerance of 0.00074, and the
averaged potential below 1.6 nm at 0 mV, 0.68 and 0.62 mV low against 0.5 mV. The fixed charge does not explain the
transport number's gap there. From 0.5 M up the gap is smallest near 2 M, and it grows from there to 5 M, while an
estimate of what 0.9 e of fixed charge does falls, from 0.0009 at 3 M to 0.0005 at 5 M. Nor do the mesh and the
elements: in the reference's settings at 5 M and ±150 mV the gap is 0.0013 to 0.0014. Without either the
concentration's or the wall's corrections about half of it is left, against the published table of each, and in the
classical model a sixth. So the larger part has no known cause (REV-12.04-1). The author accepted the 17 on record (RUL-12.04-8). No tolerance moves. None is made again,
and the 5 M points, which gave the tolerances no part, would raise none: there the two settings differ by at most
0.00012 in the transport number, 0.10 % in the current and 0.25 % in the water flow.

NOTE (VAL-16 and VAL-17, the recorded leg; RUL-12.04-3; from WP12.04; registered on 2 January 2027, before any of its
runs): ClyA-AS is solved on the outline that stages 1 to 5 draw from the paper's 50 charge frames, every hydrogen
included, in two columns. Every key is at its default (§5.3.1) but one: `geometry.density.atoms` is `as_loaded`, a
recorded deviation, so that the density smears the frames' own atoms, as it did for the outline of VAL-05's ensemble,
and not those that PDB2PQR places anew. One column takes the committed charge file, so that it differs from the
gated leg in the outline alone; the other takes the charge that stage 7 makes from the same frames by PDB2PQR and PROPKA.
Each has 14 points: 0.05 and 3 M at 0, ±150 and ±200 mV, and 0.5 M at 0, +50 and ±150 mV. Each result is shown beside the
gated leg's, the published value and the measured current at its point, in `docs/project/clya-own-outline.json`, and no
tolerance applies. The outline's radius by height is shown beside our probe's and that of HOLE
([Smart et al. (1996)][smart1996]), and is public with the results; no coordinate of an atom and no vertex of the outline
is.

NOTE (VAL-16 and VAL-17, the recorded leg, as measured; from WP12.04; 2 January 2027): every one of the 28 solves
converged. With the paper's charge, which leaves the outline as the only difference, the current is 0.5 to 2.1 % below
the gated leg's at 0.05 M and 4.3 to 4.9 % below it at 0.5 and 3 M, and the water flow 4.3 to 6.7 % below it. With the
program's own charge on the same outline the water flow is a further 15 to 20 % lower, except at 0.05 M and a negative
bias, where it is at most 1.6 % lower. The current is 22 to 26 % lower at 0.05 M and a positive bias, and within 6.3 %
elsewhere, and the cation transport number is 0.008 to 0.060 lower at every point. The columns do not differ by the
two versions of PDB2PQR alone: the paper's frames charge the start of one chain of twelve and the end of one, and the
program charges all 24 ends, both for −72 e in all. The ends are where the two charges differ most, and the likely
cause, which no run has tested apart from the rest (REV-12.04-2). HOLE's mean radius is 0.030 to 0.256 nm wider than
our probe's, because the constriction of the simulated pore is not centred on the axis, on which our probe stands. The
numbers and their reasons are in `knowledge/08-validation-benchmarks/clya-as-on-the-programs-own-outline.md`.

NOTE: the reference model carries no mesh convergence study, so part of any residual difference may
originate in the reference (RSK-09). The project's own discretisation error is quantified first
(§7.3), and the residual is then attributed.

NOTE (the frozen cases, closing VAL-03's scope; author ruling): the reference set
is **five cases** on the §5.2.1 reference geometry, in the validated ePNP-NS configuration — the
four envelope corners 0.05 M and 3 M × ±200 mV, and the centre point 0.5 M / +50 mV. The corners
span the experimental range of VAL-07 and supply VAL-02 a matched opposite-bias pair at each salt,
so `RR` is comparable and not only `I`; the centre point separates a discrepancy linear in bias from
one quadratic in it. The §7.5.1 analyte case is **not** in the set. VAL-04's refinement pair is the
published mesh and one uniform refinement of it, on the centre case alone: RSK-09 needs a bound on
the reference's own discretisation error, not a field of them, and a comparison whose residual falls
below that bound SHALL be reported as *reference-limited* rather than as agreement. The bound and the
residual SHALL be taken over the same probe points: the margin band beside every fluid/solid
interface, which the comparison against the rungs drops, is dropped from `Δ_ref` too, although the
two exports carry values there. Kept, it would put the near-wall disagreement of the two
refinements into a bound on errors that never saw it, and the verdict would read
*reference-limited* too readily.

NOTE (VAL-05's metric, registration and tolerances; WP22; author
ruling of the same date): both legs compare polygons in the model frame. Ours is the stage-5
region's profile. The reference is the delivered 185-vertex table of §5.2.1. The comparison runs
on the 282 mid-planes `z_k = −1.85 + (k + ½)·0.05` nm, where the lumen radius is each polygon's
innermost crossing. The generated polygon SHALL cross every plane except within 0.1 nm of the
reference's tips. The rule binds the gated comparison; the recorded isolevel sweep compares each
level on the planes both polygons cross and records the rest, since a high level shortens the body
at both tips (WP22 Outcomes). With `Δ = r_ours − r_ref` and `r = r_ref`, three quantities are gated:

- `ε_G = 2 Σ (Δ/r) r⁻² / Σ r⁻²`, the first-order relative conductance change of a bulk series
  resistor, which is the phase plan's `G ∝ r²` made a number;
- the rms of `Δ`;
- `Δr_c`, the difference of the two minimum lumen radii over `z ∈ [−1.85, 1.6]` nm, each
  located on its own polygon.

| Leg | Tier | `\|ε_G\|` | `\|Δr_c\|` | rms `Δ` | Axial registration |
|---|---|---|---|---|---|
| ClyA-AS ensemble, DCD frames 48–97 (the Phase 2 gate) | 3 | ≤ 5 % | ≤ 0.1 nm | ≤ 0.1 nm | `centre_z_nm = 0` in the MD frame (G9) |
| Vendored 2WCD, chains A–L | 2 | ≤ 10 % | ≤ 0.1 nm | ≤ 0.2 nm | Cα centroid of residues 8–292 at `Z_MD = 5.655` nm, the MD structure's over DCD frames 48–97, which the Tier-3 leg pins to 0.01 nm (the centroid with residue 7 included is 5.63 nm and is not the reference; §8.2.4 D7) |

The argument for the tolerances follows. ±1 % on G (`knowledge/04-clya-geometry-and-charge/08-gaps-and-ambiguities-questions-for-the.md` G3) was a floor set while the
vertex list was unavailable. The author has since confirmed that the table was made with
`pqr2grid`'s radial binning at a 15 nm half-extent, an index-to-radius erratum worth about −8 % of
ε_G, and then by a hand edit that moved vertices by about the same amount the other way. Neither
step belongs to the method the pipeline implements, so ±1 % is unreachable by construction. The
tolerance is instead the method's own definitional uncertainty. The 25 % isolevel is unjustified
in the source (G2), and ±0.1 of isolevel moves ε_G by about ±5 %. The radius bounds are 2h, below
which stage 4 erases features by design. The 2WCD leg is looser because 2WCD lacks residues 1–7,
its hydrogens and the MD relaxation (§8.2.2 B2). No offset is fitted, and the isolevel is not
varied to pass. The isolevel sensitivity, the attribution to the erratum and the hand edit, one
frozen case's conductance on both meshes, the mesh figures and the FR-06 variance are recorded
beside the verdict (WP22 plan, D2–D11 and Design §1–§4).

NOTE (VAL-06's construction, metric and tolerance; WP29 plan; author
ruling of the same date): the problem is `poisson` on the case's deployed mesh with its stage-7
deposit, both electrodes grounded, and the fluid at the ion-free `ε_r,f⁰` (PHY-21 NOTE). APBS solves
the same problem at zero ionic strength (`lpbe`, no ions) at the case temperature, on a cubic grid
of 0.1 nm that holds all of the charge at least 1 nm inside each face. The box faces take our own
solution (`bcfl map`). Our domain's grounded outer arc and the membrane's natural edge cannot be
posed in APBS. A multipole boundary would assume a homogeneous far field, which the membrane slab
breaks. With the face data imposed, the leg compares the two interior solves, which is what it is
for.

On the **gated** leg, APBS's charge map is the stage-7 export lattice moved onto the grid nodes by
hat weights, conserving its charge and first moments. Its three staggered dielectric maps are the
permittivity the solve assembled, sampled on the deployed mesh and harmonically averaged along each
grid edge. The **recorded** leg keeps the box, grid and face data. It takes APBS's `spl4` charge
from the PQR and its `smol` surface, with the mesh's membrane imposed wherever APBS's map is on the
solvent side.

The probes are the nodes of the nested 0.2 nm grid that lie in a fluid material, at least 0.3 nm
from every solid and at least 0.4 nm inside the faces. APBS is read at its nodes. With
`Δ = φ_APBS − φ_ours` over the probes, three quantities are gated:

| Quantity | Tolerance |
|---|---|
| `e_max = max\|Δ\| / max\|φ_ours\|` | ≤ 3 % |
| `e_rms = rms Δ / rms φ_ours` | ≤ 1 % |
| `e_axis`, `e_max` over the probes on `r = 0` | ≤ 1.5 % |

Before the comparison, each solver's own error SHALL be estimated by refinement in the same run:
APBS by its 0.1 nm against its 0.2 nm solution, and ours by `P2` against `P3`. The difference is
taken as the error, a first-order bound. The sum of the two estimates SHALL lie within half of
each tolerance, or the run fails naming the budget, not the agreement.

The argument follows (WP29 plan, *Design* §4). Measured on 2WCD without forming `Δ`, the two
estimates sum to 1.22 %, 0.18 % and 0.58 % of the three norms. APBS's share is 0.98 %, 0.17 % and
0.57 %: its staircase of the protein surface, largest in the constriction. Halving the tolerance
for the two known errors leaves the other half for a disagreement, and a broken construction of
either input exceeds it (*Design* §6). The max norm is the looser of the three, because the
staircase layer meets the probes at 0.3 nm, which is three grid cells. The rms and axial norms are
the sharp ones. The tolerance is not re-argued after the comparison runs (§8.2.4 D7's reasoning).
On the analytic ring of the same plan, each solver is gated against the exact series at half of
each tolerance.

The measurements on 2WCD and on the ring, both legs (`tests/tier2/density/test_val06_2wcd.py`,
`tests/tier2/charge/test_val06_ring.py`): `knowledge/07-software-stack/03-charge-and-electrostatics.md`, *APBS
in the VAL-06 driver*. The recorded leg measures the azimuthal averaging of CON-04 together with
APBS's own charge and surface models, recorded and not gated.

<!-- bibliography-refs:start -->
[smart1996]: ../../docs/reference/bibliography.md#smart1996
<!-- bibliography-refs:end -->
