---
type: Specification
title: "12. References"
description: "Lists the normative sources, numerical methods, software and standards cited by the specification."
---

## 12. References

Full bibliographic details, DOIs, open-access links, and BibTeX entries live in the unified
[Bibliography](../docs/reference/bibliography.md) (generated from
[`bibliography/references.yaml`](../bibliography/references.yaml) and exported to
[`bibliography/references.bib`](../bibliography/references.bib)).

### 12.1 Normative sources

- [Willems et al. (2020)][willems2020] — primary ePNP-NS framework paper (*Nanoscale* **12**,
  16775–16795), with open-access bioRxiv preprint and electronic supplementary information (COMSOL
  implementation detail and correction coefficients, pp. 4–5).
- [Willems (2021)][willems2021thesis] — PhD thesis (KU Leuven; CC-BY-4.0), chs. 5–6 (arXiv deposit
  and LaTeX source repository).
- [Willems (2020)][willems2020comsol] — COMSOL model report `npgrid_clya_v8_NaCl_report.mph`
  (COMSOL 5.4 build 388, 22 May 2020, 162 pp.; Appendix B).
- [Mueller et al. (2009)][mueller2009] — crystal structure of the dodecameric ClyA toxin pore
  ([PDB 2WCD](https://www.rcsb.org/structure/2WCD)).
- [Willems et al. (2019)][willems2019] — electrophoretic trapping of a single protein inside ClyA
  (*ACS Nano* **13**, 9980–9992; previously misattributed under Huang *et al.*).
- [Huang et al. (2020)][huang2020] — electro-osmotic vortices and folded-protein capture in PlyAB
  nanopores (*Nano Lett.* **20**, 3819–3827).
- [Huang et al. (2022)][huang2022] — PlyAB continuum force and potential-of-mean-force computation
  (*Angew. Chem. Int. Ed.* **61**, e202206227).
- [Li et al. (2013)][li2013] — smooth macromolecular dielectric function for proteins in DelPhi
  (*J. Chem. Theory Comput.* **9**, 2126–2136).

### 12.2 Numerical methods

- [Mitscha-Baude et al. (2017)][mitschabaude2017] — adaptive and iterative finite-element methods
  for PNP–Stokes nanopore equations (code:
  [mitschabaude/nanopores](https://github.com/mitschabaude/nanopores), MIT).
- [Metti et al. (2016)][metti2016] — energetically stable discretisations for charge transport and
  electrokinetic models.
- [Chaudhry et al. (2014)][chaudhry2014] — stabilised finite-element method for modified
  Poisson–Nernst–Planck equations in nanopores.
- [Hughes et al. (2000)][hughes2000] — local conservation in the continuous Galerkin method.
- [Becker & Rannacher (2001)][becker2001] — optimal-control *a posteriori* error estimation in
  finite-element methods.
- [Bank & Rose (1981)][bank1981] — globally convergent damped Newton methods.
- [Kelley & Keyes (1998)][kelley1998] — convergence analysis of pseudo-transient continuation.
- [Bazant et al. (2005)][bazant2005] — 1D Poisson–Nernst–Planck limiting-current analysis.
- [Rice & Whitehead (1965)][rice1965] — electro-osmotic flow in a narrow cylindrical capillary.
- [Hall (1975)][hall1975] — access resistance of a small circular pore.

### 12.3 Software

- [Betteridge et al. (2024)][betteridge2024] — ngsPETSc coupling between Netgen/NGSolve and PETSc.
- [NGSolve/Netgen](https://ngsolve.org/) (LGPL-2.1) ·
  [DOLFINx](https://github.com/FEniCS/dolfinx) (LGPL-3) ·
  [EchemFEM](https://github.com/LLNL/echemfem) (MIT) · [Gmsh](https://gmsh.info) (GPLv2+)
- [MDAnalysis](https://docs.mdanalysis.org/) (LGPLv3) ·
  [GridDataFormats](https://github.com/MDAnalysis/GridDataFormats) ·
  [mdahole2](https://github.com/MDAnalysis/mdahole2)
- [PDB2PQR](https://github.com/Electrostatics/pdb2pqr) (BSD) ·
  [PROPKA3](https://github.com/jensengroup/propka) ·
  [APBS](https://github.com/Electrostatics/apbs) (BSD-3)
- [scikit-image](https://scikit-image.org/) · [Shapely](https://shapely.readthedocs.io/) ·
  [meshio](https://pypi.org/project/meshio/)

### 12.4 Standards

- [ISO/IEC/IEEE 29148:2018][iso29148] — requirements engineering; structure of §§1–3.
- [IEEE Std 1016-2009][ieee1016] — software design descriptions; structure of §5.
- [IEEE Std 1012-2016][ieee1012] — system, software, and hardware verification and validation;
  structure of §7.
- [IETF RFC 2119][rfc2119] — requirement-level keywords; §1.5.

---

<!-- bibliography-refs:start -->
[bank1981]: ../docs/reference/bibliography.md#bank1981
[bazant2005]: ../docs/reference/bibliography.md#bazant2005
[becker2001]: ../docs/reference/bibliography.md#becker2001
[betteridge2024]: ../docs/reference/bibliography.md#betteridge2024
[chaudhry2014]: ../docs/reference/bibliography.md#chaudhry2014
[hall1975]: ../docs/reference/bibliography.md#hall1975
[huang2020]: ../docs/reference/bibliography.md#huang2020
[huang2022]: ../docs/reference/bibliography.md#huang2022
[hughes2000]: ../docs/reference/bibliography.md#hughes2000
[ieee1012]: ../docs/reference/bibliography.md#ieee1012
[ieee1016]: ../docs/reference/bibliography.md#ieee1016
[iso29148]: ../docs/reference/bibliography.md#iso29148
[kelley1998]: ../docs/reference/bibliography.md#kelley1998
[li2013]: ../docs/reference/bibliography.md#li2013
[metti2016]: ../docs/reference/bibliography.md#metti2016
[mitschabaude2017]: ../docs/reference/bibliography.md#mitschabaude2017
[mueller2009]: ../docs/reference/bibliography.md#mueller2009
[rfc2119]: ../docs/reference/bibliography.md#rfc2119
[rice1965]: ../docs/reference/bibliography.md#rice1965
[willems2019]: ../docs/reference/bibliography.md#willems2019
[willems2020]: ../docs/reference/bibliography.md#willems2020
[willems2020comsol]: ../docs/reference/bibliography.md#willems2020comsol
[willems2021thesis]: ../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->
