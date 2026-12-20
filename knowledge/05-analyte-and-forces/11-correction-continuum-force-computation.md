---
type: Domain
title: '10. The continuum force computation: PlyAB (Angew. Chem. 2022)'
description: 'The 2022 PlyAB work, where an analyte sits in the ePNP-NS domain and the solver computes its force: model, analyte, forces and targets.'
tags:
- analyte
- domain
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
- id: paper
  resource: https://doi.org/10.1039/D0NR03114C
  title: Willems et al., Nanoscale 12, 16775-16795 (2020)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 10. The continuum force computation: PlyAB (Angew. Chem. 2022)

**Source.** [Huang et al. (2022)][huang2022], *"PlyAB Nanopores Detect Single Amino Acid
Differences in Folded Haemoglobin from Blood"*, **Angew. Chem. Int. Ed. 61 (34), e202206227
(2022)**, DOI `10.1002/anie.202206227`, open access, PMC9541544. Published **after** the thesis ([Willems (2021)][willems2021thesis]), so
absent from `chapters/`. Facts below come from the **main text + Figure 2 caption** (PMC9541544) and
the **ChemRxiv preprint experimental SI** (`https://doi.org/10.26434/chemrxiv-2021-7gb4h`, Tables S2–S3
and p. 15). The **published *Angew. Chem.* Supporting Information** (containing the COMSOL simulation
setup and operators) remains paywalled; anything not confirmed by the main text or ChemRxiv preprint
SI is marked **`[unverified — OPN-03 / paywalled SI]`**, not guessed.

### 10.1 What the 2022 work adds

The thesis and [Willems et al. (2019)][willems2019] hold no ePNP-NS simulation of an analyte ([§0](01-read-this-first-the-acs-nano-2019-work.md)); [§1](02-analyte-geometry-apbs-bead-model.md) to
[§5](06-from-energy-landscape-to-rates-no.md) describe that work. Here an analyte sits inside the ePNP-NS domain and **F(z) is
computed by the solver** **[verified]** ([Huang et al. (2022)][huang2022]), with the tensor framework that [§4](05-force-computation-the-analytic-model.md) quotes. FR-21's force
(NUM-28, NUM-29; VAL-11) re-implements it, with regression targets in [§10.6](#106-validation-targets-plyab-hb).

### 10.2 The continuum model

| Item | Value | Evidence |
|---|---|---|
| Solver | **COMSOL Multiphysics v5.5**, finite element **[verified]** ([Huang et al. (2022)][huang2022]) | *"…used to numerically solve the extended Poisson-Nernst-Planck-Navier-Stokes (ePNP-NS) equations"* |
| Model | **full ePNP-NS**, not reduced **[verified]** ([Huang et al. (2022)][huang2022]) | same quote; active correction terms **`[unverified — OPN-03 / paywalled SI]`** (cf. [Willems et al. (2020)][willems2020]) |
| Dimensionality | **2-D axisymmetric** **[verified]** ([Huang et al. (2022)][huang2022]) | *"2D-axisymmetric continuum modelling"* |
| Steady state | assumed (stationary fields per position) | **`[unverified — OPN-03 / paywalled SI]`** |
| Domains | *"PlyAB, the lipid bilayer, and Hb were modelled as **solid dielectric blocks**"* **[verified]** ([Huang et al. (2022)][huang2022]) | verbatim |
| Pore charge | **all-atom homology model of PlyAB-E1**, *"maintaining the corrugated surface and complex charge distribution"*; `ρ_pore` drawn **inside the solid dielectric** **[verified]** ([Huang et al. (2022)][huang2022]) | = the [§2](03-charge-representation-both-forms-and.md) (b) smeared-charge pipeline |
| Electrolyte | **300 mM NaCl, pH 7.5** **[verified]** ([Huang et al. (2022)][huang2022]) | matches experiment |
| Sweep | **−100 ≤ z_Hb ≤ 100 nm**, **0 ≤ V_b ≤ +100 mV**, **0 ≤ q_Hb ≤ −20 e** **[verified]** ([Huang et al. (2022)][huang2022]) | verbatim |
| z step | heatmaps at z = −10, −5, −2.5, 2, 5.25 nm | **`[unverified — OPN-03 / paywalled SI]`** |

Sign convention: **negative z = *trans*, positive z = *cis***; *"a positive force means that Hb is
pushed up, i.e., towards cis"*. Hb is scanned *trans* → *cis* **[verified]** ([Huang et al. (2022)][huang2022]).

### 10.3 The analyte

| Item | Value |
|---|---|
| Analyte | Haemoglobin (HbA / HbS / HbF), **64.5 kDa** tetramer **[verified]** ([Huang et al. (2022)][huang2022]) |
| Geometry | **idealised**: *"approximated by a smooth cylinder-like particle (h = 6.7 nm, w = 5.8 nm)"* — a **body of revolution** **[verified]** ([Huang et al. (2022)][huang2022]) |
| From PDB? | **No.** `2DN1` ([Park et al. (2006)][park2006]), `5E83`, and `4MQJ` are cited for structure/charge-vs-pH context, **not** to build the simulated body **[verified]** ([Huang et al. (2022)][huang2022]). Provenance of 6.7/5.8 nm **`[unverified — OPN-03 / paywalled SI]`** |
| Charge model | **smeared volumetric**: *"uniform charge density (ρ_part = q_Hb/V)"*. **Not** a surface charge density σ_s **[verified]** ([Huang et al. (2022)][huang2022]) |
| Net charge | pH 7.5: **HbA −3.74 e**, **HbS −1.74 e**, *"calculated from their molecular structures"*. Production runs used **q_Hb = −4 e** (≡ pH ≈ 7.55 HbA, ≈ 7.75 HbS) **[verified]** ([Huang et al. (2022)][huang2022]) |
| ε_r of Hb | **`[unverified — OPN-03 / paywalled SI]`**. Candidates from [§3](04-dielectric-constant-and-boundary.md): 10 or 20; nanopnp default 20 (ruling 5) |
| Surface BCs | **`[unverified — OPN-03 / paywalled SI]`**; Hb is a "solid dielectric block" like the pore. nanopnp: ruling 4 (`n·J_i = 0`, no-slip, ε jump; FR-21) |

This settles [§9](10-gaps-and-ambiguities.md) item 2 in favour of **volumetric smeared charge for the analyte too**. An analyte σ_s
still has no textual support anywhere; keep it off by default.

### 10.4 The force computation — what is and is not stated

Two forces are computed by the solver and summed:

```
F^tot(z_Hb) = F^hd(z_Hb) + F^em(z_Hb)
```

verbatim: *"This produced a detailed description of the ionic and water currents flowing through the
pore, together with the **hydrodynamic (F^hd)** and **electromechanical (F^em)** forces acting on
the Hb molecule"*; *"The sum of these forces … represents the total external force exerted on Hb at
equilibrium."* **[verified]** ([Huang et al. (2022)][huang2022]).

**Critical negative result, checked explicitly:** the strings *"stress tensor"*, *"Maxwell"* and
*"integrated over"* **do not appear anywhere in the main text or captions**. No integral expression,
no integration surface, no COMSOL operator names — that detail lives in the paywalled published SI
**`[unverified — OPN-03 / paywalled SI]`**. Hence:

- **CONFIRMED:** the analyte force comes out of the ePNP-NS solve, split into exactly **two** terms **[verified]** ([Huang et al. (2022)][huang2022]).
- **STRONG INFERENCE (`[unverified — OPN-03 / paywalled SI]`):** "electromechanical force" is COMSOL's own label for its
  **Force Calculation** feature, which integrates the **Maxwell stress tensor over the exterior
  boundaries of the selected domain** — i.e. `F_ele = ∮_Γ(T_E·n)dΓ`, `T_E = εEE − ½ε(E·E)I` of [§4](05-force-computation-the-analytic-model.md),
  over the **Hb surface**; `F^hd = ∮_Γ(T_H·n)dΓ`, `T_H = pI − η[∇u+(∇u)ᵀ]` (the printed sign; nanopnp uses `−pI + 2η sym∇u`,
  [§4](05-force-computation-the-analytic-model.md) *Sign, resolved*), same surface. Matches [§4](05-force-computation-the-analytic-model.md)
  term-for-term and `conclusion.tex`'s insistence on full T_H over Stokes drag.
- **NOT decomposed** into electrophoretic / electro-osmotic / drag. The split is **electromechanical
  vs hydrodynamic** — tensor-native. Do not expect an F_ep/F_eo split from the published curves.
- **Mesh handling: `[unverified — OPN-03 / paywalled SI]`.** No mention of ALE, moving mesh or remeshing; a parametric sweep
  with remesh per z_Hb is likely but unstated.

### 10.5 Force → energy landscape → Brownian dynamics

Verbatim: *"the cumulative integration of F^tot over z yields the potential energy landscape
(ΔU^tot = −∫F^tot dz)"* — a **direct PMF-from-force construction**, the opposite direction from [§5](06-from-energy-landscape-to-rates-no.md),
where the thesis builds energy first and never inverts a force. Then *"1D Brownian dynamics (BD)
simulations … in which thermal fluctuations were added on top of the energy landscapes"*, yielding
*"a current trace, but also a position trace"* — simulated electrophysiology from the PMF **[verified]** ([Huang et al. (2022)][huang2022]). BD
parameters (D, timestep, friction) **`[unverified — OPN-03 / paywalled SI]`**. nanopnp stops at the PMF; Brownian dynamics is
out of scope (ruling 9).

### 10.6 Validation targets (PlyAB + Hb)

| Quantity | Value | Condition |
|---|---|---|
| \|F^em\|, \|F^hd\| | **≈ ±10 pN**, *"closely matched but opposing magnitudes"*; **F^em → *trans* entry, F^hd → *cis* entrance** **[verified]** ([Huang et al. (2022)][huang2022]) | V_b = +50 mV, q_Hb = −4 e |
| F^tot zeros | several; two are minima of ΔU^tot **[verified]** ([Huang et al. (2022)][huang2022]) | same |
| Energy minima | **z_Hb = −2.5 nm** (→ level L₂) and **z_Hb = +5.25 nm** (→ level L₁) **[verified]** ([Huang et al. (2022)][huang2022]) | same |
| Separating maximum | caption prints **z_Hb = −2.5 nm**, which is one of the minima — **apparent typo** **[verified]** ([Huang et al. (2022)][huang2022]); true value **`[unverified — OPN-03 / paywalled SI]`** (plausibly ≈ +2.5 nm) | same |
| Simulated I_res(z) | **100 % → 40 %** on entering the lumen, *"remains stable at 40 % until Hb reaches the cis constriction"* **[verified]** ([Huang et al. (2022)][huang2022]) | same |
| Experimental I_res, L₁ | **18.5 ± 0.4 %** (HbA), **17.6 ± 0.3 %** (HbS) **[verified]** (ChemRxiv preprint SI Table S3, [Huang et al. (2022)][huang2022]) | +50 mV, 300 mM NaCl |
| Experimental I_res, L₂ | **40.2 ± 0.7 %** (HbA), **37.9 ± 0.4 %** (HbS) **[verified]** (main text & ChemRxiv preprint SI Table S2, [Huang et al. (2022)][huang2022]) | same |
| L₂ dwell times τ_D,2 | **1.7 ± 0.5 ms** (HbA), **0.8 ± 0.2 ms** (HbS) **[verified]** ([Huang et al. (2022)][huang2022]) | same |
| Barrier heights (kT), EOF velocity, capture rate, open-pore conductance | **not given numerically in the main text — `[unverified — OPN-03 / paywalled SI]`**; Fig. 2c shows \|U\| heatmaps only | |

Note the near-cancellation `F^em ≈ −F^hd`: the landscape is a **small difference of two ~10 pN
numbers**. Any reimplementation must resolve F^tot to well under 1 pN, which sets the accuracy bar
for both stress integrals — this is the single most important numerical lesson here.

### 10.7 PlyAB geometry (thesis-verified, `nanopores.tex §sec:np:plyab`, `electrostatics.tex`)

| Item | Value |
|---|---|
| PDB (full pore, cryo-EM, Cα only) | **4V2T** ([Lukoyanova et al. (2015)][lukoyanova2015]); monomers **4OEB** (PlyA), **4OEJ** (PlyB) (`nanopores.tex` `fig:nanopores_plyab`; `electrostatics.tex` `sec:elec:methods:molec`) **[verified][^thesis]** |
| Oligomeric state | **13-fold symmetry**, 39 chains, **(BA₂)₁₃** = 26 PlyA + 13 PlyB (`electrostatics.tex` `sec:elec:methods:molec`) **[verified][^thesis]** |
| Mass | **1067 kDa** (thesis caption; ">1000 kDa" in text) (`nanopores.tex` `fig:nanopores_plyab`, `sec:np:plyab`) **[verified][^thesis]** |
| Overall | mushroom, **height 13 nm**, head Ø **22 nm**, stem Ø **9 nm** (`nanopores.tex` `sec:np:plyab`) **[verified][^thesis]** |
| *cis* chamber | conical, **3 nm** high, **10.5 nm** entry Ø (`nanopores.tex` `sec:np:plyab`) **[verified][^thesis]** |
| Constriction | **5.5 nm** Ø at 3 nm depth (`nanopores.tex` `sec:np:plyab`) **[verified][^thesis]** |
| *trans* lumen | cylindrical β-barrel, **10 nm** long, **7.2 nm** Ø (`nanopores.tex` `sec:np:plyab`) **[verified][^thesis]** |
| Interior charge | *"predominantly negatively charged, particularly at the constriction and in the middle of the lumen"* (`nanopores.tex` `sec:np:plyab`) **[verified][^thesis]** |
| Variant simulated in the 2022 paper | **PlyAB-E1** — all-atom homology model. The thesis covers WT, **E2** (`PlyA` C62S/C94S; `PlyB` N26D, N107D, G218R, A328T, C441A, A464V) and **R** (`+ K255E, E260R, E261R, E270R`) (`electrostatics.tex` `sec:elec:methods:molec`) **[verified][^thesis]**. [Huang et al. (2020)][huang2020] (PMC7227020) defines `PlyA-S` (`C62S, C94S`), `PlyB-E1` (`N26D, A328T, A464V`), `PlyB-E2`, and `PlyB-R` **[verified]**; the ChemRxiv preprint SI of [Huang et al. (2022)][huang2022] (p. 15) specifies cysteine-free `PlyAB-E1` (`PlyA-S` + `PlyB-E1` with `C441A`) for Hb experiments **[verified]**. Whether the published *Angew. Chem.* SI homology model retained `C441A` is **`[unverified — OPN-03 / paywalled SI]`**. |
| Net charge of pore | **`[unverified — OPN-03 / paywalled SI]`** (no number in main text or thesis) |

Homology pipeline (thesis `electrostatics.tex §sec:elec:methods:molec`, marked "adapted from
[Huang et al. (2020)][huang2020]" — i.e. the same pipeline the 2022 paper used): PyMOL `align` of the soluble monomers
onto the cryo-EM Cα's → MODELLER `automodel` → Flex-EM annealing → symmetry-constrained MDFF (NAMD, [Phillips et al. (2005)][phillips2005]) **[verified][^thesis]**.

### 10.8 Still unknown (needs the SI, or the author)

1. **Explicit force integrals and integration surface** — [§10.4](#104-the-force-computation-what-is-and-is-not-stated) is inference, not quotation **`[unverified — OPN-03 / paywalled SI]`**.
2. **ε_r of Hb** and the Hb-surface BCs; **mesh strategy per z_Hb** (remesh vs ALE) **`[unverified — OPN-03 / paywalled SI]`**.
3. **Barrier heights in kT**, BD parameters, EOF velocities, capture rates, open-pore conductance, and true separating maximum `z_Hb` **`[unverified — OPN-03 / paywalled SI]`**.
4. **Net charge of PlyAB-E1 pore** and whether the published 2022 SI homology model retained `C441A` **`[unverified — OPN-03 / paywalled SI]`**.
5. Which corrections (`knowledge/01-physics-epnpns/index.md`) were active, notably ε_r,f^c(⟨c⟩) **`[unverified — OPN-03 / paywalled SI]`**.
6. Remaining unreachable documents: the published *Angew. Chem.* SI of [Huang et al. (2022)][huang2022] and the SI (`nl0c00877_si_001.pdf`) of the companion paper [Huang et al. (2020)][huang2020] (main text retrieved via PMC7227020) **`[unverified — OPN-03 / paywalled SI]`**.

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`. `nanopores.tex` = `chapters/nanopores/nanopores.tex`, `electrostatics.tex` = `chapters/electrostatics/electrostatics.tex`, `conclusion.tex` = `chapters/conclusion/conclusion.tex`; `Lnnn` is the line in that commit.

<!-- bibliography-refs:start -->
[huang2020]: ../../docs/reference/bibliography.md#huang2020
[huang2022]: ../../docs/reference/bibliography.md#huang2022
[lukoyanova2015]: ../../docs/reference/bibliography.md#lukoyanova2015
[park2006]: ../../docs/reference/bibliography.md#park2006
[phillips2005]: ../../docs/reference/bibliography.md#phillips2005
[willems2019]: ../../docs/reference/bibliography.md#willems2019
[willems2020]: ../../docs/reference/bibliography.md#willems2020
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->
