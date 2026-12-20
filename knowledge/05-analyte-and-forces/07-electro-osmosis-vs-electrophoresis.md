---
type: Domain
title: 6. Electro-osmosis vs electrophoresis
description: Electro-osmosis against electrophoresis on an analyte.
tags:
- analyte
- domain
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 6. Electro-osmosis vs electrophoresis

The dimensionless characterisation is `N_eo` itself, and the ratio `N_eo / |N_net|` ([Willems et al. (2019)][willems2019]; [Willems (2021)][willems2021thesis]):

| Quantity | Value |
|---|---|
| N_eo (fitted, all DHFR_Ntag_O2 simultaneously) | **+15.5 ± 0.9 e** (`trapping.tex` `tab:fitting_params_complex`) **[verified][^thesis]** |
| N_net over the variant series | −9 … −4 e (opposite sign) (`trapping.tex` "Characteristics of the trapping") **[verified][^thesis]** |
| ⇒ EOF/EP force ratio | **1.7× … 3.9×**, EOF wins at every tag charge |
| Context | 99 % of proteins carry |q| ≤ 10 e → EOF "quantitatively confirmed" as the dominant capture force (`conclusion.tex`) **[verified][^thesis]** |
| Reynolds number (background) | ρ v d/η ≈ **5 × 10⁻⁴** for d = 5 nm, v = 0.1 m/s — laminar (`nanopores.tex`, `eq:nanopores_drag_force` footnote) **[verified][^thesis]** |

No Péclet, Dukhin or Debye-ratio number is used.

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`. `trapping.tex` = `chapters/trapping/trapping.tex`, `conclusion.tex` = `chapters/conclusion/conclusion.tex`, `nanopores.tex` = `chapters/nanopores/nanopores.tex`; `Lnnn` is the line in that commit.

<!-- bibliography-refs:start -->
[willems2019]: ../../docs/reference/bibliography.md#willems2019
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->
