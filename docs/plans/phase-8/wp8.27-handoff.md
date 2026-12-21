# WP8.27 hand-off, ship

- **Step:** Ship, §5 (drive to green) after the review was recorded. The author asked whether the previous CI run's issues were fixed; they were not.
- **Done:** None this step. Nothing in the code or tests changed.
- **Measured:** CI run 50884988427 on 220b3048, job `tests (gui-frame)` 157066611048: 3 failed, 179 passed. All three are `tests/gui/views/test_gui_views_others.py::test_ver103_y_the_windows_picture_holds_each_webgl_view_as_the_screen_shows_it` (map, molecule, revolved): the share of pixels differing by more than `SEEN` (16 of 255) between the window picture (`gallery:picture`) and the screenshot is 0.0337, 0.0353 and 0.0358, against `WINDOW_SHARE = 0.03` at line 1363. The log is at /tmp/claude-0/s/100018018881/scratchpad/guiframe.log.
- **Decided:** This is neither formatting nor lint nor a flaky runner, so it goes to `np-builder` (§8.2.56 BF1). The file last changed in fc01204f (item 7).
- **Open:** Whether the 3 % window share is exceeded because item 7 changed the window's chrome (more pixels differing, a real picture regression) or because the CI renderer differs; the builder must find which before touching the threshold.
- **Next:** Start the `np-builder` WORKER below; land its fix, then hand back `WAIT` on PR #949 for the `tests (gui-frame)` check.
