---
id: REV-57
title: frame_times decodes every frame
area: performance
severity: low
status: fixed
ruling: '[WP46](../../plans/phase-4/wp46-small-fixes.md)'
---

# REV-57 — frame_times decodes every frame

*Area:* performance. *Severity:* low. *Found:* CODE_REVIEW_003 (PR #49), *Leads not investigated*.

**Measured.** `structure/read.py`'s `frame_times` decodes every frame only to read its time, and no
PBC or RMSD gate catches a chain split across the periodic box.

**Resolved.** WP46 D5: a DCD's frame times are computed from its header without decoding a frame; XTC, TRR and NetCDF decode, their times living in frame headers. A chain split across the periodic box is refused naming chain, pair, frame and distance; the deposited 2WCD's largest consecutive-Cα distance is 0.3856 nm (`knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md#11-the-authors-md-archive-measured`).
