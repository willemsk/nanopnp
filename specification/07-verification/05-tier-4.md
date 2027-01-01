---
type: Specification
title: "7.5 Tier 4 experimental reproduction"
description: "Lists the Tier 4 experimental reproduction activities (VAL-07 onward), each with its acceptance criterion against experiment."
---

### 7.5 Tier 4 experimental reproduction

VAL-07 to VAL-10 run in the full set of the comparison (§7.6's NOTE; from WP12.03), and the record of its first run is
`docs/project/clya-as-comparison.json`. VAL-12 to VAL-14 are Phase 11's, which is built
after Phase 12 (RUL-p1150-7), where `/np-plan phase 11` receives the PlyAB model files (OPN-03); they are not yet discharged
by a test (VAL-11 is gated at Tier 2: `tests/tier2/physics/test_force_convergence.py`).

| ID | Activity | Acceptance criterion |
|---|---|---|
| **VAL-07** | Conductance versus salt concentration | At every measured salt, 0.05–3 M: each measured current within the marks of the NOTE below; the simulated range 0.005–5 M beyond it is compared with the paper alone (VAL-16) |
| **VAL-08** | I–V response and rectification `α(V_b)` | Over every measured voltage: each current within the marks of the NOTE below, and the rectification at each measured opposite pair reported with the standard deviation its two currents give; the voltages beyond the measured ones, up to ±200 mV, are compared with the paper alone (VAL-16) |
| **VAL-09** | Cation transport number `t_Na⁺` | Recorded, and setting no range: the one measured value, 0.66, comes from a reversal potential between 1 M in *cis* and 0.15 M in *trans*, so it is set beside the reversal potential solved between those reservoirs (FR-48), less the electrodes' term of PHY-09, which the measurement's salt bridges do not have, and beside the paper's own reading of it |
| **VAL-10** | Classical PNP-NS ablation | The uncorrected model reproduces the published over-estimation of current, in the same direction and of the same order: the excess of the classical current over the full model's, `I_classical/I_full − 1`, has the sign of the paper's excess `e` and lies within `2 m (1 + e)` of it, with `m` the current's tolerance of VAL-16, which is what two currents each within `m` allow; compared with the paper's table of the classical model, and gating a release (RUL-P12.1-7, RUL-12.03-3) |

NOTE (VAL-07, VAL-08, the marks and the validated range; QR-05; FR-49; RUL-P12.1-7; from WP12.03): agreement with the
published simulation shows that the code solves the published model, and agreement with experiment shows where that model
holds. Each measured current passes where the computed one lies within two of its standard deviations or 5 % of it,
whichever is larger. Two standard deviations is the spread between single pores. 5 % is the uncertainty of the pore's wall:
±0.1 of the isolevel moves the conductance by about ±5 % on 2WCD and ±7 % on the ensemble (G2). The marks were set on
29 December 2026, when 21 of the measured currents had been compared and all 21 lay within them (WP7.17); the others had
not. At 0 mV between equal reservoirs the computed current is zero by symmetry, so the five currents measured there are
reported and not judged. A miss is reported with its size, takes its condition out of the range and gates no release. The
model is not tuned to lessen one.

NOTE (VAL-07, VAL-08, how the validated range is drawn; FR-49; RUL-12.03-2, RUL-12.03-6; from WP12.03; registered on 1 January 2027,
before any of its runs): a salt and a bias lie inside the range where every judged current around them passes. Those are
the nearest judged bias on each side, or the one at the bias itself, taken at the nearest measured salt on each side, or
at the measured salt itself. A miss therefore takes out its own surroundings alone, and nothing lies inside beyond the
lowest or the highest salt or bias that was judged. A current whose solve was refused, whether or not a review item holds
it, has not passed: it is never passed over for the next one, and takes out its surroundings as a miss does. The same rule on the points that VAL-16 and VAL-17 judge gives the
range of the solves that match the published simulation, which FR-49's *extrapolated* reads; there a point passes where
each quantity judged at it does, and a rectification that misses takes out both of its points. At a point that WP7.17
compared, the current, the conductance, the transport number, the water flow and the rectification are shown and not
judged; one that lies beyond its tolerance counts as a miss in this range all the same, even where nothing else is judged
at its point, and gives no verdict anywhere else (RUL-12.03-6; ruled on 1 January 2027, after the runs). Both are data, in
one file with each point's verdict and difference.

NOTE (a second pore; §8.2.53 BC19; RUL-P12.1-4, RUL-P12.1-11; from WP12.05): PlyAB is solved in the validated configuration on the
author's structures of its E2 and R variants and set beside their measured currents in NaCl, at 1 M for both and at 0.3 M
for R, on the same marks, or on 5 % alone where no standard deviation was given, gating nothing. Whether its result makes
it a checked pore of FR-49, and at which salts, is ruled by the author on that result.

Rationale (VAL-08): a ±150 mV envelope would drop the highest-|V| quarter, where rectification is
largest and Newton convergence hardest, so VAL-16 compares up to ±200 mV with the paper where no current was measured.

Rationale (VAL-10): reproducing the documented failure of the uncorrected model is as diagnostic as
reproducing the success of the corrected one.

### 7.5.1 Analyte force validation targets

The analyte force and PMF capability has a published continuum reference: [Huang et al. (2022)][huang2022]. That work solved
the full ePNP-NS system in COMSOL 5.5, 2D-axisymmetric, with haemoglobin represented as a body of
revolution of height 6.7 nm and width 5.8 nm carrying a uniform volumetric charge
`rho_part = q_Hb/V`, scanned over −100 ≤ z ≤ 100 nm, and integrated the force to a PMF.

| ID | Activity | Acceptance criterion |
|---|---|---|
| **VAL-11** | Force components against the PlyAB reference | At `V_b` = +50 mV, `q_Hb` = −4 e, 300 mM NaCl: `F^em` and `F^hd` each of magnitude approximately 10 pN and of opposite sign, `F^em` directed towards *trans* and `F^hd` towards *cis* |
| **VAL-12** | PMF minima | Energy minima recovered at z = −2.5 nm and z = +5.25 nm |
| **VAL-13** | Residual current on lumen entry | Simulated residual current falls to approximately 40 % on lumen entry; experimental `I_res` for HbA is 18.5 ± 0.4 % and 40.2 ± 0.7 % |
| **VAL-14** | Electro-osmotic force coefficient, ClyA | `F_eo` = 9 pN at −50 mV, equivalently 0.178 pN/mV, corresponding to `N_eo` = 15.5 ± 0.9 e |

NOTE: `F^em` and `F^hd` nearly cancel, so the accuracy requirement on each integral (NUM-29) is set
by the residual rather than by the magnitude of either term.

NOTE: the ACS Nano 2019 trapping work ([Willems et al. (2019)][willems2019]) is not a continuum analyte calculation. It uses equilibrium
Poisson–Boltzmann in APBS on a coarse-grained bead model with a one-dimensional analytic rate
model, and provides no stress-tensor force profile. Detail in
`knowledge/05-analyte-and-forces/11-correction-continuum-force-computation.md`.

<!-- bibliography-refs:start -->
[huang2022]: ../../docs/reference/bibliography.md#huang2022
[willems2019]: ../../docs/reference/bibliography.md#willems2019
<!-- bibliography-refs:end -->
