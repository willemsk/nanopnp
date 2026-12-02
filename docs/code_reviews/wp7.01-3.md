# Code review wp7.01-3: the region's grid in VAL-05's comparisons

2026-12-01 · PR #684, commit `2e20ecab` on `f04b05fe` (PR base `f361f51e`) · scope: `git show 2e20ecab` (3 files:
`src/nanopnp/validation/geometry.py`, `tests/tier2/test_val05_2wcd.py`, `tests/tier3/test_val05_ensemble.py`), against
the plan [`docs/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md`](../plans/phase-7/wp7.01-python-312-ci-and-dependencies.md),
the hand-off note, RUL-7.01-5, FR-09, FR-10, VER-62, VAL-05 and §5.2.2's NOTE on the region's grid · reviewer:
`np-reviewer`, Opus 5.5, a diff review at medium effort (§8.2.56 BF8), no hunt · status: completed.

Tests run: `tests/tier2/test_val05_2wcd.py -k "isolevel_sweep or against_the_reference_polygon"` (2 passed, the
`walked` fixture's region assertion among them). `tests/tier3/test_val05_ensemble.py` is deselected by the default
selection and was not run. No `gate.sh run`, `--nightly`, walk, benchmark or sweep beyond the test's own.

## Findings

None.

## Checked and found true

- **The sweep's comparison is the walked one by construction.** `derive_region` builds the record's profile as
  `on_grid(to_model_frame(profile.as_array(), membrane.centre_z_nm))` (`region.py:1035`) and stores it unchanged
  (`check_loop` only checks); `RegionRecord.points()` returns those floats exactly. `sweep_isolevels` now computes
  `on_grid(to_model_frame(profile.as_array(), centre_z_nm))` (`geometry.py:581`), the same two functions in the same
  order, with `centre_z_nm` read from the same `geometry.membrane.centre_z_nm` the walk's case carries (written with
  `repr`, so it round-trips exactly). The `walked` fixture asserts by `array_equal` that the record's points are
  `on_grid(to_model_frame(stage4, centre))`, so the default level's polygon and the walked one are the same array and
  `compare_profiles(..., strict=False)` is called on the same inputs in both: `default.comparison ==
  walked.comparison` holds by construction, on the condition the fixture already asserts.
- **The size of the change.** `on_grid` moves each coordinate by at most 5 × 10⁻¹⁰ nm (plus one ulp). A derived
  lumen radius is an interpolated crossing, so it can move by more where an edge is shallow in `z`: on 50 perturbed
  copies of the reference polygon, gridded against ungridded, `ε_G` moved by at most 1.2 × 10⁻¹⁰, the rms and mean
  `Δ` by at most 1.3 × 10⁻¹⁰ nm, `r_c` by at most 7.1 × 10⁻¹⁰ nm, and no plane's crossing count changed. Every such
  move is orders of magnitude below VAL-05's gates and the sweep's level-to-level steps, so the strict increase of
  `ε_G` over the levels is untouched.
- **No tolerance moved.** Both region assertions stay exact (`array_equal`); only their right-hand side is put on
  the grid RUL-7.01-5 puts the region on. The ensemble leg's centre is 0, so its model frame is the identity and
  `on_grid(stage4)` is the same comparison.
- **The specification.** VAL-05's NOTE (`specification/07-verification/04-tier-3.md:94`) names "the stage-5 region's profile" as ours; the sweep now compares
  each level as stage 5 would carry it, which is closer to that text, and changes no specified behaviour.
- **Test scope (§8.2.13 N1).** Two existing VAL-05 tests change one assertion each; no test is added.
- **The other ungridded uses.** `rms_optimal_offset(walked.stage4, …)` (`test_val05_2wcd.py:172`) and
  `geometry.py:428` work on the ungridded profile for the registration diagnostic, which is never gated and is not a
  comparison with the region; left as they are.
