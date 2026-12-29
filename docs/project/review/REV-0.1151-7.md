---
id: REV-0.1151-7
title: "A shown number drops its trailing zeros, and the glossary explains *Switch* as a changed setting"
area: workbench
severity: low
status: fixed
ruling: 'none; what is left of REV-267, found by WP0.1151''s item 43, 29 December 2026. RUL-0.1151-14: both are changed as recommended; WP0.1151''s item 57'
---

# REV-0.1151-7: two small points that the rebuilt workbench kept

Owner: WP0.1151, item 57 (RUL-0.1151-14).

[REV-267](REV-267.md) listed what the first review of Analysis left open. WP8.13 removed the screens that it was about. Read
against the code on 29 December 2026, two of its points still show:

- **Trailing zeros.** With four significant figures a current of 48.00 pA reads "48 pA" beside "47.99 pA", so two values of one
  precision look unequal (`src/nanopnp/gui/web/numbers.py:_figures`). `science` in the same module keeps the zeros, and `_power`
  drops them.
- ***Switch* in the glossary.** The entry reads "A setting away from its validated default"
  (`src/nanopnp/gui/web/glossary.py`). A reader expects a switch to be what is set, and not the change from its default.

*Recommendation:* keep the zeros of a computed or recorded quantity, and drop them where the text is a value that the user
typed. In the glossary, name the entry *Changed setting*, the words of the line in a run's form that links to it.

**Ruled** (RUL-0.1151-14, 29 December 2026): a computed or recorded value keeps its zeros, a typed one
stays as typed, and the entry is *Changed setting*. WP0.1151's part 10 does it (item 57).

**Fixed** on 29 December 2026 (WP0.1151, item 57). `48.00 pA` stands beside `47.99 pA`, in both number styles, and a value of a
case is written as before. The glossary's entry is *Changed setting*.
