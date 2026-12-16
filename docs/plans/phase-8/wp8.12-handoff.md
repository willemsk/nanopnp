# WP8.12 hand-off

- **Step:** implement. Item 25 is built and ticked; item 26, the pull-ins' review at medium, is open and handed back
  as `REVIEW`. PR 876's body is brought up to date with items 20 to 25, its review line for item 26 unticked; its CI
  reflects the head before these commits.
- **Done:** `ddb66c0` docs: the pull-ins' records, the changelog, the guide, REV-8.12-4 and Appendix A (item 25);
  `2393ecd` docs: tick WP8.12 item 25; this commit.
- **Measured:** `uv run just docs` passed in 27.6 s; the `records` tests, 3 passed; the static Tier 1 checks
  (`test_error_base.py`, `test_layering.py`, `test_public_api.py`), 38 passed in 45.0 s.
- **Decided:**
  - The history record's *Clause changed* cells and the holds of RUL-8.12-7 to RUL-8.12-10 were stale too, still
    "open" after items 13 to 16; item 25 set them with RUL-8.12-12 to RUL-8.12-15's to the clauses each item amended
    (a small finding, fixed in place).
  - The number style (WB-21) is tested by `tests/tier1/test_gui_scenes.py` under no `VER-` clause, so Appendix A's
    IF-09 row is unchanged; the FR-32 row gains VER-112 (b), (e), (h)'s new parts, WB-107 and RUL-8.12-12 to
    RUL-8.12-14.
  - The guide's number style and ion labels went to *Workspace layout* in `docs/guide/workbench.md`, since every
    suite shares them; the reserved `shown` and an export's sweeps went to `docs/guide/python.md`'s results file.
- **Open:** none.
- **Next:** the main session lands these commits and starts the review handed back for item 26 (`np-reviewer` at
  medium over `fd0b1aa..f4108ae`, report `docs/code_reviews/wp8.12-4.md`). The next helper reads that report, fixes
  or files any finding left, ticks item 26 in `docs/plans/phase-8/wp8.12-the-tree-of-results.md`, ticks the PR's
  review line (`gh api -X PATCH repos/willemsk/nanopnp/pulls/876 -F body=@<file>`), and hands back `DONE` for the
  ship to resume at CI.
