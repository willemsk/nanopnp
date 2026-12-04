---
id: REV-7.10-3
title: The transport number near the reversal potential divides by a vanishing total
area: physics
severity: low
status: fixed
ruling: found by the review of pull request 718, [wp7.10](../../code_reviews/wp7.10.md), finding 12; NUM-27's NOTE, RUL-7.10-3
---

# REV-7.10-3: The transport number near the reversal potential divides by a vanishing total

A doubt from WP7.10's review ([wp7.10](../../code_reviews/wp7.10.md), finding 12), left as specified. Near `E_rev`,
`t₊ = I₊ / (I₊ + I₋)` divides by a total that is almost zero (`src/nanopnp/post/qoi.py:560`). At the searched zero it
can be of order 10¹⁵: it is not wrong, and NUM-27's NOTE and RUL-7.10-3 require it to be reported, but it is not a
selectivity and nothing flags it. At a total of exactly zero it is now `null`.

*Recommendation:* the author decides whether a result near `E_rev` carries a flag, or a threshold on the total
relative to the species currents above which the number is `null`. Either amends NUM-27's NOTE and RUL-7.10-3's
contract.

**Fixed** at WP7.10's ship, the author choosing "Null below a threshold": where the reservoirs differ, `t₊` is
`null` where `|I| ≤ 10⁻³ Σ_i |I_i|`. The floor is `post/qoi.py:TRANSPORT_NUMBER_FLOOR`, set to NUM-26's tolerance,
`ROUTE_AGREEMENT_TOLERANCE`, because the route check holds the total no closer than that fraction of the species
currents. NUM-27's NOTE on unequal reservoirs and RUL-7.10-3's consequence are amended; the currents and `E_rev`
are still reported.
