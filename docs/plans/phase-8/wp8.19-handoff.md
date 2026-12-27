# WP8.19 hand-off, implement, part 2 closed

- **Step:** Implement. Part 2 of the stack (D2), on `claude/loving-ride-9az0rw-part2`, is built: items 29 to 40 are
  ticked.
- **Done:** item 39's commit, `git log --grep 'WP8.19 item 39'`; this commit, the hand-off and item 40's tick.
- **Measured:** in the pull request's *Measured* and the plan's Outcome of item 38.
- **Decided,** for every helper until part 4 ends:
  - The author is away since the evening of 26 December and wrote: "I will go to bed now. Work autonomously. Take
    decisions using your best judgement, and in the long-term usability and maintainability of the program." Hand back
    an `ASK` as usual. The main session's answer is recorded as its choice on the author's delegation, open to their
    change, and never as the author's ruling. Merging remains the author's alone.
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
  - A poll keeps a runtime alive only if it runs a line in the kernel; one that lists the runtimes does not. A runtime
    was reclaimed 19 to 37 minutes after its last such call (`ruling-1.md` and `report.md` in
    `docs/plans/sessions/future-directions/spikes/spike-4-md-calibration/`).
  - Before the `RUN`, check whether `colab.sh` leaves the kernel idle for more than about 12 minutes at any point. Where
    it does, name in the hand-back the exact command that the main session polls with.
  - The runtime is released at the end, on a failure too: `colab.sh` stops it on exit and says so where that fails.
- **For items 53 to 58:**
  - The guide's pictures of Analysis, Continuum and Meso (`docs/guide/img/`) show the map's earlier column.
  - `docs/project/speed-up.json` still holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54). Timing
    `whole` again corrects it or says that the two cannot be compared.
  - REV-8.19-1 (Phase 11's) and REV-8.19-2 (low) need a ruled status.
  - The changelog note names `state.get` by project beside `state.shared`, a field's `lists` and a line's `label`.
- **For every helper's tools:**
  - Browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, exported in each Bash call.
  - Format in an earlier call than the commit, and run `uv run just web` after a change under `web/`, since the commit
    hook runs no Biome.
  - A render of the whole pore builds it for 12 minutes, a `RUN`. `NANOPNP_GUI_CACHE=<folder>` with a pore cut by
    `.git/np-item38/cutpore.py` in `<folder>/wp8.08/pore-<digest>` takes 18 s; `outline-measured` fails on it.
- **Open:** nothing.
- **Next:** Part 3, once the main session has landed this, opened and linked part 2's pull request, and branched part 3
  from its head: start at item 41, `tests/conftest.py:_EndedTestRunsOnce`, with REV-8.28-7 and D10 of the plan.
