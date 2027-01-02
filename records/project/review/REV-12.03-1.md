---
id: REV-12.03-1
title: "No run has tested what makes 143 comparisons with the paper miss their marks"
area: physics
severity: medium
status: open
ruling: 'RUL-12.03-5 accepts the misses on record; the cause stays untested'
---

# REV-12.03-1: the cause of the accepted misses is untested

*Area:* physics. *Severity:* medium. *Found:* WP12.03's item 8, 1 January 2027, by the full set of the comparison.

The full model missed 143 of 1,676 comparisons with the paper when this was found (§7.4's NOTE on the accepted misses). The
17 that the full set added at 4 and 5 M, 160 of 1,835 in all, have another cause and an item of their own (REV-12.04-1). The likely main cause
is the fixed charge: the reference model holds −72.9 e on its mesh (OPN-06), and ours −72.0 e. Our mobile charge in the
pore is 0.72 to 0.89 e below the paper's at every point compared, and neither our mesh nor the reference's settings
close the gaps. An estimate from the paper's own tables explains only part of them, and has the wrong sign for the
averaged potential below 1.6 nm from 0.1 M up ([the plan's Outcomes](../../plans/phase-12/wp12.03-clya-as-against-the-paper-and-the-measurements.md)).
If the cause is a fault of ours instead, v0.11 carries it.

*Recommendation:* nothing before v0.11, as the author ruled. A later test needs 20 solves, about 1.5 machine hours: the
full model at 0.005, 0.05, 0.15 and 1 M and 0, ±150 and ±200 mV, with the charge map scaled by 72.9/72. The charge is
the cause of a missed quantity where its gaps at these points then all fall within its mark.
