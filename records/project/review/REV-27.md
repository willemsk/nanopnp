---
id: REV-27
title: The inf-sup check ran at resolve, not at validation
area: interface
severity: low
status: fixed
ruling: '[WP38](../../plans/phase-4/wp38-io-split.md)'
---

# REV-27 — The inf-sup check ran at resolve, not at validation

*Area:* interface. *Severity:* low. *Found:* PR #28 (WP12).

**Measured.** The inf-sup check runs in `io.case.resolve()`, so `nanopnp validate` does not report
it.

**Resolved.** WP38 D8: `pipeline.checks.check_document` makes the registry checks and the inf-sup
check, and `load_case`, `resolve` and the desktop shell's commit all run it, with a run's refusal
text. The author ruled that "`nanopnp validate`" means a new subcommand, `nanopnp validate case
<file>`, beside the Tier-3 comparison harness: it loads and resolves the case, makes every check a
run makes before it meshes, and prints the model, the stabilisation and the stages a run would
walk (open question 1 of the [WP38 plan](../../plans/phase-4/wp38-io-split.md)).
