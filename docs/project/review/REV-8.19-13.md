---
id: REV-8.19-13
title: On Windows, the run that the route test starts sometimes does not start, for a reason not known
area: workbench
severity: medium
status: deferred
ruling: 'none; found by the platforms'' run at WP8.19''s ship, on 27 December 2026, and then in an earlier run on `main`. Deferred to the project''s re-plan by the main session on 27 December 2026, under the author''s delegation and open to their change'
---

# REV-8.19-13: on Windows, a run sometimes does not start, for a reason not known

*Area:* workbench. *Severity:* medium. *Found:* WP8.19's ship, on 27 December 2026, by CI run 52122822622 on
`e503172a5`, on Windows.

*What was seen.* `tests/tier1/gui/test_gui_route.py:test_ver126_k_the_route_leads_from_a_clean_project_to_its_runs_conductance`
failed, with the route saying *The run failed. The log says why.* The same test passed on Windows on `f2501e23f` and on
`bf219a151`.

*Seen before, on `main`* (added 27 December 2026). The same test had failed with the same words on `main` at `4dd6cbfe4`
(`v0.9.0-alpha.30`), in CI run 52007291801 of 26 December 2026, on Windows with Python 3.12 (job 160801227206) and 3.13
(job 160801227218). It passed there with 3.14 (job 160801227246), and on all three Windows legs of run 51927665713 the
same morning. So the fault was on `main` before this package's commits, and three Windows legs are known to have shown
it.

*What is known.* By forcing each kind of failure, the route was shown to give those words only for a run whose process
the server could not start (`gui/web/queue.py:Queue._pump`). A run that starts and then fails, or is killed, gives its
own words. So, by that evidence, the process could not be started.

*What is not known.* Which call of the start failed, and why. No red run kept the log's line, because each ran before the
change below that names the error, and the fault was not reproduced. Nothing is claimed to be fixed.

*What was done for the next time.* `b24525347` makes the log's line name the error's class, and the test, with
Molecular's build in Tier 1, ends with the end of the log where a run or build fails.

*A lead, by reading alone.* `io/store.py:atomic_write_bytes` replaces a file once, with no second try, and on Windows
that fails while another process reads the file. It was shown not to be this failure's cause, because a study's first run
replaces no file. It may still matter elsewhere.

*Recommendation:* read the error's class from the next red run before changing anything, and then mend the call it
names. Give `atomic_write_bytes` a bounded second try only where a failing test shows the need.

*Carried* (27 December 2026). CI run 52130133838 on `bdac41e88` passed every job, Windows included, with VER-126 (k).
Nothing was changed that would explain the earlier failure, so its cause stays unexplained, and nothing is claimed to be
fixed. Deferred to the project's re-plan by the main session and not by the author, on the author's delegation. The
decision is open to the author's change, and is recorded in
[WP8.19's ruling record](../../../specification/history/wp8.19-the-close.md).
