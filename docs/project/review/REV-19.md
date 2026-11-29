---
id: REV-19
title: A zero-frame trajectory raises a bare IndexError
area: interface
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-19 — A zero-frame trajectory raises a bare IndexError

*Area:* interface. *Severity:* low. *Found:* CODE_REVIEW_003 (PR #49), *Leads not investigated*.

**Measured.** `structure/read.py` raises a bare `IndexError` on a trajectory with no frames, rather
than a refusal naming the file (QR-12). Two Cα with the same `(resid, icode)` in one chain also
overwrite each other in `per_chain`.

**Resolved.** WP46 D5: a trajectory holding no frame is refused naming the file, and a second Cα at one chain, residue and insertion code is refused naming both.
