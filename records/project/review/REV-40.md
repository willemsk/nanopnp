---
id: REV-40
title: DensityMap.read accepts a file written in nm
area: interface
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-40 — DensityMap.read accepts a file written in nm

*Area:* interface. *Severity:* low. *Found:* PR #50 (WP25).

**Measured.** A density map written before the ångström convention of §8.2.2 B10 is read without
refusal, ten times off.

**Resolved.** WP46 D6: `DensityMap.read` refuses an interchange file whose spacing lies outside FR-04's 0.025-0.05 nm, saying a map is written in ångströms; `GRID_SPACING_RANGE_NM` lives in `density/map.py` and `pipeline/case.py` imports it.
