# WP8.27 hand-off, ship

- **Step:** Ship, §5 (drive to green) after the review was recorded. CI on 2bc559c4 is red in one job.
- **Done:** None this step beyond this note. No code or test changed.
- **Measured:** `tests (gui-suites)` job 157110740110: 1 failed, 142 passed, 882.70 s of pytest. `tests (gui-frame)` passed, so the window-picture fix held. Every other job passed. The log is at /tmp/claude-0/s/100018018881/scratchpad/guisuites.log.
- **Decided:** The author, 21 December 2026: "CI has run, check it. To speed CI up, we should split up gui-suites into more shards." The failure is neither format nor lint, so it goes to `np-builder` (§8.2.56 BF1) together with the shard split, which the author asked for.
- **Open:** Whether the failure is a real fault or runner timing. It is `tests/gui/suites/test_gui_continuum.py::test_ver118_n_mesh_quality_opens_under_mesh_and_its_last_sicn_bar_entered_outlines_its_elements`, a 30 s `wait_for_function` timeout at line 756 waiting for the map probe's `outlined` count after ArrowDown, End, Enter on the quality plot. 4d582557 changed `web/src/frame/Form.tsx` (a section of notes alone draws no body) between the previous run and this one. The job was not rerun.
- **Next:** Start the `np-builder` WORKER; land its fix, update PR #949's Verification, then hand back `WAIT` on PR #949 for the browser legs and `CI result`.
