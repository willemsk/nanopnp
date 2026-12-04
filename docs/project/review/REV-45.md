---
id: REV-45
title: The derived χ field has no export
area: interface
severity: low
status: fixed
ruling: '§8.2.18 T3; §8.2.46 AV5; §8.2.49 AY6; §8.2.50 AZ4; §8.2.53 BC7: Phase 7''s tolerances and exports package; fixed by WP7.11''s item 4'
---

# REV-45 — The derived χ field has no export

*Area:* interface. *Severity:* low. *Found:* PR #60 (WP30).

**Measured.** WP31 shows χ in the GUI; no command exports it.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** (§8.2.18 T3): with FR-28, v0.7.

**Placed** (§8.2.46 AV5, 20 November 2026): Phase 6's provisional package *the exports*, with FR-28.

**Placed** (§8.2.49 AY6, 22 November 2026): Phase 6, the exports.

**Placed** (§8.2.50 AZ4, 22 November 2026): Phase 6's tolerances and exports package.

**Placed** (§8.2.53 BC7, 24 November 2026): Phase 7's tolerances and exports package.

**Fixed** at WP7.11's item 4, `feat: export a stage's region and stage 7's solid fraction`: `nanopnp stage charge CASE --export x.{yaml,dx,mrc,ccp4} --field solid_fraction` writes stage 7's χ (`charge/stage.py:export_solid_fraction`), as a `solid_fraction` field document beside its `.npz` for `.yaml`; a derived χ's provenance notes give `transition_nm` and `held_at_one`. Checked by `tests/tier1/test_cli.py::test_stage_export_writes_the_region_and_the_derived_solid_fraction`.
