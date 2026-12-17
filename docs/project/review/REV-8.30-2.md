---
id: REV-8.30-2
title: No test matches every criterion the region and mesh gates raise against the workbench's wording table
area: verification
severity: low
status: open
ruling: none; owned by the Continuum suite's next change; found by WP8.30's item 18, VER-79 (d)
---

# REV-8.30-2: every gate criterion against the workbench's wording table

*Area:* verification. *Severity:* low. *Found:* WP8.30's item 18, whose VER-79 (d) test refused a knowledge tag
naming a test no file defines.

`knowledge/07-software-stack/the-continuum-suite-in-the-rebuilt-workbench.md` said that a test matches each criterion
the gates of stages 5 and 6 raise against `gui/web/checks.py`'s table, tagged with
`test_continuum_side_each_region_and_mesh_check_is_worded_and_each_wording_is_raised`. No test of that name has stood
under `tests/` at any commit. `test_gui_assess.py::test_ver55_a_failed_measure_carries_each_checks_numbers_and_place`
words each check that one contour dragged onto the axis fails, which leaves the other criteria unmatched: a check
renamed in the library would fall back to the library's message unseen. The note now claims what is tested and points
here.

*Recommendation:* add the test the note first named, a Tier 1 test that lists each `criterion` the region and mesh
gates can raise, asserts that `checks.said` words each, and asserts that each entry of `CHECKS` names a criterion
some gate raises; then tag the note's claim with it and close this item.
