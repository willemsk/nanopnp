---
id: REV-06
title: A supplied charge or permittivity field has no stated frame beside a moved structure
area: physics
severity: medium
status: fixed
ruling: '[WP41](../../plans/phase-4/wp41-accuracy-fixes.md)'
---

# REV-06 — A supplied charge or permittivity field has no stated frame beside a moved structure

*Area:* physics. *Severity:* medium. *Found:* CODE_REVIEW_003 (PR #49), *Leads not investigated*.

**Measured.** A supplied `inputs.charge` or `inputs.eps_r` field beside a `structure:` case with
`centre_z_nm ≠ 0` is accepted, and the specification says the deposited lattice and atoms are in the
model frame but not which frame a supplied field is in. A field in the structure's frame would be
applied offset by `centre_z_nm`.

**Resolves it.** WP41, the accuracy fixes (§8.2.9 I1, I2).
