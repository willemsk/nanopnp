---
id: REV-03
title: The solution-field names lived in two layers
area: coupling
severity: low
status: fixed
ruling: '[WP38](../../plans/phase-4/wp38-io-split.md)'
---

# REV-03 — The solution-field names lived in two layers

*Area:* coupling. *Severity:* low. *Found:* WP37's shipping review (PR #80).

**Measured.** After WP37 D8, `POTENTIAL`, `VELOCITY` and `VELOCITY_AXIS` are defined in
`mesh/primitives.py` and `PRESSURE` and `PRESSURE_MEAN` in `physics/models.py`.
`io/fields.py`, `post/qoi.py`, `validation/compare.py` and `validation/mms.py` import field names
from both, and a new field has two possible homes.

**Resolved.** WP38 D9: the five names live in `io/vocabulary.py`, in the base layer, and
`mesh/primitives.py` and `physics/models.py` import them from there.
