---
id: REV-0.1299-2
title: "Figure labels in the light wall and cis colours are under 4.5:1"
area: interface
severity: low
status: open
ruling: 'none; finding 4 of [code review wp0.1299-3](../../code_reviews/wp0.1299-3.md)'
---

# REV-0.1299-2: labels in the light wall and cis colours

Owner: Phase 12, the open phase.

A figure's label written in the light `wall` colour is 4.07:1 on the documentation page, and one in `cis` is 3.91:1
(`src/nanopnp/plot/style.py`). QR-16 asks 4.5:1 of text. Both were under it on white too, at 4.29:1 and 4.12:1, and
D7 of the WP0.1299 plan keeps the value of every colour that means something.

*Recommendation.* Write such a label in `ink` beside a mark in its colour, which changes no colour's value.
