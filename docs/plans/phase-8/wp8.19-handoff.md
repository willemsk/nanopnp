# WP8.19 hand-off, implement, part 3 closed

- **Step:** Implement. Part 3 of the stack (D2), on `claude/loving-ride-9az0rw-part3`, is built: items 41 to 47 are
  ticked, and its pull request is written for the main session to open. Part 4 is next and has no branch yet.
- **Done:** `git log --grep "WP8.19 item 4[1-7]"`.
- **Measured:** in the review items' files, the plan's Outcomes and the pull request's *Measured*.
- **Decided,** for every helper until part 4 ends:
  - The author is away since the evening of 26 December and wrote: "I will go to bed now. Work autonomously. Take
    decisions using your best judgement, and in the long-term usability and maintainability of the program." An `ASK` is
    answered by the main session, and recorded as its choice on that delegation, never as the author's ruling. Merging
    remains the author's alone.
- **For part 4, before it measures:** the main session decided, on that delegation, that two findings in older code are
  fixed there. The helper that starts part 4 writes them as item 59, placed before item 48, with its line in the ruling
  record. They stand under **Verification** of pull request 1104 and as findings 5 and 15 of
  `docs/code_reviews/wp8.19-2.md`:
  1. Ticking every chain of a model whose prepared file holds only some writes `all`
     (`gui/workbench/suites/molecular.py`, `_chain`).
  2. A run whose study names a model inside another project always reads as out of date (`api/project/runs.py`).
- **For item 50:** no `ASK` is needed. The author wrote on 27 December 2026: "There are no colab runtimes active, and
  462 credits remaining. Note that you will have to poll the Colan runtime every 12 minutes or so to keep it alive. The
  future directions spike 4 run used a haiku sub-session for that."
  - The hand-back is the `RUN` of `.claude/scripts/gui/colab.sh --workbench <out>`, once.
  - Only a poll that runs a line in the kernel keeps a runtime alive (`report.md` in
    `docs/plans/sessions/future-directions/spikes/spike-4-md-calibration/`). First check whether `colab.sh` leaves the
    kernel idle for over 12 minutes; where it does, name in the hand-back the command that the main session polls with.
  - `colab.sh` releases the runtime on exit, on a failure too, and says so where that fails.
- **For items 53 to 58:**
  - The guide's pictures of Analysis, Continuum and Meso (`docs/guide/img/`) show the map's earlier column.
  - `docs/project/speed-up.json` still holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54). Timing
    `whole` again corrects it or says that the two cannot be compared.
  - REV-8.19-1 (Phase 11's) and REV-8.19-2 (low) need a ruled status.
  - The changelog note names `state.get` by project beside `state.shared`, a field's `lists` and a line's `label`.
- **For every helper's tools:**
  - Browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, exported in each Bash call.
  - Run `uv run just web` after a change under `web/`: the commit hook runs no Biome.
  - A render of the whole pore builds it for 12 minutes, a `RUN`. `NANOPNP_GUI_CACHE=<folder>` with a pore cut by
    `.git/np-item38/cutpore.py` in `<folder>/wp8.08/pore-<digest>` takes 18 s; `outline-measured` fails on it.
- **Open:** nothing.
- **Next:** On part 4's branch, `claude/loving-ride-9az0rw-part4`:
  1. Write item 59 into the plan, before item 48, with its line in `specification/history/wp8.19-the-close.md` and D2's
     row (part 4: items 48 to 59), then build it: the two findings above, each first shown by a failing test.
  2. Item 48: hand back the audit run as `RUN` (`alone: no`), with the first block of *The two runs* in the plan's
     *Implementation details*.
