# WP8.20 hand-off

**Step:** implement. Items 1 to 9 are built and ticked. Item 10 comes next; item 12 is the next compaction checkpoint.

**Done:**
- `3962958` feat: the stream recovered, one read a write, and the tree's models made, cloned, renamed and deleted
  (WP8.20 item 9)
- `c8db84e` docs: tick WP8.20 item 9, the stream, the reads and the tree's models

**Measured:**
- `test_gui_frame.py` alone: 57 passed in 91 s (`-n 4 --dist load`, `NANOPNP_REQUIRE_BROWSER=1`), seven of them
  item 9's new (r) tests.
- `test_gui_frame.py` with `test_gui_screens.py` and `test_project.py`, before the last front-end change
  (`commands.ts`'s project read): 223 passed and 1 failed in 325 s. The failure was (q)'s drawer test, whose
  `tree.right <= form.left` missed by 3e-6 px. That test now compares the edges in 1/64 px units.
- `test_error_base.py`, `test_layering.py`, `test_public_api.py` with `test_gui_frame_side.py`: 42 passed in 33 s.
- `uv run just web`: no warning.
- A check with the old double read restored: the one-read test failed with 2 reads of `api/read/panes/form`.

**Decided:**
- The (r) tests run on the module fixture `robust`, as (q)'s run on `tight`. Its tests write disjoint models:
  `physics/made`, `physics/cloned`, `continuum/charged-tube` renamed to `renamed`, and `physics/spare`. The stream
  test and the reads test write only the fixture's `panes.count`. The test of the heads' `+` reads `charged`.
- The rest is in the plan's item 9 Outcome, under D10.

**Open:** none.

**Next:** the main session lands these commits. The next helper then starts item 10. First it reads the plan's
*Item 10* details, D5 and D6 with their Grounding, and the (r) clause (`uv run .claude/scripts/clause.py VER-102`).
Then it reads `web/src/frame/Form.tsx` (`Control`, `TextControl`, `Label`, actions), `ChangedOnly.tsx`,
`Properties.tsx:hasFields`, `Dialogs.tsx:Ask`, `Palette.tsx:areaOf`, `TitleBar.tsx`, `Settings.tsx`, `main.tsx`, and
the fixture's and the example plugin's `set_value` (`tests/tier1/test_gui_frame.py:PANES_SOURCE`,
`examples/plugin/nanopnp_example_plugin/__init__.py`). Item 10's tests go in `test_gui_frame.py` beside item 9's,
on `robust`, using its helpers `COUNT`, `WAIT_MS`, `_api` and `NOTICE_SAYS`. (j)'s
`test_ver102_j_a_served_forms_value_reset_and_action_reach_its_write_naming_the_project` changes to assert `"3"`
and `"-5"`. Run `uv run just web` before any browser test. Run browser tests with `NANOPNP_REQUIRE_BROWSER=1` and
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, and include `examples/plugin`'s tests
where `set_value` changes. Item 14's records must name the four dock commands and their chords in the guide
(`docs/guide/`). They must also name `ProjectModels.delete`'s new `check` keyword.
