# WP8.25 hand-off

**Step:** plan; the plan is finished and committed with its rulings and its specification amendments, and it waits
for the main session's review.

**Done:**

- `3ac39ac` docs: WP8.25 plan draft.
- `7ce840c` docs: WP8.25 implementation plan ([the plan](wp8.25-python-beside-the-workbench.md);
  [the ruling record](../../../specification/history/wp8.25-python-beside-the-workbench.md) and its holds; VER-115
  in Tier 1's table and Appendix A; WB-121 to WB-123; the phase plan's entry, its decision 11 and
  [the phase's record](phase-8-record.md); [the position page](current.md)).

**Measured:**

- The plan: 3,452 words against 3,850; 948 in `### Grounding`; 846 in `### Implementation details` against 1,100;
  1,658 outside both against 1,650, inside the 10% allowance; an In brief of 272 against 275.
- The position page: 460 words against 500, its In brief 182 against 250.
- Checks run on the working tree before `7ce840c`: `decisions.py --check`, `ruff check .`, `duplicates.py` and
  `prose-only.sh` each exit 0; `pytest -m records`, 6 passed; `test_written_architecture.py`, 7 passed;
  `uv run just docs`, exit 0 in 45 s. The commit hook passed. The push gate has not run: it is the land's.
- The self-check's eight items pass. Its item 5 changed VER-115 (c), which now names a path of each kind the
  follower reads, and (k), which now has a served workbench's stop end the notebook's server.

**Decided:**

- The author's three answers, recorded as RUL-8.25-1 to RUL-8.25-3: "Short, by the plot's name (Recommended)",
  "Analysis's plots (Recommended)", and "IPython's prompt, where it is installed", the last against the
  recommendation.
- The estimate after the third answer: about 3 sessions, 12 to 20 agent hours and 3 more touches (this plan's
  merge, the digest's verdict, the package's merge).
- The pull request's title and body are written to `np-pr-title` and `np-pr.md` in the shared git directory,
  `/home/user/nanopnp/.git`. The body ticks the documentation build and the self-check alone; the gate's box and
  the *Fresh-context review* box are unticked, for the main session.
- Close calls, told in the `DONE` report: a new browser tab, not a docked notebook; stamps polled, not `watchfiles`;
  an export carries `notebooks/*.py`; the console needs no setting to enable it; eight decision rows; the words
  outside the two long sections nine over their cap, inside the allowance.

**Open:** nothing is with the author. No question blocks the build.

**Next:** the main session lands `7ce840c` and this note's commit, opens the plan's pull request from `np-pr-title`
and `np-pr.md`, and reviews the plan on the landed head, as the paragraph on `/np-carry` in
`.claude/skills/np-plan/review.md` says (RUL-p855-1). With findings, a fresh `np-planner` starts at step 3 of *The
review* with them in its prompt, writes `docs/code_reviews/wp8.25.md` and fixes
`docs/plans/phase-8/wp8.25-python-beside-the-workbench.md`. With none, the main session ticks the *Fresh-context
review* box. After the author's merge, `/np-implement wp 8.25` starts at item 1.
