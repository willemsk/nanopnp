---
type: Glossary
title: 8. Glossary
description: "Glossary of nanopore and electrophysiology terms: BNP, PFT, TMD, cis and trans, lumen, constriction, vestibule and more."
tags:
- biology
- glossary
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 8. Glossary

| Term | Meaning |
|---|---|
| **BNP / SSNP** | biological / solid-state nanopore |
| **PFT** | pore-forming toxin; α- or β-, after the TMD fold |
| **TMD** | transmembrane domain |
| **monomer / protomer** | soluble form / same chain in the assembled pore |
| **cis / trans** | reservoirs; cis is grounded and receives the protein, trans carries the bias |
| **lumen** | the wide interior chamber of a pore |
| **constriction** | narrowest point; usually dominates conductance and selectivity |
| **vestibule** | αHL's cis chamber |
| **open pore current `I_open`** | baseline current with no analyte |
| **blockade / residual current** | current while an analyte occupies the pore, usually as a fraction of `I_open` |
| **dwell time** | duration of one blockade |
| **translocation** | analyte passes through, cis → trans |
| **resistive-pulse sensing** | detection by transient conductance changes |
| **I–V curve** | current vs applied bias |
| **ICR**, α | ionic current rectification, `G(+V)/G(-V)` |
| **EDL / EOF / EP / EO / DEP** | electrical double layer / electro-osmotic flow / electrophoretic / electro-osmotic / dielectrophoretic |
| **GHK** | Goldman–Hodgkin–Katz equation ([Goldman (1943)][goldman1943]; [Hodgkin & Katz (1949)][hodgkin1949]), converts reversal potential to permeability ratio |
| **transport number `t_i`** | fraction of current carried by species i |
| **DPhPC** | 1,2-diphytanoyl-*sn*-glycero-3-phosphocholine, the bilayer lipid |
| **MOPS** | 4-morpholinepropanesulfonic acid, the buffer |
| **SM** | sphingomyelin; a structural component of the FraC pore |
| **MACPF** | membrane attack complex/perforin-like fold (PlyB) |
| **PDB / PQR** | structure file / structure + per-atom charge and radius |
| **PDB2PQR, PROPKA, DelPhiPKa** | assign protonation states and pKa values ([Dolinsky et al. (2004)][dolinsky2004]; [Olsson et al. (2011)][olsson2011]) |
| **APBS** | Adaptive Poisson-Boltzmann Solver ([Baker et al. (2001)][baker2001]) |
| **CHARMM36 / PARSE** | force fields supplying partial charges and radii ([Best et al. (2012)][best2012]) |
| **VMD / NAMD** | molecular visualisation ([Humphrey et al. (1996)][humphrey1996]) / MD engine ([Phillips et al. (2005)][phillips2005]) |
| **cryo-EM, MDFF** | electron microscopy, MD flexible fitting into an EM map |
| **ssDNA / dsDNA / bp** | single-/double-stranded DNA / base pair |
| **ClyA-AS** | stabilised ClyA variant used throughout; **not** wild type |
| **WtFraC / ReFraC** | wild-type FraC / D10R-K159E charge-reversal variant |
| **PlyAB-E2 / -R** | stabilised PlyAB variants; -R has a reversed-charge constriction |

Project shorthands: `knowledge/00-orientation/07-glossary.md`.

<!-- bibliography-refs:start -->
[baker2001]: ../../docs/reference/bibliography.md#baker2001
[best2012]: ../../docs/reference/bibliography.md#best2012
[dolinsky2004]: ../../docs/reference/bibliography.md#dolinsky2004
[goldman1943]: ../../docs/reference/bibliography.md#goldman1943
[hodgkin1949]: ../../docs/reference/bibliography.md#hodgkin1949
[humphrey1996]: ../../docs/reference/bibliography.md#humphrey1996
[olsson2011]: ../../docs/reference/bibliography.md#olsson2011
[phillips2005]: ../../docs/reference/bibliography.md#phillips2005
<!-- bibliography-refs:end -->
