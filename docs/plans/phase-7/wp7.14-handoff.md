# WP7.14 hand-off

**Step.** Implement, after the join (item 12); items 13 and 14 are next.

**Done.**

- `e0562c6`, `a9d264a`, `d22a499`, `675d677`: lane A's items 4 to 7, cherry-picked from `84cf021`, `a5d2f5e`,
  `86c7531`, `dc34ac7`.
- `4390612`, `9fb8456`, `8d695a5`, `cf61499`: lane B's items 8 to 11, cherry-picked from `ac90fd9`, `b4051ad`,
  `b8d1699`, `9ef4e7d`.
- `3cd413d` docs: join lanes A and B (WP7.14 item 12). It starts `changelog.d/wp7.14.md` with the lanes' notes.
- this note's commit, docs: WP7.14 hand-off, join.

**Measured.**

- `text_findings(Path('src/nanopnp')).violations` on the joined tree: 11, all in `io/expressions.py:_admit`, under
  the two `capital` and `stop` rows that item 13 adds. Before the lanes: 1,981.
- Lanes, from the base's commit at 08:32 to each lane's last commit: A 35 minutes, B 39 minutes. The plan
  estimated A at 217 and B at 228 minutes. The join took about 10 minutes.
- On the joined tree, `-n 4`: Tier 1 gave 1,974 passed and 146 skipped in 141 s. The changed Tier 2 files
  `test_axis_quadrature.py`, `test_clamp_logging.py` and `test_examples_06_pdb_to_mesh.py` gave 17 passed in 108 s.

**Decided.**

- The cherry-picks had no conflict. Lane A wrote `tests/tier2/test_examples_06_pdb_to_mesh.py`, which is outside
  the lanes' table, to follow the orientation gate's new words.
- Neither lane needs a `STYLE_EXEMPT` row. Item 13's rows are item 2's two rows alone.
- Points for the ship's review:
  - The raises of `ContourGateError`, `RegionGateError`, `ChargeFieldError` and `WallSizeGateError` now pass
    their arguments by keyword. No class, signature or field moved.
  - `geometry/shapes.py:wall_of`'s `refused()` takes a full-sentence reason.
  - `solve/state.py:wall_distance_remedy` returns a capitalised sentence. `numerics/linear.py`'s `_REJECTED`
    reasons end with a full stop.
  - `post/qoi.py`'s route-disagreement refusal moves the opposite-sign hint to the middle, so that the bracket
    `(NUM-23, RSK-03)` closes the last sentence.
  - `io/switches.py`'s `why` fragments, which `physics/coupled_model.py` joins as sentences, use a clause code
    as a word, for example "PHY-07's density continuity". The checker does not read them. The review judges them
    under D2, or item 14 rewords them.
  - Stored texts stay as they were: `structure/cavity.py`'s `straightness_warning` and `joggle_warning`, and
    each `note` and `notes` text.
- Both lanes' worktrees and branches are removed.

**Open.** None.

**Next.** Build item 13 by the plan's *Items 13 and 14*. Add `STYLE_EXEMPT`'s two rows to
`src/nanopnp/validation/errors.py`. Add `test_ver88_every_message_of_the_package_holds_the_counted_rules` to
`tests/tier1/test_error_base.py`, then run `uv run pytest tests/tier1/test_error_base.py`. Commit, then build
item 14 and finish `changelog.d/wp7.14.md` with item 2's notes. Then go on as `np-implement/wp.md` says after
the last item.
