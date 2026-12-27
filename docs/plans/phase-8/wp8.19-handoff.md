# WP8.19 hand-off, implement, part 1 closed

- **Step:** Implement. Items 1 to 28 are ticked, and part 1 of the stack (D2) is closed. It is built on the package's own
  branch, `claude/loving-ride-9az0rw`. Its pull request's title, body and base are in `np-pr-title`, `np-pr.md` and
  `np-pr-base` of the git common directory; the main session opens it after the land.
- **Done:** `fafa6df` (a linked variant's chains, item 21), `35e9d43` (item 24) and this commit (item 28).
- **Decided:**
  - Item 24's answer is the main session's, on the author's delegation of 26 December: a file from OPM keeps its height by
    default. The record holds it as a NOTE, open to the author's change.
  - The gap of the last note was real and is mended: a linked variant's own chains follow its parent's prepared file.
    A study's own override of the chains, or a sweep over them, has the same fault: REV-8.19-2, new, low. Item 55 must give
    it and REV-8.19-1 (Phase 11's) a ruled status.
  - §5.3.5 cited RUL-8.19-7 (the history's 1 GB) for the fetch; it cites RUL-8.19-8 now.
- **Decided,** for every helper until part 4 ends:
  - The author is away since the evening of 26 December and wrote: "I will go to bed now. Work autonomously. Take
    decisions using your best judgement, and in the long-term usability and maintainability of the program." Hand back
    an `ASK` as usual. The main session answers it under that word, and such an answer is recorded as the session's
    choice on the author's delegation, open to their change, and never as the author's own ruling. Not covered: the
    word that their other Colab session has ended, and any merge.
- **For the review of part 1:** the points under *For the reviewer* in the pull request's body.
- **For item 55 or a later part:** `docs/project/speed-up.json` still holds a speed-up between two machines
  (`pardiso.against_umfpack`, 0.54). Timing `whole` again corrects it or says that the two cannot be compared.
- **For every helper's tools:**
  - Browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, exported in each Bash call, since no call
    keeps the last one's environment. Without them a browser test skips.
  - The commit hook checks the tree before the command runs, so format in an earlier call than the commit. Another
    hook refuses a whole Bash call that prints a long file, its other commands included.
  - `uv run just web-answers all` takes 90 s, so run it in the background, and changes about 110 files. Take only the
    files whose words changed, and restore the rest.
  - Run `tests/tier1/validation/test_error_base.py` with an item that writes a message.
- **Open:** none.
- **Next:** Part 2, on its own branch from part 1's landed head, by `/np-implement wp 8.19`: item 29 of
  [the plan](wp8.19-the-close.md) (`web/patches/`, `patch-package` and the `justfile`), after its rows REV-8.16-3 and
  REV-8.16-6 in *Implementation details* and `screens.md`.
