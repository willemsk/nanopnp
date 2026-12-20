---
type: Domain
title: 7. Why accurate modelling matters for pore engineering
description: "Why a blockade is hard to predict, what pore-engineering campaigns cost, and what a predictive model would replace."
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

## 7. Why accurate modelling matters for pore engineering

The measured blockade depends jointly on pore, analyte, and conditions (ionic strength, pH, bias), making
signals "notoriously difficult to predict and interpret unambiguously" [§"Ionic current spectroscopy"] **[verified][^thesis]**.
Engineering campaigns are correspondingly expensive: [Franceschini et al. (2016)][franceschini2016] built and screened >20 ClyA variants
to find the single one that translocates dsDNA at physiological salt. A model that predicts conductance,
selectivity and EOF direction from a mutated structure turns that search into a computation. The thesis's ([Willems (2021)][willems2021thesis])
own worked examples: PB potential maps explained why ReFraC (D10R/K159E) reverses selectivity, EOF
direction and DNA-translocation ability relative to WtFraC ([Huang et al. (2017)][huang2017]); why PlyAB-R's opposed cis/trans charges suppress
EOF and change protein capture ([Huang et al. (2020)][huang2020]); and why ClyA-RR alone translocates dsDNA at 0.15 M NaCl — APBS maps raise the cis/mid-lumen potential from −2.6/−4.8 mV to −0.3/−1.1 mV without changing `P_Na/P_Cl = 1.9` **[verified]** ([Franceschini et al. (2016)][franceschini2016]), qualitatively consistent in direction with the thesis's D64R mid-lumen shift from −0.32 to +0.20 kT/e (note `−1.1 mV ≈ −0.043 kT/e` stays slightly negative and the `Δ ≈ +0.144 kT/e` shift is ~3.6× smaller than the thesis's `+0.52 kT/e`, reflecting different averaging, salt, or variant definitions). Unmodified continuum transport theory
is quantitatively poor for ionic currents — which is exactly the gap ePNP-NS closes ([Willems et al. (2020)][willems2020]).

[^thesis]: Willems, PhD thesis, LaTeX source, `github.com/willemsk/phdthesis-text` at `43d0f0f`; the `.tex` file and label beside each claim locate it.

<!-- bibliography-refs:start -->
[franceschini2016]: ../../docs/reference/bibliography.md#franceschini2016
[huang2017]: ../../docs/reference/bibliography.md#huang2017
[huang2020]: ../../docs/reference/bibliography.md#huang2020
[willems2020]: ../../docs/reference/bibliography.md#willems2020
[willems2021thesis]: ../../docs/reference/bibliography.md#willems2021thesis
<!-- bibliography-refs:end -->
