# WP8.30 hand-off, the amended plan's review fixed

- **Step:** Plan, the fresh-context review of the amendment (D9 to D14, items 13 to 23) applied: its five findings
  fixed, steps 3 to 5 of `np-plan/review.md`. Items 1 to 12 built; item 13 onward unticked.
- **Done:** `43b2ce5 docs: WP8.30 implementation plan, review fixes`, with the report
  `docs/code_reviews/wp8.30-2.md`. PR #899's body updated through the API: the report and its outcome under
  **Verification**, the In brief's cost line, the *Fresh-context review* box left unticked.
- **Measured:**
  - The plan holds 7,887 words outside its Outcomes (2,616 grounding, 2,215 details), the caps waived by RUL-8.30-3;
    its In brief 275.
  - `uv run just docs`, `links.py` (0 broken), `decisions.py --check`, `duplicates.py` and `pytest -m records`
    (3 passed) pass on `43b2ce5`.
- **Decided:**
  - The report is `wp8.30-2.md`, the unit's second report as §8.4.6 names it, not `wp8.30-plan-2.md`; the package's
    review at `/np-ship` is then `wp8.30-3.md`.
  - Finding 3 is fixed by planning every tag form, not by narrowing VER-79 (d) to paths, so that the author's guard
    ("no knowledge tag … names a missing test") stays whole. One tag fails it today and is item 18's to put right.
  - Finding 4's premise is corrected: on this pull request a prose commit also runs the test legs, because `changes`
    reads the whole diff. The five steady runs are of the package's last head that changes more than prose; a fix
    beyond prose at `/np-ship` restarts them there, five more runs, which the In brief's cost now says.
  - Item 20 dispatches plainly first and with `-f full=true` only where the run holds no Windows and macOS leg.
  - The chore of RUL-8.30-7 must leave a dispatch with no inputs its three platforms: `np-ship/phase.md`'s step 3
    dispatches so and reads the `platforms` legs for a phase's close. Its prompt, corrected, for the main session to
    start apart from WP8.30: `/np-chore Windows and macOS are tested nightly, not on each push to main (RUL-8.30-7):
    in .github/workflows/ci.yml a push to main runs the per-push selection on ubuntu alone; a dispatch with no inputs
    keeps the platforms job's three systems, which np-ship/phase.md's close dispatches and reads (step 3; AY4, AZ8,
    RUL-P7.1-5); the nightly and full-matrix jobs stand. Amend SPECIFICATION.md §7.6's table (a push to main: ubuntu)
    and CON-13's traceability row (VER-43 nightly and before a release), and set RUL-8.30-7's holds line to those
    clauses.` Its `ci.yml` hunks sit apart from WP8.30's `tests` job.
  - Item 14 is independent of the move: its three reruns of run 50124241966 may already be under way, with nothing
    landed while they run. Each push to the pull request cancels a rerun still going.
  - Seen and left: 14 lines of test files name a test's path in a string or comment (eight `citation`, two
    `model_file`, `test_ledger.py`'s sample, three comments). Nothing reads them as paths, and a `citation` is written
    into a document a test builds, so the plan's script does not map them.
- **Open:** None.
- **Next:** The main session lands `43b2ce5` and this note, then ticks the *Fresh-context review* box in PR #899's
  body, stating the reviewed head `74a2a7e` and the five findings fixed. Then `/np-implement wp 8.30` resumes at
  item 13 (`/np-carry`), on Opus 5.5 at high, with the plan at
  `docs/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md`.
