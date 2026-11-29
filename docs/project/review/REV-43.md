---
id: REV-43
title: chain_characters duplicates the export's mapping
area: process
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-43 — chain_characters duplicates the export's mapping

*Area:* process. *Severity:* low. *Found:* PR #55 (WP27).

**Measured.** `chain_characters` repeats the mapping inside `AlignedEnsemble.export`.

**Resolved.** WP46 D6: `chain_characters` lives in `structure/ensemble.py` and `AlignedEnsemble.export` uses it; too many long-keyed chains raise `EnsembleFormatError` (exit 4) rather than `PQRError`.
