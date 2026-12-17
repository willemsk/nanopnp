# WP8.30 hand-off, plan of the reorganisation

- **Step:** Plan, the in-flight amendment finished: D9 to D14 ruled, items 13 to 23 written, the Phase 8 plan
  amended. Items 1 to 12 built; item 13 onward unticked. Next is the plan's fresh-context review (RUL-p855-1).
- **Done:** `e64c64c docs: WP8.30 implementation plan, the tests reorganised`. PR #899's body updated through the
  API (its In brief is the plan's; the review's box is unticked).
- **Measured:** The plan holds 7,049 words outside its Outcomes (2,268 grounding, 1,939 details), the caps waived by
  RUL-8.30-3. `uv run just docs`, `links.py`, `decisions.py --check` and `pytest -m records` (3 passed) pass.
- **Decided:**
  - The author's answers: one package over its limit (RUL-8.30-3); Windows and macOS nightly only, the close kept,
    by a chore (RUL-8.30-7); the macOS check retried at item 20 and owed if no runner takes it (RUL-8.30-8). The
    discussion's three changes are transcribed as RUL-8.30-4 to RUL-8.30-6.
  - Three module fixtures open pages from `browser` (`test_gui_plugins.py`'s `loaded` and `noted`,
    `test_gui_views_map.py:run_fields`), not two as the draft said; they keep `browser.new_page`.
  - The guard of D14 is VER-79 (d), three `records` tests added to `test_written_architecture.py`, no new file.
  - Item 17's interim TID251 ignore is `"!tests/{gui/**/*,tier1/test_gui_*}.py"` (probed with ruff 0.17.6).
  - Item 14 is independent of the move: its three reruns of run 50124241966 may already be under way, with nothing
    landed while they run.
  - The chore of RUL-8.30-7, for the main session to start apart from WP8.30: `/np-chore Windows and macOS are tested
    nightly, not on each push to main (RUL-8.30-7): in .github/workflows/ci.yml the platforms job runs on mode
    nightly alone, so a push to main runs the per-push selection on ubuntu; the nightly and full-matrix jobs and
    np-ship/phase.md's close stand (AY4, AZ8, RUL-P7.1-5). Amend SPECIFICATION.md §7.6's table (a push to main:
    ubuntu) and CON-13's traceability row (VER-43 nightly and before a release), and set RUL-8.30-7's holds line
    to those clauses.` Its `ci.yml` hunks sit apart from WP8.30's `tests` job.
- **Open:** None.
- **Next:** The main session runs the plan's fresh-context review on the landed head (`np-plan/review.md`;
  RUL-p855-1), with the plan at `docs/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md` and its ruling
  record `specification/history/wp8.30-the-gui-tests-made-fast-and-steady.md`; a review fixer applies any findings
  and ticks nothing; then `/np-implement wp 8.30` resumes at item 13 (`/np-carry`), on Opus 5.5 at high.
