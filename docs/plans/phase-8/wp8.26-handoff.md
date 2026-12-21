# WP8.26 hand-off, ship: red CI

**Step:** ship. The review is recorded; CI on head a8b8cb76 is red on `tests (gui-frame)` only.

**Done:** Nothing committed beyond a8b8cb76 apart from this note.

**Measured:** `tests (gui-frame)`: 1 failed, 171 passed.

**Decided:** The failure is real, not a flake: `tests/gui/frame/test_gui_plugins.py::test_ver101_h_the_examples_interface_file_is_the_workbenchs` asserts `examples/plugin/src/workbench-api.d.ts` is byte-equal to `web/src/workbench-api.d.ts`; item 9 (87deaadc) changed the latter's comments only. It is neither format nor lint, so it goes to `np-builder`.

**Open:** None.

**Next:** `np-builder` copies `web/src/workbench-api.d.ts` over `examples/plugin/src/workbench-api.d.ts`, runs that test with `NANOPNP_REQUIRE_BROWSER=1`, checks no other copy of the file differs, commits `fix: close the review gaps in the plugin example's interface copy`, and hands back `land: yes`. Then a ship helper hands back `WAIT` on PR #935.
