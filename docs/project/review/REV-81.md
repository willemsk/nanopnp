---
id: REV-81
title: Most past commits would fall back to the development selection
area: performance
severity: low
status: fixed
ruling: '[WP44](../../plans/phase-4/wp44-simplify-the-loop.md)'
---

# REV-81 — Most past commits would fall back to the development selection

*Area:* performance. *Severity:* low. *Found:* [WP43](../../plans/phase-4/wp43-development-loop.md) item 2.

**Measured.** Of the 15 latest non-merge commits touching `src/` whose parent this clone holds
(`a93f5e3` to `d630f85`), D4's rules fall back on 12: another module-level change in 10, a changed
data, case or fixture file in 5, an added module in 2, an import change in 4, and never an import
change alone. These commits are whole review rounds, larger than a commit made while implementing.

At WP43's close a body change in `io/case.py` fell back on two counts: the file is read outside a
test, and `SuppliedArtefact._exactly_one_source` runs at import or outside a test (a case built
while collecting). A change to the case schema, the most edited module, therefore always runs the
development selection: 234 s on 4 cores.

**Open.** A finer rule for module-level code (a changed constant selects its readers, as a changed
function body does) would need its own soundness argument beside WP43 Design §1. Re-measure on the
commits of WP46 before deciding whether it is worth one.

**Fixed.** By removal ([WP44](../../plans/phase-4/wp44-simplify-the-loop.md), §8.2.11 L2): no selection exists to fall back from.
