# WP8.12 hand-off

- **Step:** ship. PR 876 at 3c490cb. Review, item 19 and the records are done. Tier 1 CI is red: 13 setup errors.
- **Done:** 5de1f49 `docs: WP8.12 review recorded`.
- **Measured:** CI tier 1 at 3c490cb: 2583 passed, 13 errors. All 13 are on worker gw0 (served config `config-solved2`), at setup of the `shown` fixture (`tests/tier1/test_gui_analysis.py:131`, `show_analysis` at `tests/tier1/gui_analysis.py:56`): `wait_for_selector(row(SHOWN))` times out after 30 s on a hidden `np-Row`. The first erroring test is `test_ver112_j_a_map_draws_its_surface...`; every test after the folded-rail test (`test_ver112_i_with_the_tree_folded...`, which passes) errors.
- **Decided:** Class (`.claude/skills/steward/failures.md`, *Failure classes*): "A tier 1 test" (real regression), with "Fails under `-n`, passes serially" as the nearest (leaked shared state). Not a format or lint fix.
- **Open:** none.
- **Next:** np-builder reproduces with `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -rs -n auto --dist loadfile tests/tier1/test_gui_analysis.py` (CI's command, `.github/workflows/ci.yml:277`), then fixes the cause and commits.
