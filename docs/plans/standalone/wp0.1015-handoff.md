# WP0.1015 hand-off

- **Step:** Ship. §1 to §3 of `np-ship` are done for the whole package, on part 3's head. The one review of parts 1 to 3
  (RUL-0.1015-5) is handed back and not yet run.
- **Done:** `docs: WP0.1015 hand-off, preflight before the one review`, the commit that holds this note.
- **Measured:**
  - The reviewed range, `3ce3555eb..head`: outside `web/tests/answers/`, 123 files, about 17,500 lines added and 12,400
    removed.
  - By part, outside the answers: part 1 (`3ce3555eb..0e39ab380`) 42 files, part 2 (`0e39ab380..b6109f624`) 53, part 3
    (`b6109f624..head`) 62.
  - The gate on `7ed1fedd2`: 257 s, of it 92 s the component tests.
- **Decided:** Preflight needed no record fix. Pull request 1045 is part 3; GitHub stack 1043 holds 1042, 1027, 1028 and
  1045. 1042's branch and body are never touched. All review fixes stand on part 3.
- **Open:** None.
- **Next:** Read the reviewer's reply (report `docs/code_reviews/wp0.1015-2.md`), then take `np-ship` §4 steps 1 to 6:
  1. Hand a small finding left in the package's own code back as `WORKER` to `np-builder`; record the others as
     `REV-0.1015-<k>`.
  2. Delete this note, set the records of step 4 (a standalone package has only its plan's **Status**), and put
     `uv run .claude/scripts/usage.py --summary` in item 23's Outcome and in 1045's **Measured**. Commit as
     `docs: WP0.1015 review recorded`.
  3. Record the pass under **Verification** in 1027, 1028 and 1045.
  4. Make parts ready from the bottom up (`stack.md`, *Making the stack ready*). Part 1 is above 1042, so it lands with
     `--group --below origin/claude/modest-euler-499wug`, not `--onto-main`, while `main` stays at `854cc028a`.
