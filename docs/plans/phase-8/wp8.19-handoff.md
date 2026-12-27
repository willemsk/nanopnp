# WP8.19 hand-off, implement, item 59 built and item 48 to run

- **Step:** Implement. Part 4 of the stack (D2), on `claude/loving-ride-9az0rw-part4`, which stands on part 3's `5cbbd85`.
  Item 59 is ticked. Item 48's run is handed back and not ticked.
- **Done:** `8a5e6ed` docs: a tab duplicated on another website is an accepted limit (REV-8.19-3); `60ff6e8` fix: ticked
  chains are the ones built, and a run is compared with the model it read (item 59); this commit.
- **Measured:** the Library's file, to try the script: 11 states, 200 s, no mark missed. Its results stand.
- **Decided,** for every helper until part 4 ends:
  - The author is away since the evening of 26 December and wrote: "I will go to bed now. Work autonomously. Take
    decisions using your best judgement, and in the long-term usability and maintainability of the program." An `ASK` is
    answered by the main session, and recorded as its choice on that delegation, never as the author's ruling. Merging
    remains the author's alone.
- **The scripts of the runs** stand in `<git common dir>/wp8.19/`, untracked: `audit.sh` (item 48), `builds.sh` (what
  item 49 reads) and `speed.sh` (item 49, checked for its syntax alone). Each passes over what has its result, so a
  stopped run is started again as it was. `<result>.head` holds the commit that a result was measured on.
- **For item 49:** the `RUN` (`alone: yes`) is `<git common dir>/wp8.19/speed.sh`, once `builds.sh` has ended with
  `exit 0` and nothing else runs on the machine, part 3's review included.
- **For item 50:** no `ASK` is needed. The author wrote on 27 December 2026: "There are no colab runtimes active, and
  462 credits remaining. Note that you will have to poll the Colan runtime every 12 minutes or so to keep it alive. The
  future directions spike 4 run used a haiku sub-session for that."
  - The hand-back is the `RUN` of `.claude/scripts/gui/colab.sh --workbench <out>`, once, after `builds.sh`, whose
    `fine` and `pore` it packs. Its dry run (`NANOPNP_COLAB_DRY=1`) comes first.
  - No poll is needed, by reading: the script uploads and then holds one kernel call, at most 900 s, that runs
    throughout, and stops the runtime on exit. The spike lost runtimes 19 to 37 minutes after the last kernel call.
- **For items 53 to 58:**
  - The guide's pictures of Analysis, Continuum and Meso (`docs/guide/img/`) show the map's earlier column.
  - `docs/project/speed-up.json` still holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54). Timing
    `whole` again corrects it or says that the two cannot be compared.
  - REV-8.19-1 (Phase 11's) and REV-8.19-2 (low) need a ruled status. REV-8.19-3 is closed.
  - The changelog note names `state.get` by project beside `state.shared`, a field's `lists`, a line's `label`, and item
    59's two fixes: a chain ticked that the prepared file lacks is named and refused until the next save, and a run that
    read another project's model is compared with that model.
- **For every helper's tools:**
  - Browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, in each Bash call.
  - Run `uv run just web` after a change under `web/`: the commit hook runs no Biome.
- **Open:** nothing.
- **Next:** Read the end of `<git common dir>/wp8.19/audit-run.log`: a line for each states file, then `exit 0` twice, for
  the audit and for the builds.
  1. A failing mark is a fault (D6): fix it with its test, delete the results that the fix reaches, and hand the same
     `RUN` back. A K3 action that failed while the machine was shared is first run again alone.
  2. Where every mark holds, tick item 48 and hand back item 49's `RUN`.
