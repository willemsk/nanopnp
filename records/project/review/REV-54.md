---
id: REV-54
title: The MOD-12 check compared names, not modules
area: verification
severity: low
status: fixed
ruling: '[WP38](../../plans/phase-4/wp38-io-split.md)'
---

# REV-54 — The MOD-12 check compared names, not modules

*Area:* verification. *Severity:* low. *Found:* PR #79 (WP36).

**Measured.** The check of `PUBLIC`'s type-checker mirror compares names only, not the module each
mirrored import comes from.

**Resolved.** WP38 D12: `validation.modularity.Surface` reads the module each mirrored import
comes from, and the check refuses a name mirrored from a module other than `PUBLIC`'s, naming the
name and both modules (VER-45).
