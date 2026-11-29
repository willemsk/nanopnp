---
id: REV-14
title: A radial grid's .npz does not round-trip its spacing exactly
area: numerics
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-14 — A radial grid's .npz does not round-trip its spacing exactly

*Area:* numerics. *Severity:* low. *Found:* PR #57 (WP28).

**Measured.** The `.npz` carries the axes, not the origin and spacing, and reads back with the z
spacing off in its last bits. `charge/stage.py` works around it by depositing the grid as re-read;
the root fix belongs in `density/grid.py`.

**Resolved.** WP46 D1: the `.npz` carries `origin_nm` and `spacing_nm` and reads them back bit for bit, and `charge/stage.py` deposits the grid it summed.
