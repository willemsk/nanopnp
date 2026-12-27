---
id: REV-8.19-2
title: A study's own chains keep the old names when its model's structure is prepared under new ones
area: workbench
severity: low
status: open
ruling: none; owned by the project's re-plan after Phase 8; WP8.19's item 55 puts the status to a ruling
---

# REV-8.19-2: a study's own chains keep the old names when its model's structure is prepared under new ones

*Area:* workbench. *Severity:* low. *Found:* WP8.19, part 1, on 27 December 2026, beside the same fault of a linked
variant, which is mended there.

A prepared file of a biological assembly names each chain by one character, so `A`, `A-2`, `B`, `B-2` become `A`, `B`,
`C`, `D`. The workbench then writes `structure.source.chains` of the model, and of each linked variant that reads the file
through it, in the new names. A study may override the same value of its model, and a sweep may take it as an axis
(`Project.studies.set_value` with `structure.source.chains` was tried and is written). Neither is renamed. An override of
`A,B` then keeps chains `A` and `A-2` of the original file with no word said, and an override of `A-2` is refused at the
build, which names the missing chain.

It takes a study that overrides its model's chains, an assembly with a chain name of two characters or more, and a save in
Prepare after the override. Any other prepared file keeps its names.

*Recommendation:* the package that next changes Prepare renames an override as it does a variant's chains
(`gui/workbench/suites/molecular.py:_name_file`), and for a sweep over the chains either rewrites each of its values or
says in Prepare that the sweep names the earlier file's chains. Not mended at WP8.19: a sweep's values need a write and a
wording of their own.
