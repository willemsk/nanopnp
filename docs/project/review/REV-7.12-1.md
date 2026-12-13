---
id: REV-7.12-1
title: A manufactured solution's sources do not check the fit's range or branch conditions themselves
area: verification
severity: low
status: fixed
ruling: 'RUL-7.17-4: fixed in the close of Phase 7; fixed by WP7.17''s item 4'
---

# REV-7.12-1: A manufactured solution's sources do not check the fit's range or branch conditions themselves

Found at WP7.12's review ([report](../../code_reviews/wp7.12.md), finding 3). `_SympyOps.where_positive` in
`src/nanopnp/validation/mms.py` takes a fit's positive branch and records its condition, and `clip` is the identity.
`ManufacturedSolution.sources()` checks neither the conditions nor the fit driver's range. VER-98, VER-99 and, from
the review's fix, VER-18's varying-density test assert both on the domain through `_assert_in_the_fits_range`, so no
caller is exposed today. A future solution whose driver leaves the fit's range, or whose guard goes negative on the
domain, gets sources on the wrong branch, and the solve converges to a source that differs from the model: a
plausible wrong verification.

*Recommendation:* give `ManufacturedSolution` the domain (`radius_nm`, `length_nm`), check the driver's range and each
`branch_conditions()` on a grid inside `sources()`, and raise `ComputedValueError` where one fails; move VER-99's NOTE
sentence "which each test asserts on the domain" with it. This rewrites the plan's D7, so it is the author's call.

**Fixed** at WP7.17's item 4 (RUL-7.17-4): `ManufacturedSolution` takes its domain, `radius_nm` and `length_nm`,
refused as missing where `varying` is not empty, and `sources()` calls the public `assert_in_the_fits_range` on 41 radii
by 81 heights, which raises `ComputedValueError` naming the driver's range or the branch condition that fails. The
test file's own check and its three calls are gone; VER-99's NOTE reads "which the sources check on the domain". Tests:
`test_ver99_the_sources_refuse_a_driver_above_the_fits_range`,
`test_ver99_the_range_check_refuses_a_branch_condition_negative_on_the_domain`.
