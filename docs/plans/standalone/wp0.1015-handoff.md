# WP0.1015 hand-off

- **Step:** Implement, part 3 of 3, on `claude/awesome-galileo-kxtn5l-part3`. Item 22 is ticked. Item 23 is open: its
  records that need no CI run are written. Parts 1 and 2 stand as drafts 1027 and 1028, GitHub stack 1029; part 3 has no
  pull request yet.
- **Done:** `test: the push gate's slow tests listed again (WP0.1015 item 22)`, and the commit of this note, which adds
  `changelog.d/wp0.1015.md`, the knowledge note *Component tests over recorded answers* with its log line, and the times
  before in *Where the per-push suite's time goes*. `changelog.d/gui-legs-by-time.md` no longer gives a number of legs, and
  `what-todays-workbench-does.md` says in one Outcome where its tests went; its table is left as it is.
- **Measured:** Criterion 1's command from `5be778de9` prints nothing: 360 browser test functions then, 66 now. The slowest
  of the eight browser legs before: a median of 340 s of tests, 416 s as a job. `web/tests/answers/` as it stands:
  about 7.0 MB in 1,013 files, 239,924 lines.
- **Decided:** The author's answer of 23 December 2026 to the main session, "Yes shorten and fold.": write the recorded
  answers more compactly, each table row on one line, and mark `web/tests/answers` as generated, so that GitHub folds it
  in a diff. Nothing is built for it. It starts in part 1 and is carried up through parts 2 and 3.
- **Open:** None.
- **Next:**
  1. The compact answers, from part 1 up. The format stands in `tests/gui/gui_answers.py:record` and
     `.gitattributes`. In the records, only the plan gives it: the last sentence on the recorder under *Implementation
     details*, item 1 ("an indent of 1"), and the sizes in *Grounding*, D4. The new knowledge note and the changelog
     note give neither bytes, lines nor format. The descriptions of 1027 and 1028 may give sizes. The answer has no
     ruling row or decision in the plan yet.
  2. Item 23's CI runs, on part 3's head after that change, since the five runs must be of the last head that changes
     more than prose:
     - First one early run. Once it passes, `uv run just gui-seconds <run>` writes `tests/gui/seconds.json`: commit it and
       land. An early run of an older head of part 3 serves as well, where no browser test has changed since.
     - Then hand back the `RUN`
       `/home/user/nanopnp/.git/wp0.1015-five-runs.sh claude/awesome-galileo-kxtn5l-part3 > /home/user/nanopnp/.git/wp0.1015-five-runs.log 2>&1`.
       It starts one early run, reruns it whole four times, prints each test leg's seconds, and stops at the first run
       that does not pass. It takes about 40 to 60 minutes, estimated from the legs' times. Its reads were tried, its
       dispatch and reruns were not. If the file is gone, write it again: one dispatch as in `np-ship/SKILL.md` §4, then
       `POST actions/runs/<id>/rerun` four times.
  3. With the log: put the times after beside those before in *Where the per-push suite's time goes* (its description
     names WP8.30's alone), correct the estimate of about 3 minutes a leg in `ci.yml`'s comment, write item 23's
     Outcome, tick it, and take *Finishing* of `np-implement/SKILL.md`: the plan's **Status** and delivered summary, part
     3's `np-pr-title`, `np-pr.md` and `np-pr-base` (`claude/awesome-galileo-kxtn5l-part2`), and the chain in 1027 and
     1028.
