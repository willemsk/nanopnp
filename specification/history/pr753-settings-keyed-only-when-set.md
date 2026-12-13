---
type: Ruling Record
title: "8.2 p753: Settings keyed only when set, agreed 5 December 2026"
description: "Records the author's rulings at the chore of pull request 753: a case setting added after stored keys were fixed is marked on its schema field and left out of the case hash and the solve key while it holds its default, by one rule with one closed exception, boundary_conditions.wall_charge_C_m2, which stays in the case hash; and the specification states the rule once, in section 5.3.2."
---

#### 8.2 p753: Settings keyed only when set, agreed 5 December 2026

The author's rulings on 5 December 2026, given in an architecture survey of the case and pipeline
modules (`/supermatt:improve-architecture`) that preceded `/np-chore` on branch
`claude/adoring-gates-3vgei6`. The survey found that one rule, that a setting added later leaves every
stored key unchanged while it is unset, was written out setting by setting in three modules: the case
artefact's parameters, the model options and the solve provenance. Four such settings had arrived
between 28 November and 4 December 2026. The author chose to declare the rule once rather than leave
it, though the pinned case and solve hashes already caught a missed edit. Asked how to treat
`boundary_conditions.wall_charge_C_m2`, the one setting left out of the solve key but kept in the case
hash, the author answered: "Use the cleanest, most long-term maintainable solution." The chore chose
one uniform rule with that setting as a closed exception. A per-setting choice would ask every future
setting a question with one sensible answer. Dropping the setting from the case hash would move
`CYLINDER_CASE_HASH` and every stored report and run. The author then chose the interface: a module of
its own, `io/keying.py`, with a field marker and two functions.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p753-1 | **A case setting added after stored keys were fixed is marked keyed when set on its schema field, and one module applies the rule.** Its schema default is the value a case that never sets it holds. `physics.names`, which keys nothing at any value, and the solve provenance's `extensions`, which is no case setting, keep their own rules | `io/keying.py` holds the marker `KEYED_WHEN_SET` and two functions: `unkeyed(document)`, the settings at their default, read by the model options and the solve provenance; and `key_parameters(document)`, the case artefact's parameters. A new setting of the kind is one annotation on its field. The marker is absent from the published case schema | §5.3.2 NOTE (settings keyed only when set), in this commit |
| RUL-p753-2 | **One uniform rule, with one closed exception.** A marked setting at its default is left out of the case hash and of the solve key alike. `boundary_conditions.wall_charge_C_m2` stays in the case hash at its default, which held it before the rule, and is left out of the solve key alone | No stored key moves: `CYLINDER_CASE_HASH` and `SOLVE_HASHES` stand. The exception is a private literal in `io/keying.py`, pinned to its one setting by `tests/tier1/test_keying.py`. A setting marked later follows the rule | §5.3.2 NOTE (settings keyed only when set), in this commit |
| RUL-p753-3 | **The specification states the rule once, in §5.3.2, and lists no setting.** The sentences under each setting stand | A new setting needs no specification edit for its keys; its own NOTE, where it has one, may still state the rule for it. §5.3.1's sentences and NUM-02's NOTE are unchanged | §5.3.2 NOTE (settings keyed only when set), in this commit |
