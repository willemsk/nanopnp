---
id: REV-7.10-1
title: The field figures draw trans against cis's bulk concentration
area: post
severity: low
status: fixed
ruling: found by the hunt of pull request 718, [wp7.10](../../code_reviews/wp7.10.md), finding 2; V16, FR-48, RUL-7.10-1
---

# REV-7.10-1: The field figures draw trans against cis's bulk concentration

Found by the hunt of WP7.10's review ([wp7.10](../../code_reviews/wp7.10.md), finding 2). Exported fields and the
figures take one bulk per species, cis's (`src/nanopnp/post/export.py:537`; `post/fields.py:111`). With unequal
reservoirs `log10(c / c_bulk)` on the trans side then reads a 3-fold enrichment at 1 and 3 M where there is none. The
plan deferred it ("a map scaled by the bulk takes cis's: Phase 8's plots"), but no item recorded the deferral, and
ruling V16's wording ("the value the solve imposed on cis and trans") no longer holds. The review fixed the
`SolutionFields.bulk_mol_m3` docstring to say the value is cis's.

*Recommendation:* in Phase 8's plots, draw each reservoir against its own bulk, the trans entry scaled by
`resolved.reservoir_ratio`, and amend V16's wording in the same commit.

**Fixed** at WP7.10's ship, the author pulling it in: `fields_of` records `trans_bulk_mol_m3`, cis's bulk times
`resolved.reservoir_ratio`, where the reservoirs differ, and the panels read `SolutionFields.bulk_at`: trans's bulk
below the membrane's mid-plane `z = 0`, cis's on and above it. V16's wording is amended to match.
