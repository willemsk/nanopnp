---
id: REV-8.16-5
title: A difference drawn on a logarithmic scale is not centred on zero
area: interface
severity: low
status: fixed
ruling: RUL-8.19-6
---

# REV-8.16-5: a difference on a logarithmic scale is not centred on zero

*Area:* interface. *Severity:* low. *Found:* the review of WP8.16's part 4 ([the report](../../code_reviews/wp8.16-5.md),
*Left to the author*).

RUL-8.16-16 says that a difference of two runs is always centred on zero. A user who chooses *Log* for one gets the
sequential colours from the least value above zero, and every value below it takes the low end's colour, which the bar's
end marks. A difference with no value above zero is drawn linear and centred, and says so. A logarithmic scale holds no
zero, so it cannot be centred on one (`plot/data.py:map_scale`). The saved figure draws no logarithmic scale at all,
which [REV-p973-1](REV-p973-1.md) holds.

*Recommendation:* say in §5.3.5 that a logarithmic scale is the exception, or offer a difference *Linear* and *Symmetric
log* alone. The choice is the author's.

*Fixed:* WP8.19's item 2. A difference offers *Linear* and *Symmetric log* alone, and a group saved with *Log* draws its
two difference views on *Symmetric log*, on the screen and in a saved figure.
