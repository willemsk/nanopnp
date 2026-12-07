---
id: REV-8.04-8
title: The detach test's "no child process" assertion cannot fail
area: tests
severity: low
status: open
ruling: none; found by np-reviewer at WP8.04's review, left to the author
---

# REV-8.04-8: `--stop` leaving no child process is not tested

`tests/tier1/test_gui_detach.py:102`. The plan says `--stop` leaves no child process, but the server under test has
no children, so that assertion cannot fail.

*Recommendation:* cover it in WP8.10, with a detached server that has a run going.
