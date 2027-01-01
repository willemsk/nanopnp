---
id: REV-12.03-4
title: "VER-56's row does not name two of the exemptions that its test makes"
area: architecture
severity: low
status: open
ruling: 'none'
---

# REV-12.03-4: VER-56's row leaves out two exemptions

*Area:* architecture. *Severity:* low. *Found:* [code review wp12.03-4](../../code_reviews/wp12.03-4.md), in older code
that WP12.03 neither changed nor broke.

`DECLARED_DEFAULTS` of `tests/tier1/physics/test_model_interface.py` exempts `CLASSICAL` and `FULL` of
`src/nanopnp_dev/rest.py` from the rule on model names written as literals. VER-56's row names only `default_ladder`,
the schema's default `physics.model` and the validated default case.

*Recommendation:* name the two constants in VER-56's row, as the models that the cases of VER-138's harness state. The
test and the code stay as they are.
