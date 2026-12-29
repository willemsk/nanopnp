---
id: REV-0.1151-8
title: "A run's bias reads 50.00 mV, although the user typed it"
area: workbench
severity: low
status: open
ruling: 'none; left by the review of part 10 of WP0.1151, 29 December 2026 (finding 3). RUL-0.1151-14 keeps the zeros of a recorded value and leaves a typed one as typed, and a run''s bias is both. The author has been asked'
---

# REV-0.1151-8: a bias that was typed and then recorded

A run's bias reads `50.00 mV` in Analysis, the Runs table, the tree's headline and the route, where the user typed 50. Each of
these reads `bias_V` from the run's record (`src/nanopnp/gui/web/analysis/charts.py`,
`src/nanopnp/gui/workbench/suites/study/words.py`, `src/nanopnp/gui/web/tree.py`, `src/nanopnp/gui/web/route.py`), and
RUL-0.1151-14 keeps the zeros of a computed or recorded value. The same ruling leaves a typed value as typed, so it can be read
the other way. WB-21 and `changelog.d/wp0.1151.md` say what the screens do now.

*Recommendation:* keep it, because the bias then stands at the precision of the current beside it.
