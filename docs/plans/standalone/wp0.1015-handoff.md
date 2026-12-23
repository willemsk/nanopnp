# WP0.1015 hand-off

- **Step:** Implement, part 3 of 3, on `claude/awesome-galileo-kxtn5l-part3`. Item 21 is done: both lanes are joined.
  Items 22 and 23 are left. Parts 1 and 2 stand as drafts 1027 and 1028, GitHub stack 1029; part 3 has no pull request
  yet.
- **Done:** The lanes' seven commits (items 14 to 20), then `test: slow component tests tagged ci, and an outside edit
  held again` and `docs: join lanes A and B`. Both lanes' worktrees and branches are removed.
- **Measured:**
  - All 310 component tests, alone on four cores: 310 s, twice. The 211 without `ci`: 78 s.
  - The seven browser files of the suites: 24 passed, 119 s. The Python files of items 14 to 20: 472 passed, 84 s.
  - `du -sb web/tests/answers`: 6,995,898 bytes of the 8 MB allowed.
- **Decided:**
  - Two of Continuum's component tests begin on the file as it was and take the word in while the page is open, as
    their browser tests did. The live server's half stands in Tier 1: the follower's topics in
    `test_gui_continuum_side.py`, and a file another process changed reaching the event stream in VER-115 (j). No
    browser test was kept for it.
  - No test joins *What stays*: `tests/gui/` holds 66 test functions, and criterion 1's command prints nothing.
  - `ver107_f` may take 60 s: it took up to 28 s in a run beside other files.
- **Open:** None.
- **Next:** Item 22 of `docs/plans/standalone/wp0.1015-browser-tests-to-component-tests.md`:
  1. In `.github/workflows/ci.yml`, keep the legs `gui-1` and `gui-2` alone, and correct `tests/README.md`'s leg names.
  2. Delete the helpers of `tests/gui/gui_*.py` that no test uses. The lanes name `pixel` of `gui_continuum.py`, and
     `choose`, `FOCUSED` and `SELECTED_ROWS` of `gui_physics.py`; search for each, and for the rest, before deleting.
  3. Run `uv run just ci-tests`, which records `tests/ci_tests.txt` again, in the background or as a `RUN`.
  4. Run `tests/gui/states/` with `NANOPNP_REQUIRE_BROWSER=1` and
     `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell`, and the browser files a deleted helper touched.

  Item 23 follows. `docs/plans/phase-8/what-todays-workbench-does.md` names moved tests by their old browser files, from
  parts 2 and 3; its test names are still right, so decide there whether to correct the files.
