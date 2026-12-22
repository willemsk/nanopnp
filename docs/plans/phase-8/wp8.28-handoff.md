# WP8.28 hand-off

- **Step:** ship, a stack of two (stack 1019): pull request 1016 (part 1, `claude/relaxed-ramanujan-8s7hcb`, base
  `main`) and 1018 (part 2, `…-part2`, base part 1). Part 1's preflight is done; its review is next.
- **Done:** this note; the chain in 1016's description now names 1018.
- **Measured:** `test_a_test_that_ends_its_worker_runs_once_is_named_and_leaves_no_test_unrun` failed once in one push
  gate, then passed once in the gate and three times alone.
- **Decided:**
  - The author, 22 December 2026: "Run autonomous from now on. Use your best judgement on decisions and merge the PR
    stack once CI is green." The main session decides what a helper would ask and merges; such a decision is recorded as
    the session's under that delegation, never as the author's own ruling.
  - The digest's round 2 is published and collected: <https://claude.ai/artifact/VSrohgcMiCw2SG9zRbWZA2>, its record
    `docs/design/reviews/2026-12-22-study.md` on part 2. Link it under each part's **Verification**; publish no other
    round.
  - Part 2 applies the author's marks to some of part 1's screens and fixes two older raced browser tests
    (commit `22481e0e`, subject *the author's marks*).
  - For part 2's records, `np-ship/SKILL.md` §4 step 2: record an open review item for the failure above. The package
    does not touch that code. The suite's scheduler in `tests/conftest.py` let xdist send work to a worker that had
    just ended (`OSError: cannot send (already closed?)`, an INTERNALERROR, exit status 3, 20 passed). The trace is in
    `np-worker-ended.txt` in the git common directory.
- **Open:** none for the author.
- **Next:** the main session starts the early run on part 1's branch and the `/code-review` hunt on
  `origin/main...claude/relaxed-ramanujan-8s7hcb`, then `np-reviewer`. After it, a fresh `np-shipper`, with part 1
  checked out, records the review under 1016's **Verification** (§4 steps 1 to 3 and the record of the pass; steps 5
  and 6 wait for the top part), has part 2 updated as `stack.md`, *Updating the stack*, says, and does part 2's review.
  This note conflicts in that rebase: the text written last stays.
