---
id: REV-8.19-13
title: The guided route could say that a run failed as it ended well
area: workbench
severity: medium
status: fixed
ruling: 'none; found by the platforms'' run at WP8.19''s ship, on 27 December 2026, and then in an earlier run on `main`. Deferred that day by the main session, under the author''s delegation, and fixed the same day once a red run''s log showed the cause'
---

# REV-8.19-13: the guided route could say that a run failed as it ended well

*Area:* workbench. *Severity:* medium. *Found:* WP8.19's ship, on 27 December 2026, by CI run 52122822622 on
`e503172a5`, on Windows.

This item was first titled *on Windows, a run sometimes does not start, for a reason not known*. That reading was wrong:
*The cause*, below, takes its place. The paragraphs from *What is known* to *Carried* stand as they were written.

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

*The cause* (27 December 2026). CI run 52140158600, on Windows with Python 3.13, failed in the same test with the same
words, and was the first red run to keep the end of the log. The log shows a run that started, finished its 13 stages,
wrote its folder and was marked *done*. The words were false. The route worked out its steps while the queue's own
thread went on moving the run, and it asked the run's state twice. At the first look the run was running, so the route
took it as the run to follow. At the second it had ended, and the route gave the words that it keeps for a run that
failed and that no check refused. It passes over a run already done at the first look, so only a run that ended between
the two gives these words with a log that says *done*. The paragraph *What is known* missed this, because it forced only
runs that fail.

*What was shown, and what was not.* A test ends the run between two looks of one read, at two places and with no clock.
On the older code the one place gives the words *The run failed. The log says why.* for a solved run, and the other says
that no run had started. Nothing in this depends on Windows, so any platform could show it, for one read of the route.
The failure itself was not repeated on Windows. That the earlier red runs had the same cause is an inference, because
they kept no log. It rests on the same words, on the same code, and on the test's times on `main`: the two red legs took
58 and 59 s, and the green Windows legs of both runs took 36 to 59 s. A run is about 60 % of the test (24 of 40 s on a
Linux machine), so a run that never started would have ended it much sooner.

*Fixed:* WP8.19's part 4. `gui/web/queue.py:Queue.snapshot` gives a copy of every entry as they all stand at one moment,
and the route takes one before it looks for the run's record. The queue's lock is held for the copy alone, and never
while the disk is read. The same order was found wrong in five more places, each with a test that fails without its fix:

- Study's *Runs* could say *no record* of a run that was solved, and *not run* of a sweep's point that was solved.
- The study's overview could count no run and name the newest one *solved*.
- The watch of a run could stop one look before the run's end, and so not tell the page of it.
- A line of the queue could show a running run with the result of a done one.
- A stage that was just built could be said to be not built (`gui/web/builds.py:BuiltModel.states`).

Each such answer stood until the page read again. No result, record or file was ever wrong.
