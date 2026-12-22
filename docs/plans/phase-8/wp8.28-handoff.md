# WP8.28 hand-off

- **Step:** plan, reviewed in a fresh context and its twelve findings applied; it waits for the author's merge.
- **Done:** `796b695` docs: WP8.28 implementation plan, review fixes.
- **Measured:** the plan holds 6,600 words against a target of 3,500: 1,741 in *Grounding*, 1,520 in *Implementation
  details* against 1,000, and 3,339 elsewhere against 1,500; its In brief holds 273. The fixes added about 1,130
  words. The build's estimate is 795 minutes serial and 660 in two lanes. `uv run just docs` and
  `uv run pytest -m records` passed on the fixed tree, 14 tests.
- **Decided:**
  - On Fable 5.2 at high, the author's choice for the fixes. No ruling moved and none was asked.
  - Finding 1 is fixed both ways the review offered: every reader on *Runs*' path takes the kept record, and
    VER-121 (e) leaves the out-of-date answers aside, then asserts one answer's reads apart. Its oracle counts the
    reads of each `run.json`'s text, because some readers bind `read_record` at import.
  - Finding 2 is fixed more widely than proposed: a member file that says `ok` is *solved* however a later entry
    ended, which covers a process ended before it wrote and reads the same after a restart.
  - Finding 6 took the first proposal: a point picked stays the pick while its sweep is shut, and *Runs* marks the
    sweep's row.
  - Finding 3 lists no number that a single run records; a note says so. WB-141 is amended to match.
  - The speed of the out-of-date answers for a long sweep's points stays WP8.15's, named in *Out of scope*.
- **Open:** none.
- **Next:** the main session lands `796b695` and this note, ticks the *Fresh-context review* box of pull request
  1011 and makes it ready (`.claude/workflow/pr.md`, *Making it ready*). After the author's merge,
  `/np-carry wp 8.28` builds item 1 of `docs/plans/phase-8/wp8.28-studys-runs-and-setup.md` on the package's branch;
  part 2 is branched at item 11.
