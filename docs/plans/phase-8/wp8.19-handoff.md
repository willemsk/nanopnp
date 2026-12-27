# WP8.19 hand-off, implement, part 3 up to item 45's worker

- **Step:** Implement. Part 3 of the stack (D2), on `claude/loving-ride-9az0rw-part3`: items 41 to 44 and 46 are ticked.
  Item 45 is with a Sonnet worker, handed back as `WORKER`; item 47 closes the part.
- **Done:** `git log --grep "WP8.19 item 4[12346]"`, one commit an item.
- **Measured:** in the review items' files and the plan's Outcomes.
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
- **Next:** Check item 45's commit: run `uv run .claude/scripts/usage.py --summary claude-loving-ride-9az0rw-part2` and
  `session_events.py` as REV-p927-1 and REV-p927-2 now say, and tick item 45. Then item 47:
  - Run `uv run pytest tests/tier1/architecture/test_worker_ended.py tests/tier1/validation/test_error_base.py
    tests/tier1/architecture/test_layering.py tests/tier1/api/test_public_api.py`.
  - The pull request's body is drafted in `.git/wp8.19-p3/np-pr.md`. Fill its two `<ITEM 45: …>` places, copy it to
    `.git/np-pr.md`, write `claude/loving-ride-9az0rw-part2` to `.git/np-pr-base`, and to `.git/np-pr-title`
    `feat: WP8.19 — The close of Phase 8: the tooling of tests and sessions (part 3 of 4)`.
  - Tick item 47, name part 4's start (item 59, then item 48) in this note, and hand back `DONE` with `land: yes`.
