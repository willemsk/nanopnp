---
id: REV-66
title: A model without flow is refused on its element pair before its flow switch
area: interface
severity: low
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-66 — A model without flow is refused on its element pair before its flow switch

*Area:* interface. *Severity:* low. *Found:* PR #82 (WP38), the `/wp-ship` review; reproduced at
`0b406b2`.

**Measured.** WP38 D8 moves the inf-sup check from `resolve` to `pipeline.checks.check_document`,
which runs at load, ahead of `require_runnable`'s switch checks. A case with `physics.model: pb`,
`physics.flow` left at its default `true`, `numerics.elements.u: P1` and
`numerics.stabilisation: none` is now refused naming the inf-sup velocity–pressure pair of a model
that solves no velocity or pressure. Before WP38 it was refused naming `pb honours physics.flow:
false only (PHY-21)`, the real mistake, which now surfaces only once the element pair is changed.
The document is refused either way; only the first diagnostic misleads (QR-12).

**Resolved.** WP42 D8: `check_document` gates the inf-sup check on `numerics.elements.u` not in the model's `unread` set and `physics.flow` true.
