---
id: REV-12.02-3
title: "The pore's averaged potential cannot be plotted in the workbench"
area: software
severity: low
status: open
ruling: 'none; left by the screen review of WP12.02, 31 December 2026'
---

# REV-12.02-3: the pore's averaged potential has no plot

*Area:* software. *Severity:* low. *Found:* the screen review of WP12.02, on a run's *Quantities*.

`pore_potential` records a profile over the height and a list of its peaks and wells. A run's *Quantities* gives the
count of points and the largest peak, and nothing in the workbench draws the profile or lists the other peaks.

*Recommendation:* a 1D plot of the profile in Analysis, its peaks marked, with the usual plot controls (WB-85) and
export. It is a new screen, so it needs a plan item.

**Later** (31 December 2026): the author marked `keep` on a count of points as enough for now, so the curve stays for
later ([the verdicts](../../design/reviews/2026-12-31-pore-numbers.md), `profile`).
