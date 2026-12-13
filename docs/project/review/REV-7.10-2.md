---
id: REV-7.10-2
title: A sweep asking for rectification without current is accepted at plan time
area: sweep
severity: low
status: fixed
ruling: found by the review of pull request 718, [wp7.10](../../code_reviews/wp7.10.md), finding 11; §5.3.1's NOTE on `outputs:`
---

# REV-7.10-2: A sweep asking for rectification without current is accepted at plan time

Found by the review of WP7.10 ([wp7.10](../../code_reviews/wp7.10.md), finding 11), in code from before the package
(`src/nanopnp/sweep/plan.py:737`). A sweep that asks for `rectification` where the base case does not ask for
`current` runs every member and gives each pair a note, though §5.3.1's NOTE says `outputs:` is refused rather than
silently ignored where it cannot be met. WP7.10 closed the same gap for `reversal_crossing`.

*Recommendation:* a chore that refuses it at plan time, as `_check_lines` does for the crossing, with §5.3.1's sentence
on `rectification` amended to match. It changes a specified refusal, so it is not a small edit.

**Fixed** at WP7.10's ship, the author pulling it in: `build_plan` refuses `rectification` without `current` at plan
time, naming `outputs`, through the check the crossing uses; §5.3.1's NOTE on `outputs:` and the guides say so.
