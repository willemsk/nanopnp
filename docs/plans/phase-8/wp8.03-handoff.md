# WP8.03 hand-off

**Step.** Ship, before the review: preflight done, PR #767's body brought to the tree, the review next.

**Done.**

- No code commit. The PR's body gained the third implement helper's Measured line, the gate box ticked, and the
  review's base and head under Verification.

**Measured.**

- Review base `3c5883897da39723b9154e41196dc1ed7468b984` (`main`, the branch is up to date with it); head
  `749aa7687793f797f96c345f61636a88d611cf32`, before this note's commit.
- Preflight: `changelog.d/wp8.03.md` and `knowledge/log.d/2026-12-06-wp8.03.md` exist; `CHANGELOG.md` and
  `knowledge/log.md` are unchanged against `main`.

**Decided.** Nothing.

**Open.** None. For the review to decide: the commit hook's Tier 1 failed once under `-n auto` on
`tests/tier1/test_gui_solver_process.py::test_fr25_a_run_records_its_thread_count_and_keys_as_at_one_thread` on a
change of Markdown and `.cjs` files alone, and passed alone and on the next run; no record holds it. The build's
first file change was a `sed` rename, not an edit tool (§8.2.50 AZ17).

**Next.** On the reply to `REVIEW`: check the reply shows base and head, commits, report path and each finding;
hand back `WORKER` for a small finding left; write the open items as `REV-8.03-<k>`; delete this note; commit
`docs: WP8.03 review recorded` with the plan's Outcome, both Status lines and `docs/plans/phase-8/current.md`
(`np-ship/wp.md` §4, steps 1 to 4); then hand back `WAIT` with `land: yes`.
