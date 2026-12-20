---
type: Pipeline
title: 7. Stated limitations and caveats
description: The limitations and caveats the source work states.
tags:
- clya
- pipeline
sources:
- id: thesis
  resource: https://github.com/willemsk/phdthesis-text
  title: Willems, PhD thesis (LaTeX source)
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
---

## 7. Stated limitations and caveats

- ePNP-NS ([Willems et al. (2020)][willems2020]) **slightly overestimates** the current for c_bulk < 0.15 M; agreement is best for
  c_bulk >= 0.15 M (T L646-654, L726) **[verified][^thesis]**.
- ICR does not match quantitatively below 0.5 M — trends only (T L711-715) **[verified][^thesis]**.
- Two reasons offered for the low-salt failure: (i) mobilities were fitted to *bulk* conductances in
  locally electroneutral solution, and inside a co-ion-depleted pore only one ion species is present,
  so the mobility model breaks down; (ii) the pore may narrow slightly at low salt, which a static
  geometry and static charge map cannot capture (T L724-731) **[verified][^thesis]**.
- Results are steady-state continuum: they represent a **10-100 ns time average** (T L847-849) **[verified][^thesis]**.
- Reversal-potential selectivity is not the symmetric-condition selectivity: the measured
  `t_Na = 0.66` (`P_Na = 1.9`) of [Franceschini et al. (2016)][franceschini2016] sits between the simulated cis (1 M, 0.57) and
  trans (0.15 M, 0.84) values; the GHK equation ([Goldman (1943)][goldman1943]; [Hodgkin & Katz (1949)][hodgkin1949]) ignores EOF-driven flux and assumes Nernst-Einstein
  holds at all concentrations (T L770-781) **[verified][^thesis]**.
- Radial averaging is expected to fail for narrow or non-axisymmetric pores (internal corrugations,
  opposing charges in one radial plane) — a 3D treatment is required there (T L433-451) **[verified][^thesis]**.

---

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`. T = `chapters/transport/transport.tex`, TA = `chapters/transport_appendix/transport_appendix.tex`, E = `chapters/electrostatics/electrostatics.tex`; `Lnnn` is the line in that commit.

<!-- bibliography-refs:start -->
[franceschini2016]: ../../docs/reference/bibliography.md#franceschini2016
[goldman1943]: ../../docs/reference/bibliography.md#goldman1943
[hodgkin1949]: ../../docs/reference/bibliography.md#hodgkin1949
[willems2020]: ../../docs/reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
