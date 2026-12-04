---
id: REV-7.10-3
title: The transport number near the reversal potential divides by a vanishing total
area: physics
severity: low
status: open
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
