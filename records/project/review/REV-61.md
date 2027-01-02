---
id: REV-61
title: No B-spline fit or HOLE cross-check of the contour
area: interface
severity: low
status: fixed
ruling: 'RUL-P12.1-9; fixed in WP12.04; §8.2.9 I3; §8.2.46 AV5; §8.2.49 AY2; §8.2.51 BA5: Phase 12, the validation runs'
---

# REV-61 — No B-spline fit or HOLE cross-check of the contour

*Area:* interface. *Severity:* low. *Found:* PR #41 (WP20); verified open at `5559c7e`.

**Measured.** The optional B-spline fit of the extracted contour and the HOLE cross-check (B5) were
left out of WP20, and nothing in `src/` or the specification owns them.

**Deferred.** Phase 6, the HOLE cross-check (§8.2.2 B5) with VAL-05; the B-spline fit with it (§8.2.9 I3).

**Placed** (§8.2.46 AV5, 20 November 2026): Phase 6's provisional package *the validation runs*, with VAL-05.

**Placed** (§8.2.49 AY2, 22 November 2026): Phase 11, the validation runs.

**Placed** (§8.2.51 BA5, 23 November 2026): Phase 12, the validation runs.

**Placed** (RUL-P12.1-9, 29 December 2026): WP12.04. The author chose both parts: the radius set beside HOLE's, and an optional spline, off by default (RUL-P12.1-9).

**Built in part** (WP12.04, 2 January 2027): the HOLE cross-check. HOLE's radius by height stands beside our probe's, on
2WCD in `tests/tier3/test_hole_radius.py` and on ClyA-AS's 50 frames in `docs/project/clya-own-outline.json` (VER-163). The
spline is left, for the package's second part.

**Fixed** (WP12.04, 2 January 2027): the spline. `geometry.contour.spline`, off by default and a deviation when on, draws
a closed cubic spline through the smoothed points, and Meso has a switch for it (VER-161; §5.2.1 step 7).
