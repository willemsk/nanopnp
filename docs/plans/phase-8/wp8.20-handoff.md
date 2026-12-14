# WP8.20 hand-off

**Step:** ship, at `np-ship/wp.md` §4, after the builder's fixes of review findings 1 and 6 (PR #860). The hunt and
review ran on base `0e6f5ee9`, head `c67e1e5d`; the reviewer's commits are `ba2fb10a`, `5811976f` and `7c17d869`
(report `docs/code_reviews/wp8.20-2.md`).

**Done:**
- `0ba1ebdf` fix: a model's rename follows, and its deletion is refused by, the study's sweep (finding 1)
- `7cb84879` fix: keep the frame's problems and changes answer for a few seconds only (finding 6)

**Measured:**
- The builder ran four test files: 39 passed, 1 failed. The failure is
  `test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record`, a reproduction drift of 2.4e-5 against a
  1e-6 tolerance. It fails the same way at 3912c364, so these fixes do not cause it. It is known to drift unless
  `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` are 1; the land's push gate runs it.

**Decided:**
- Finding 1 now reads `sweeps/<study>.sweep.yaml` (both `values` and `assignments` forms) in rename and delete.
- Finding 6 keeps each answer only while under `_KEPT_S = 3.0` seconds old (`FrameSide._once`).
- The builder also amended VER-110 (e) to say a read some seconds later walks the problems again. The reviewer must
  confirm or drop it.
- Finding 14 is not fixed: list it under **Deliberately not done**.

**Open:** none.

**Next:**
1. Start `np-reviewer` (`effort: medium`) on the diff `3912c364..7cb84879` (the handed-back REVIEW). Confirm or drop
   the VER-110 (e) amendment.
2. Continue `np-ship/wp.md` §4 steps 1 to 5: update the disposition of findings 1 and 6 in
   `docs/code_reviews/wp8.20-2.md`, record `REV` rows for any finding left to the author, delete this note, update
   `docs/plans/phase-8/current.md` and the plan and phase Status lines, commit `docs: WP8.20 review recorded` with
   `usage.py --summary`, record the review pass under the PR's **Verification**, and land.
3. Tell the author the PR waits on CI (§5).
