---
id: REV-12.01-2
title: "A refusal of two switches is written in code notation"
area: workbench
severity: low
status: open
ruling: 'none; found by the screen review of WP12.01, 30 December 2026'
---

# REV-12.01-2: a refusal of two switches is written in code notation

*Area:* workbench. *Severity:* low. *Found:* WP12.01's screen review (its findings 7 and 8).

The *Study blocked* card that refuses logarithmic concentrations beside dielectric-gradient forces shows the library's
refusal as it stands. It says "is true, and so is" where the controls say On and Off, it names
`d(eps~_r)/d(c~_i)` and `w_i`, which no screen shows, and `c~_i` breaks across two lines. With the remedy it runs to
about 14 lines in the pane, which pushes *Log concentrations* to its bottom edge. The wording is older than WP12.01,
which lengthened only the remedy.

*Recommendation:* where the card is drawn, show the plain lead and one plain sentence of reason, such as "Dielectric
forces need the permittivity's change with concentration, which log concentrations do not give.", and no second remedy.
The command line keeps the full message.
