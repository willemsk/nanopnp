# WP8.19 hand-off, implement, part 2 to its checkpoint

- **Step:** Implement, part 2 of the stack (D2), on `claude/loving-ride-9az0rw-part2`, whose base is part 1's branch.
  Items 29 to 34 are ticked. Part 2's pull request is opened at item 40, not before. Part 1's is 1104, in review: its
  fixes are carried up into this branch by the main session.
- **Done:** a commit an item, `git log --grep 'WP8.19 item 29\|WP8.19 item 3'`.
- **Measured:** nothing the plan asks for. VER-121 (j) fails on Lumino without the patch file and passes with it.
- **Decided:**
  - What the build did other than planned stands as an Outcome after D9's grounding.
  - `just web` and `just web-test` share the private recipe `web-install`, which also checks Node's version.
- **Decided,** for every helper until part 4 ends:
  - The author is away since the evening of 26 December and wrote: "I will go to bed now. Work autonomously. Take
    decisions using your best judgement, and in the long-term usability and maintainability of the program." Hand back
    an `ASK` as usual. The main session answers it under that word, and such an answer is recorded as the session's
    choice on the author's delegation, open to their change, and never as the author's own ruling. Not covered: the
    word that their other Colab session has ended, and any merge.
- **For part 2's pull request (item 40):**
  - A chain and a base as `stack.md` says, and the earlier designs changed: WP8.22's D5 (item 32).
  - The author sends the pull request to Lumino; its text is in REV-8.16-3. No session could read Lumino's repository.
  - A plugin of someone else that kept a preference by `state.get` now keeps it by project: a line for item 58's
    changelog note, beside `state.shared`.
- **For item 55 or a later part:**
  - `docs/project/speed-up.json` still holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54). Timing
    `whole` again corrects it or says that the two cannot be compared.
  - REV-8.19-1 (Phase 11's) and REV-8.19-2 (new in part 1, low) need a ruled status.
- **For every helper's tools:**
  - Browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, exported in each Bash call, since no call
    keeps the last one's environment. Without them a browser test skips.
  - The commit hook checks the tree before the command runs, so format in an earlier call than the commit. Another
    hook refuses a whole Bash call that prints a long file, its other commands included.
  - A Bash call without `timeout` ends at 2 minutes: name one, or run the command in the background.
  - A component test's page starts with its session storage cleared; `npx vitest run <file> -t <words>` in `web/` runs
    one test in about 5 s. After a change to a file under `web/`, `uv run just web` runs Biome's check, which the
    commit hook does not.
  - `uv run just web-answers all` takes 90 s, so run it in the background, and changes about 110 files. Take only the
    files whose words changed, and restore the rest.
  - Run `tests/tier1/validation/test_error_base.py` with an item that writes a message.
- **Open:** none.
- **Next:** Item 35 of [the plan](wp8.19-the-close.md), on this branch: `web/src/frame/Properties.tsx` (`useNotesSaid`,
  `Say`, `SharedNote`), after REV-8.18-2, REV-8.32-2 and *The words of two fixes*. Then items 36 to 38; item 38 ends
  its helper with an `ASK` that names a rendered picture of each variant at a path the main session can open.
