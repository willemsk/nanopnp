# WP0.1299 hand-off: ship, part 2's review handed back

- **Step:** Ship, part 2 (pull request #1302, draft). Preflight is done for both parts: the tests the plan claims
  exist, and `CHANGELOG.md` and `knowledge/log.md` do not differ from `origin/main`. The hunt and `np-reviewer` were
  handed back as `REVIEW`, with base `654ff1490` (part 1's head).
- **Done:** `docs: record the saved SVG plot's typeface as a review item`, and this note.
- **Measured:** The records tests passed (14).
- **Decided, small choices that the plan left open:**
  - The review item's owner is Phase 12, the open phase.
  - The screen work follows the review, not precedes it, so that it measures the final tree.
- **Open:** Nothing.
- **Next:** After the review, take `np-ship/SKILL.md` §4 step 1 for any small finding left open. Then do the stack's
  screen work, which is still due because part 1's review fixes (`69969a7e7`) changed screens after round 1:
  1. Hand back one `RUN` (`alone: no`) for K1, K2 and `cut` over the nine states files, as item 8 did:
     `uv run python .claude/scripts/gui/render_workbench.py --kit <r> --states <file> --only k1,k2,cut --json`, after
     `uv run just web` and `npm ci --prefix .claude/scripts/gui`. Item 8's logs are in
     `<git common dir>/np-wp0.1299-measure/`, where `sum.py <log>...` prints each fault; the nine runs took about
     45 minutes. Write the new run to a second folder there, and add its result to
     `records/design/audit/wp0.1299.json`.
  2. Take `/np-gui review` on `git diff origin/main...HEAD` (`WORKER` for `gui-reviewer`). The fixes added no text, so
     no `gui-reader` is needed for them.
  3. Take `/np-gui publish warm-colours` as round 2 (`PUBLISH`). Recommended: keep round 1's cards, retaken from the
     fixed build, so that no unanswered question is lost. Round 1's `picks.json` is in
     `records/design/warm-colours/round-1/`, and the URL is <https://claude.ai/artifact/DnNq2DHARL7Tr5J3WbEch9>.
  4. Then §4 steps 3 to 6: delete this note, set the plan's **Status** line, record the usage summary, read the early
     run and make both parts ready from the bottom up. Part 1's fixes have not run the browser suite, so the early
     run on part 2's head is their first.
