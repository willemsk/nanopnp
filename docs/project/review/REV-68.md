---
id: REV-68
title: The spec still promises a refusal that D8 removed
area: verification
severity: low
status: fixed
ruling: '[WP40](../../plans/phase-4/wp40-stale-refusals.md)'
---

# REV-68 — The spec still promises a refusal that D8 removed

*Area:* verification. *Severity:* low. *Found:* PR #86 (WP40), the `/wp-ship` review at `bccf29f`.

**Measured.** SPECIFICATION.md's §5.3.1 NOTE on `inputs:` and the VER-47 row say a key no stage
reads yet "is refused as unsupported naming the stage that would consume it". D8 removed
`_UNCONSUMED_INPUTS` and `_UNREAD_CHARGE_KEYS` and the VER-47 assertion, so no code or test
enforces the sentence. A key added to `Inputs` later is accepted and hashed into the manifest
although nothing reads it (FR-25).

**Fixed.** The author ruled both (6 October 2026): the §5.3.1 NOTE and the VER-47 row now say every
`inputs:` key is read by the stage that consumes it, and `test_ver47_every_inputs_key_is_hashed_and_read_by_a_stage`
fails on a key the resolved case does not carry, `input_files` does not hash or no stage reads.
