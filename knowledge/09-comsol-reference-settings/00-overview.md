---
type: Overview
title: COMSOL reference settings — the published model report (overview)
description: The settings of the published COMSOL 5.4 model report.
tags:
- comsol
- overview
sources:
- id: paper
  resource: https://doi.org/10.1039/D0NR03114C
  title: Willems et al., Nanoscale 12, 16775-16795 (2020)
- id: esi
  resource: https://www.rsc.org/suppdata/d0/nr/d0nr03114c/d0nr03114c1.pdf
  title: Electronic supplementary information of the paper
- id: comsol-report
  resource: COMSOL Multiphysics 5.4 model report of 22 May 2020
  title: COMSOL model report (5.4)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
verified:
- by: process:arithmetic
  at: '2026-10-14T00:00:00Z'
---

# COMSOL reference settings — the published model report

Source: **`clya_epnp-ns_report.pdf`** ([Willems (2020)][willems2020comsol]), the COMSOL Multiphysics auto-generated model report for the
2D-axisymmetric ePNP-NS model of ClyA-AS, distributed as the ESI of [Willems et al. (2020)][willems2020], *Nanoscale*
**12**, 16775–16795, DOI `10.1039/D0NR03114C`. Read in full; the PDF is published with the article's ESI.

| Field | Value |
|---|---|
| Report title | Nanopore ePNP-NS modelling |
| Author / company | Kherim Willems / imec vzw |
| Report date | 22 May 2020, 17:07 |
| Model file | `npgrid_clya_v8_NaCl_report.mph` (`D:\repos\comsol\clya\`) |
| COMSOL version | **5.4, build 388** |
| Products | COMSOL Multiphysics + **Chemical Reaction Engineering Module** |
| Unit system | SI; geometry length unit **nm** |
| Document length | **162 numbered pages** |

Report's own summary: *"the full implementation of the ePNP-NS equations … all used parameters,
variables, functions, geometries, solver settings and mesh settings needed to reproduce the
results."*

**Pagination.** The document runs to p. 162; 143 is the ToC page number of §5 *Results*. **[verified][^comsol-report]**

All values below are transcribed from the report. Anything the report does not print is marked
**NOT IN REPORT** — meaning COMSOL's default applied and was not exported, not that the setting
was off.

---

[^comsol-report]: COMSOL model report (5.4), its table of contents and last page, p. 162; pages as in [the document map](01-document-map.md), the PDF as the Source line above says.

<!-- bibliography-refs:start -->
[willems2020]: ../../docs/reference/bibliography.md#willems2020
[willems2020comsol]: ../../docs/reference/bibliography.md#willems2020comsol
<!-- bibliography-refs:end -->
