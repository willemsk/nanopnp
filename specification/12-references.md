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
- [Taylor & Hood (1973)][taylor1973] — inf-sup stable P2/P1 velocity–pressure finite-element pair.
- [Boffi, Brezzi & Fortin (2013)][boffi2013] — mixed finite-element stability theory and Stokes
  Schur-complement preconditioning.
- [Mercier & Raugel (1982)][mercier1982] — weighted Sobolev space `H¹_1(Ω)` finite-element analysis
  for axisymmetric elliptic problems.
- [Bernardi, Dauge & Maday (1999)][bernardi1999] — weighted Sobolev spaces and regularity for
  axisymmetric elliptic and Stokes operators.
- [Slotboom (1973)][slotboom1973] — exponential Slotboom change of variables for drift-diffusion
  equations (rejected in NUM-02).
- [Brooks & Hughes (1982)][brooks1982] — streamline-upwind/Petrov–Galerkin (SUPG) stabilisation.
- [Galeão & Dutra do Carmo (1988)][galeao1988] — consistent approximate upwind (CAU) crosswind
  Petrov–Galerkin stabilisation family.
- [Dutra do Carmo & Galeão (1991)][docarmo1991] — feedback Petrov–Galerkin crosswind-diffusion
  family referenced by COMSOL's Do Carmo and Galeão setting.
- [Hughes, Franca & Balestra (1986)][hughes1986] — pressure-stabilising Petrov–Galerkin (PSPG)
  formulation for equal-order Stokes elements.
- [Shakib, Hughes & Johan (1991)][shakib1991] — Shakib intrinsic-time stabilisation parameter
  `τ_m` for the flow GLS/PSPG operator.
- [Gummel (1964)][gummel1964] — segregated Gummel fixed-point map with linearised screening.
- [Roache (1994)][roache1994] — Grid Convergence Index (GCI) error-bar safety factors.
- [Celik et al. (2008)][celik2008] — non-uniform grid Richardson extrapolation and apparent-order
  procedure.
- [Varadhan (1967)][varadhan1967] — short-time heat-kernel / screened-Poisson distance identity.
- [Douglas & Peucker (1973)][douglas1973] — polyline simplification algorithm used in contour
  extraction.
- [Taubin (1995)][taubin1995] — shrinkage-free two-pass `λ–μ` smoothing operator for nanopore
  contours.
- [Schenk & Gärtner (2004)][schenk2004] — PARDISO parallel sparse direct solver used in the
  reference COMSOL workflow.

### 12.3 Software

- [Betteridge et al. (2024)][betteridge2024] — ngsPETSc coupling between Netgen/NGSolve and PETSc.
- [Řehoř & Hale (2024)][rehor2024] — FEniCSx-pctools automated nested PETSc block preconditioning.
- [NGSolve/Netgen](https://ngsolve.org/) (LGPL-2.1) ·
  [DOLFINx](https://github.com/FEniCS/dolfinx) (LGPL-3) ·
  [EchemFEM](https://github.com/LLNL/echemfem) (MIT) · [Gmsh](https://gmsh.info) (GPLv2+)
- [MDAnalysis](https://docs.mdanalysis.org/) (LGPLv3; [Michaud-Agrawal et al. (2011)][michaudagrawal2011]) ·
  [GridDataFormats](https://github.com/MDAnalysis/GridDataFormats) ·
  [mdahole2](https://github.com/MDAnalysis/mdahole2) (HOLE algorithm, [Smart et al. (1996)][smart1996])
- [PDB2PQR](https://github.com/Electrostatics/pdb2pqr) (BSD; [Dolinsky et al. (2004)][dolinsky2004]) ·
  [PROPKA3](https://github.com/jensengroup/propka) ([Olsson et al. (2011)][olsson2011]) ·
  [APBS](https://github.com/Electrostatics/apbs) (BSD-3; [Baker et al. (2001)][baker2001]; [Jurrus et al. (2018)][jurrus2018]) ·
  APBSmem (`draw_membrane2`, [Callenberg et al. (2010)][callenberg2010])
- [NAMD](https://www.ks.uiuc.edu/Research/namd/) ([Phillips et al. (2005)][phillips2005]) ·
  [VMD](https://www.ks.uiuc.edu/Research/vmd/) ([Humphrey et al. (1996)][humphrey1996])
- [scikit-image](https://scikit-image.org/) · [Shapely](https://shapely.readthedocs.io/) ·
  [meshio](https://pypi.org/project/meshio/)

### 12.4 Standards

- [ISO/IEC/IEEE 29148:2018][iso29148] — requirements engineering; structure of §§1–3.
- [IEEE Std 1016-2009][ieee1016] — software design descriptions; structure of §5.
- [IEEE Std 1012-2016][ieee1012] — system, software, and hardware verification and validation;
  structure of §7.
- [IETF RFC 2119][rfc2119] — requirement-level keywords; §1.5.

### 12.5 Electrolyte and electrokinetic physics

- [Bikerman (1942)][bikerman1942] — lattice-gas steric exclusion in electrical double layers.
- [Borukhov et al. (1997)][borukhov1997] — steric modified Poisson–Boltzmann free-energy model.
- [Kilic et al. (2007)][kilic2007] — dynamic modified Poisson–Nernst–Planck equations for
  concentrated electrolytes.
- [Bazant et al. (2009)][bazant2009] — review of steric and dielectric effects in concentrated
  electrokinetics.
- [Lu & Zhou (2011)][lu2011] — asymmetric ion-size steric prefactor in modified PNP equations.
- [Gavish & Promislow (2016)][gavish2016] — Langevin-type dielectric decrement law and NaCl
  parameters used in the reference model.
- [Buchner et al. (1999)][buchner1999] — experimental aqueous NaCl permittivity dataset behind the
  unused alternative fit.
- [Ben-Yaakov et al. (2011)][benyaakov2011] — variational chemical-potential contribution from
  dielectric decrement.
- [Zhao & Zhai (2013)][zhao2013] — paired Korteweg–Helmholtz body force and dielectric-decrement
  ion-flux term.
- [Landau, Lifshitz & Pitaevskii (1984)][landau1984] — Maxwell stress tensor and ponderomotive
  body-force identity.
- [Gramse et al. (2013)][gramse2013] — dielectric constant of DPPC supported lipid bilayers
  (adopted for DPhPC in the reference model).
- [Mills & Lobo (1989)][mills1989] — self-diffusion data for aqueous NaCl.
- [Bianchi et al. (1989)][bianchi1989] — infinite-dilution ionic mobilities and transport numbers
  for aqueous NaCl.
- [Jones & Dole (1929)][jones1929] — classical Jones–Dole electrolyte viscosity law.
- [Zhang & Han (1996)][zhang1996] — extended Jones–Dole viscosity form, pure-water viscosity, and
  solution density at 298.15 K (previously misattributed to `Hai-Lang 1996`).
- [Simakov & Kurnikova (2010)][simakov2010] — exponential wall-distance diffusivity attenuation
  fitted to MD data.
- [Makarov et al. (1998)][makarov1998] — MD solvent-diffusion profile underlying the wall fit.
- [Noskov et al. (2004)][noskov2004] — hydrodynamic pore-radius diffusivity reduction omitted from
  the default model.
- [Pederson et al. (2015)][pederson2015] — clamped wall-distance diffusivity model contrasted
  against the shifted-offset reference form.
- [Pronk et al. (2014)][pronk2014] — MD interfacial viscosity data underlying the inverted viscosity
  wall fit.
- [Rigo et al. (2019)][rigo2019] — sub-nanometre pore conduction experiments motivating the shifted
  wall offset.
- [Axelsson et al. (2015)][axelsson2015] — variable-density, variable-viscosity Navier–Stokes
  formulation cited by the reference model (non-diffusive density transport).
- [Landau & Lifshitz (1987)][landau1987] — continuum mass conservation, Cauchy stress tensor, and
  Navier–Stokes equations for variable-density viscous mixtures.
- [Dreyer, Guhlke & Müller (2013)][dreyer2013] — total mass conservation and barycentric momentum
  balance for diffusive charged electrolyte mixtures.
- [Planck (1890)][planck1890] — classical liquid-junction potential theory for binary electrolytes.
- [Goldman (1943)][goldman1943] · [Hodgkin & Katz (1949)][hodgkin1949] — Goldman–Hodgkin–Katz
  reversal-potential equation for permeability ratios.
- [von Helmholtz (1879)][helmholtz1879] · [Smoluchowski (1903)][smoluchowski1903] ·
  [Hückel (1924)][huckel1924] · [Henry (1931)][henry1931] — classical electro-osmotic slip and
  electrophoretic mobility limits.
- [Ohshima (1994)][ohshima1994] — closed-form interpolation formula for Henry's electrophoretic
  retardation function.
- [Happel & Brenner (1983)][happel1983] — exact Stokes flow past a sphere and leading-order
  concentric spherical container wall-correction factor `1 + (9/4)(a/b) + O((a/b)²)`.
- [Gouy (1910)][gouy1910] · [Chapman (1913)][chapman1913] · [Stern (1924)][stern1924] ·
  [Debye & Hückel (1923)][debye1923] · [Grahame (1947)][grahame1947] — classical electrical
  double-layer, Debye screening, and surface-charge-to-potential theory.
- [Bazant, Thornton & Ajdari (2004)][bazant2004] — double-layer charging and relaxation timescales.
- [Sharp & Honig (1990)][sharp1990] — variational electrostatic free-energy functional for the
  nonlinear Poisson–Boltzmann equation.
- [Delgado et al. (2007)][delgado2007] — IUPAC definitions of zeta potential, shear plane,
  electro-osmosis, and electrophoresis.
- [Siwy (2006)][siwy2006] · [Daiguji, Oka & Shirono (2005)][daiguji2005] — mechanisms of ionic
  current rectification in charged nanopores and nanochannels.
- [Schoch, Han & Renaud (2008)][schoch2008] — review of nanofluidic electrokinetics and confinement.
- [Kramers (1940)][kramers1940] — barrier-escape rate theory contrasted against the Arrhenius
  model used in ClyA trapping.
- [Jorgensen et al. (1983)][jorgensen1983] — TIP3P explicit water model used in ClyA-AS MD.
- [Beglov & Roux (1994)][beglov1994] — solvent boundary potential and CHARMM ion parameters noted
  in the MD provenance gap.

### 12.6 Nanopore structures and experimental biology

- [Song et al. (1996)][song1996] — crystal structure of heptameric α-haemolysin (PDB `7AHL`).
- [Wallace et al. (2000)][wallace2000] — soluble ClyA monomer crystal structure (PDB `1QOY`).
- [Peng et al. (2019)][peng2019] — cryo-EM structures of ClyA oligomers (including PDB `6MRT`).
- [Soskine et al. (2012)][soskine2012] — engineered ClyA nanopore capture of folded proteins.
- [Soskine et al. (2013)][soskine2013] — directed evolution of ClyA-AS and oligomeric types I–III.
- [Franceschini et al. (2016)][franceschini2016] — ClyA-RR engineering, APBS lumen potentials at
  150 mM NaCl, and reversal-potential selectivity measurements.
- [Tanaka et al. (2015)][tanaka2015] — crystal structure of octameric FraC with sphingomyelin
  (PDB `4TSY`).
- [Huang et al. (2017)][huang2017] — electro-osmotic sensing in WtFraC and ReFraC nanopores.
- [Huang et al. (2019)][huang2019] — sub-stoichiometric FraC oligomers (6-, 7-, and 8-mers).
- [Lukoyanova et al. (2015)][lukoyanova2015] — cryo-EM pore model (PDB `4V2T`) and monomer crystal
  structures (PDB `4OEB`, `4OEJ`) of pleurotolysin AB (PlyAB).
- [Faller et al. (2004)][faller2004] — crystal structure of octameric MspA (PDB `1UUN`, ~1.2 nm
  constriction).
- [Iacovache et al. (2016)][iacovache2016] — cryo-EM structure of heptameric aerolysin (PDB `5JZT`).
- [Goyal et al. (2014)][goyal2014] — crystal structure of nonameric CsgG (PDB `4UV3`, 0.9 nm
  constriction).
- [Montal & Mueller (1972)][montal1972] — solvent-free planar lipid bilayer folding method.
- [Hille (2001)][hille2001] — standard reference monograph on single-channel electrophysiology.
- [Best et al. (2012)][best2012] — CHARMM36 all-atom protein force field and atomic radii.
- [Park et al. (2006)][park2006] — human haemoglobin A crystal structure (PDB `2DN1`).

---

<!-- bibliography-refs:start -->
[axelsson2015]: ../docs/reference/bibliography.md#axelsson2015
[baker2001]: ../docs/reference/bibliography.md#baker2001
[bank1981]: ../docs/reference/bibliography.md#bank1981
[bazant2004]: ../docs/reference/bibliography.md#bazant2004
[bazant2005]: ../docs/reference/bibliography.md#bazant2005
[bazant2009]: ../docs/reference/bibliography.md#bazant2009
[becker2001]: ../docs/reference/bibliography.md#becker2001
[beglov1994]: ../docs/reference/bibliography.md#beglov1994
[benyaakov2011]: ../docs/reference/bibliography.md#benyaakov2011
[bernardi1999]: ../docs/reference/bibliography.md#bernardi1999
[best2012]: ../docs/reference/bibliography.md#best2012
[betteridge2024]: ../docs/reference/bibliography.md#betteridge2024
[bianchi1989]: ../docs/reference/bibliography.md#bianchi1989
[bikerman1942]: ../docs/reference/bibliography.md#bikerman1942
[boffi2013]: ../docs/reference/bibliography.md#boffi2013
[borukhov1997]: ../docs/reference/bibliography.md#borukhov1997
[brooks1982]: ../docs/reference/bibliography.md#brooks1982
[buchner1999]: ../docs/reference/bibliography.md#buchner1999
[callenberg2010]: ../docs/reference/bibliography.md#callenberg2010
[celik2008]: ../docs/reference/bibliography.md#celik2008
[chapman1913]: ../docs/reference/bibliography.md#chapman1913
[chaudhry2014]: ../docs/reference/bibliography.md#chaudhry2014
[daiguji2005]: ../docs/reference/bibliography.md#daiguji2005
[debye1923]: ../docs/reference/bibliography.md#debye1923
[delgado2007]: ../docs/reference/bibliography.md#delgado2007
[docarmo1991]: ../docs/reference/bibliography.md#docarmo1991
[dolinsky2004]: ../docs/reference/bibliography.md#dolinsky2004
[douglas1973]: ../docs/reference/bibliography.md#douglas1973
[dreyer2013]: ../docs/reference/bibliography.md#dreyer2013
[faller2004]: ../docs/reference/bibliography.md#faller2004
[franceschini2016]: ../docs/reference/bibliography.md#franceschini2016
[galeao1988]: ../docs/reference/bibliography.md#galeao1988
[gavish2016]: ../docs/reference/bibliography.md#gavish2016
[goldman1943]: ../docs/reference/bibliography.md#goldman1943
[gouy1910]: ../docs/reference/bibliography.md#gouy1910
[goyal2014]: ../docs/reference/bibliography.md#goyal2014
[grahame1947]: ../docs/reference/bibliography.md#grahame1947
[gramse2013]: ../docs/reference/bibliography.md#gramse2013
[gummel1964]: ../docs/reference/bibliography.md#gummel1964
[hall1975]: ../docs/reference/bibliography.md#hall1975
[happel1983]: ../docs/reference/bibliography.md#happel1983
[helmholtz1879]: ../docs/reference/bibliography.md#helmholtz1879
[henry1931]: ../docs/reference/bibliography.md#henry1931
[hille2001]: ../docs/reference/bibliography.md#hille2001
[hodgkin1949]: ../docs/reference/bibliography.md#hodgkin1949
[huang2017]: ../docs/reference/bibliography.md#huang2017
[huang2019]: ../docs/reference/bibliography.md#huang2019
[huang2020]: ../docs/reference/bibliography.md#huang2020
[huang2022]: ../docs/reference/bibliography.md#huang2022
[huckel1924]: ../docs/reference/bibliography.md#huckel1924
[hughes1986]: ../docs/reference/bibliography.md#hughes1986
[hughes2000]: ../docs/reference/bibliography.md#hughes2000
[humphrey1996]: ../docs/reference/bibliography.md#humphrey1996
[iacovache2016]: ../docs/reference/bibliography.md#iacovache2016
[ieee1012]: ../docs/reference/bibliography.md#ieee1012
[ieee1016]: ../docs/reference/bibliography.md#ieee1016
[iso29148]: ../docs/reference/bibliography.md#iso29148
[jones1929]: ../docs/reference/bibliography.md#jones1929
[jorgensen1983]: ../docs/reference/bibliography.md#jorgensen1983
[jurrus2018]: ../docs/reference/bibliography.md#jurrus2018
[kelley1998]: ../docs/reference/bibliography.md#kelley1998
[kilic2007]: ../docs/reference/bibliography.md#kilic2007
[kramers1940]: ../docs/reference/bibliography.md#kramers1940
[landau1984]: ../docs/reference/bibliography.md#landau1984
[landau1987]: ../docs/reference/bibliography.md#landau1987
[li2013]: ../docs/reference/bibliography.md#li2013
[lu2011]: ../docs/reference/bibliography.md#lu2011
[lukoyanova2015]: ../docs/reference/bibliography.md#lukoyanova2015
[makarov1998]: ../docs/reference/bibliography.md#makarov1998
[mercier1982]: ../docs/reference/bibliography.md#mercier1982
[metti2016]: ../docs/reference/bibliography.md#metti2016
[michaudagrawal2011]: ../docs/reference/bibliography.md#michaudagrawal2011
[mills1989]: ../docs/reference/bibliography.md#mills1989
[mitschabaude2017]: ../docs/reference/bibliography.md#mitschabaude2017
[montal1972]: ../docs/reference/bibliography.md#montal1972
[mueller2009]: ../docs/reference/bibliography.md#mueller2009
[noskov2004]: ../docs/reference/bibliography.md#noskov2004
[ohshima1994]: ../docs/reference/bibliography.md#ohshima1994
[olsson2011]: ../docs/reference/bibliography.md#olsson2011
[park2006]: ../docs/reference/bibliography.md#park2006
[pederson2015]: ../docs/reference/bibliography.md#pederson2015
[peng2019]: ../docs/reference/bibliography.md#peng2019
[phillips2005]: ../docs/reference/bibliography.md#phillips2005
[planck1890]: ../docs/reference/bibliography.md#planck1890
[pronk2014]: ../docs/reference/bibliography.md#pronk2014
[rehor2024]: ../docs/reference/bibliography.md#rehor2024
[rfc2119]: ../docs/reference/bibliography.md#rfc2119
[rice1965]: ../docs/reference/bibliography.md#rice1965
[rigo2019]: ../docs/reference/bibliography.md#rigo2019
[roache1994]: ../docs/reference/bibliography.md#roache1994
[schenk2004]: ../docs/reference/bibliography.md#schenk2004
[schoch2008]: ../docs/reference/bibliography.md#schoch2008
[shakib1991]: ../docs/reference/bibliography.md#shakib1991
[sharp1990]: ../docs/reference/bibliography.md#sharp1990
[simakov2010]: ../docs/reference/bibliography.md#simakov2010
[siwy2006]: ../docs/reference/bibliography.md#siwy2006
[slotboom1973]: ../docs/reference/bibliography.md#slotboom1973
[smart1996]: ../docs/reference/bibliography.md#smart1996
[smoluchowski1903]: ../docs/reference/bibliography.md#smoluchowski1903
[song1996]: ../docs/reference/bibliography.md#song1996
[soskine2012]: ../docs/reference/bibliography.md#soskine2012
[soskine2013]: ../docs/reference/bibliography.md#soskine2013
[stern1924]: ../docs/reference/bibliography.md#stern1924
[tanaka2015]: ../docs/reference/bibliography.md#tanaka2015
[taubin1995]: ../docs/reference/bibliography.md#taubin1995
[taylor1973]: ../docs/reference/bibliography.md#taylor1973
[varadhan1967]: ../docs/reference/bibliography.md#varadhan1967
[wallace2000]: ../docs/reference/bibliography.md#wallace2000
[willems2019]: ../docs/reference/bibliography.md#willems2019
[willems2020]: ../docs/reference/bibliography.md#willems2020
[willems2020comsol]: ../docs/reference/bibliography.md#willems2020comsol
[willems2021thesis]: ../docs/reference/bibliography.md#willems2021thesis
[zhang1996]: ../docs/reference/bibliography.md#zhang1996
[zhao2013]: ../docs/reference/bibliography.md#zhao2013
<!-- bibliography-refs:end -->
