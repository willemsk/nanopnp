---
id: REV-41
title: No prepare command, upto on reproduce, or region export
area: interface
severity: low
status: fixed
ruling: '§8.2.18 T3; §8.2.46 AV5; §8.2.49 AY6; §8.2.50 AZ4; §8.2.53 BC7: Phase 7''s tolerances and exports package; fixed by WP7.11''s item 4'
---

# REV-41 — No prepare command, upto on reproduce, or region export

*Area:* interface. *Severity:* low. *Found:* PR #50 (WP25).

**Measured.** `nanopnp prepare`, `reproduce --upto` and a region export were left out of WP25 with
no later owner.

**Deferred.** Phase 5, with the shell, the bundle and `MOD-13`'s CLI split (§8.2.9 I3).

**Ruled** (§8.2.18 T3): `prepare` comes with structure preparation (FR-37); `upto` on reproduce with the workbench's Study package; the region export with FR-28, v0.7.

**Ruled in part** (§8.2.22 X1): the region's interchange document comes forward to WP57, as the geometry file of `nanopnp geometry cylinder`; `prepare` and `upto` stay as T3 placed them.

**Placed** (§8.2.31 AG1, 3 November 2026): `prepare` in WP5.16, which surfaces structure preparation; `upto` on reproduce in WP5.19, the Study suite.

**Fixed in part** at WP5.16: `nanopnp prepare` (item 3) and the workbench's Prepare tool (item 11). `upto` on reproduce stays deferred to WP5.19.

**Re-placed** (§8.2.34 AJ10, 5 November 2026): `prepare` in WP5.16, the Molecular suite; `upto` on reproduce in WP5.19, the Study suite.

**Fixed in part** at WP5.16's item 3: `nanopnp prepare` wraps `orient_pore` and writes the preparation record; `upto` on reproduce and the region export stay as placed.

**Fixed in part** at WP5.19's item 3: `reproduce(directory, upto=…)` and `nanopnp reproduce --upto` reproduce a run
stopped early to its last stage, each reached stage's key compared exactly
(`tests/tier2/test_reproducibility.py::test_ver35_a_run_stopped_at_its_charge_reproduces_to_that_stage`). The region
export stays with FR-28, v0.7.

**Placed** (§8.2.46 AV5, 20 November 2026): the region export, the part left, goes to Phase 6's provisional package *the exports*, with FR-28.

**Placed** (§8.2.49 AY6, 22 November 2026): Phase 6, the exports.

**Placed** (§8.2.50 AZ4, 22 November 2026): its region export is that of Phase 6's tolerances and exports package.

**Placed** (§8.2.53 BC7, 24 November 2026): Phase 7's tolerances and exports package.

**Fixed** at WP7.11's item 4, `feat: export a stage's region and stage 7's solid fraction`: `nanopnp stage region CASE --export x.yaml` copies the stored region record byte for byte (`cli/export.py`), checked by `tests/tier1/test_cli.py::test_stage_export_writes_the_region_and_the_derived_solid_fraction`.
