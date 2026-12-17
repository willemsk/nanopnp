# WP8.30 hand-off, implement items 20 to 22

- **Step:** Implement. Items 20 and 21 are built and ticked, and item 22, the compaction checkpoint, is ticked. Item 23,
  the five steady runs, comes next and is the last work item.
- **Done:**
  - `9e13f44 test: a blob of the page's own origin is not a request outside (WP8.30)`
  - `39682f0 docs: the moved tree passes on ubuntu, macOS and Windows (WP8.30 item 20)`, `8a739fb docs: tick WP8.30 item 20`
  - `b9abb49 docs: WP8.30's changelog, knowledge notes, holds and criterion 21 (WP8.30 item 21)`,
    `0c1686c docs: tick WP8.30 item 21`
  - `6c00127 docs: tick WP8.30 item 22`
- **Measured:**
  - The PR's run 50167763831 on `4fbf0cf`, the four test legs' first run, by the step summary: `tests (tier1)` 200 s
    (2,277 passed), `tests (tier2)` 353 s (239 passed), `tests (gui-suites)` 539 s (113 passed), and `tests (gui-frame)`
    527 s (168 passed, 1 failed). That run does not count towards item 23.
  - Item 20's dispatched run 50167905351: the numbers are in its Outcome.
- **Decided:**
  - The `gui-frame` failure was `test_ver103_b_…` in `tests/gui/views/test_gui_views_map.py`. Its trace showed that the
    solved project's workspace opens Molecular, whose orientation view read
    `blob:http://127.0.0.1:<port>/…` about 3 s after the page opened, while the map drew. The map test's filter accepted
    no blob. `9e13f44` makes it, and `test_gui_frame.py::test_ver102_a_…`, which has the same race, accept
    `f"{origin}/"`, `f"blob:{origin}/"` (and `data:` for the map), as the six suites' tests and `gui_states._outside`
    already did. Both passed locally under `NANOPNP_REQUIRE_BROWSER=1`. Under D1 this was a flake fixed in the
    package, so the count of steady runs starts on the landed head.
  - REV-8.30-1 is not written: macOS's leg ran and passed. RUL-8.30-8 is `spent`.
  - RUL-P8.5-3's hold stays `open: WP8.30's item 23`. Set it to `the Phase 8 plan's criterion 21` once item 23 has
    passed. A holds file is YAML, not prose, so editing it after the five runs would restart them. Make that edit in
    `/np-ship`'s records, or accept the restart.
- **Open:** None.
- **Next:**
  1. The head this land pushes is the package's last that changes more than prose (D10). Read its PR run with
     `gh run list --branch claude/gifted-babbage-hixegd --event pull_request --limit 1`. Waiting on that run is a `WAIT`
     hand-back on `tests (tier1)`, `tests (tier2)`, `tests (gui-suites)` and `tests (gui-frame)`.
  2. Once that run has passed every leg, rerun it whole four times, one at a time
     (`gh run rerun <id>`). Read each attempt with `gh run view <id> --attempt <n> --json jobs`. Hand back `WAIT` for
     each attempt. If any leg fails, it is a flake: fix it in the package, and the count restarts on the new head
     (D1). Never rerun a failed leg alone.
  3. Write item 23's Outcome in the plan as a commit of prose alone. Give each test leg's seconds per run, each
     leg's median over the first three runs, and the slowest leg's median against item 2's 931 s.
