---
type: Domain
title: 2. The pores that appear in this work
description: "αHL, ClyA, FraC, PlyAB, MspA, aerolysin and CsgG: class, oligomer, shape, interior, charge and PDB entry."
tags:
- biology
- domain
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 2. The pores that appear in this work

| Pore | Class | Oligomer | Mass | Overall shape | Interior | Charge / selectivity | PDB |
|---|---|---|---|---|---|---|---|
| **αHL** (α-haemolysin, *S. aureus*) | β-PFT | **7** (>90% heptamer) | 232 kDa | mushroom, 11 nm tall × 10 nm wide; 4 nm β-barrel stem | cis vestibule 3.5 nm entry × 5 nm; 6 nm long × 2 nm channel; **1.6 nm constriction** (Glu111/Lys147) | balanced; slightly **anion**-selective | 7AHL (pore, [Song et al. (1996)][song1996]), 4YHD (monomer, 33 kDa) |
| **ClyA** (cytolysin A, *E. coli* / *S. typhi*) | α-PFT | **12** (also 13, 14) | 408 kDa | cylinder, 14 nm tall × 11 nm outer | cis lumen ⌀5.5 nm × 10 nm; trans constriction ⌀3.6 nm × 4 nm | **−60 e** at pH 7.5, mostly on interior walls; **cation**-selective | 2WCD (*E. coli* 12-mer, [Mueller et al. (2009)][mueller2009]), 6MRT ([Peng et al. (2019)][peng2019]), 1QOY (monomer, 34 kDa, [Wallace et al. (2000)][wallace2000]) |
| **FraC** (fragaceatoxin C, *A. fragacea*) | α-PFT | **8** (also 7, 6) | 176 kDa | funnel, 7 nm tall; outer ⌀11 nm (cis) / 3.5 nm (trans) | ⌀6 nm cis → **1.6 nm trans constriction** | negative interior, esp. constriction; **cation**-selective | 4TSY (with 3 sphingomyelins/protomer, [Tanaka et al. (2015)][tanaka2015]), 3VWI (monomer, 20 kDa) |
| **PlyAB** (pleurotolysin AB, *P. ostreatus*) | β-PFT, MACPF | **13** subunits, each (PlyA)₂·PlyB → 39 chains | 1067 kDa | mushroom, 13 nm tall; head ⌀22 nm, stem ⌀9 nm | cis entry ⌀10.5 nm → **5.5 nm constriction** at 3 nm depth → lumen ⌀7.2 nm × 10 nm | predominantly negative | 4V2T (Cα only), 4OEB/4OEJ (monomers) ([Lukoyanova et al. (2015)][lukoyanova2015]) |
| **MspA** (*M. smegmatis* porin A) | β-barrel porin | octameric **[verified]** (abstract / PDB `1UUN`; [Faller et al. (2004)][faller2004]) | — | — | ~1.2 nm constriction **[verified]** (abstract / PDB `1UUN`; [Faller et al. (2004)][faller2004]) | — | 1UUN ([Faller et al. (2004)][faller2004]) |
| **Aerolysin** (AeL, *A. hydrophila*) | β-PFT | heptameric **[verified]** ([Iacovache et al. (2016)][iacovache2016]) | — | — | — | — | 5JZT ([Iacovache et al. (2016)][iacovache2016]) |
| **CsgG** (*E. coli*) | β-barrel | nonameric **[verified]** ([Goyal et al. (2014)][goyal2014]) | — | — | 0.9 nm constriction **[verified]** ([Goyal et al. (2014)][goyal2014]) | — | 4UV3 ([Goyal et al. (2014)][goyal2014]) |

The thesis gives no dimensions for MspA, aerolysin or CsgG; it cites MspA and CsgG as the pores behind
commercial DNA sequencing **[verified][^thesis]**. Primary structures establish octameric MspA with a
~1.2 nm constriction (PDB `1UUN`, abstract/metadata only — paper paywalled; [Faller et al. (2004)][faller2004]), heptameric aerolysin (PDB
`5JZT`, [Iacovache et al. (2016)][iacovache2016]), and nonameric CsgG with a 0.9 nm constriction
(PDB `4UV3`, [Goyal et al. (2014)][goyal2014]). Sub-stoichiometries matter: FraC 8/7/6-mers have constrictions of 1.6 / 1.1 /
0.84 nm ([Huang et al. (2019)][huang2019]); ClyA Type I/II/III (12/13/14-mer) have 3.3–4.0 / 3.7–4.4 / 4.2–5.2 nm ([Soskine et al. (2013)][soskine2013]); PlyAB is 75% 13-mer **[verified][^thesis]**.
**Any simulation must state which oligomer it models.**

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`; the `.tex` file and label beside each claim locate it.

<!-- bibliography-refs:start -->
[faller2004]: ../../docs/reference/bibliography.md#faller2004
[goyal2014]: ../../docs/reference/bibliography.md#goyal2014
[huang2019]: ../../docs/reference/bibliography.md#huang2019
[iacovache2016]: ../../docs/reference/bibliography.md#iacovache2016
[lukoyanova2015]: ../../docs/reference/bibliography.md#lukoyanova2015
[mueller2009]: ../../docs/reference/bibliography.md#mueller2009
[peng2019]: ../../docs/reference/bibliography.md#peng2019
[song1996]: ../../docs/reference/bibliography.md#song1996
[soskine2013]: ../../docs/reference/bibliography.md#soskine2013
[tanaka2015]: ../../docs/reference/bibliography.md#tanaka2015
[wallace2000]: ../../docs/reference/bibliography.md#wallace2000
<!-- bibliography-refs:end -->
