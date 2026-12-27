# WP8.19 hand-off, implement, part 1

- **Step:** Implement. Part 1 of the stack (D2), on the package's own branch `claude/loving-ride-9az0rw`. Items 1 to 23
  and 25 to 27 are ticked. Item 24 waits for the answer below, and item 28 closes the part. No pull request is open yet.
- **Done:** `e67477e` (item 21), `b7808f9` (22), `90fa992` (23), `6f3f74c` (25), `c2bf4ea` (27), `6800357` (26)
  and `ecf2e94` (messages of 22 and 23).
  Items 25 to 27 do not rest on item 24.
- **Measured:** Item 27's numbers are in REV-p888-2: worst relative difference 7.2e-9 against `1e-6`.
- **Decided,** for every helper until part 4 ends:
  - The author is away since the evening of 26 December and wrote: "I will go to bed now. Work autonomously. Take
    decisions using your best judgement, and in the long-term usability and maintainability of the program." Hand back
    an `ASK` as usual. The main session answers it under that word, and such an answer is recorded as the session's
    choice on the author's delegation, open to their change, and never as the author's own ruling. Not covered: the
    word that their other Colab session has ended, and any merge.
- **For part 1's pull request (item 28):**
  - `reproduce --strict-environment` refuses a moved counter as it does a moved version, the lane's choice (§5.3.2).
  - REV-p1001-1's fault is Windows' alone, so CI's Windows leg is its test's first real check.
  - `docs/project/speed-up.json` still holds a speed-up between two machines (`pardiso.against_umfpack`, 0.54). Timing
    `whole` again corrects it or says that the two cannot be compared.
  - The refusal of a sweep's word stands in `run_document`, not where the case is resolved as REV-8.28-5 proposed.
  - `test_backend_registries.py`'s forwarding test compares two solves bit for bit and fails unless the thread counts
    are 1 (RUL-p888-1).
  - No case with an analyte in its mesh solves (REV-8.19-1, new, Phase 11's). Item 55 must give it a ruled status.
  - A linked variant that sets its own `chains` but takes its file from its parent keeps the old names when the parent's
    prepared file renames them. By reading alone; a build then refuses a missing chain or reads another one.
- **For item 24:** the library and the draft are ready. `Draft.keep_height`, `centre_shown` and the clearing by a typed
  height stand and are tested, but nothing in the form sets `keep_height` yet. `fetched_name` and `Project.inputs.fetch`
  take `assembly` and `source`; `OPM_CITE` and `OPM_SUFFIX` are in `structure/fetch.py`. The setting *Fetch structures
  by PDB ID* (`gui/web/settings.py`) must name both addresses. The first study's fetch (`frame.py`) stays RCSB's.
- **For every helper's tools:**
  - Browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
  - The commit hook checks the tree before the command runs, so format in an earlier call than the commit. Another
    hook refuses a whole Bash call that prints a long file, its other commands included.
  - `uv run just web-answers all` takes 90 s, so run it in the background, and changes about 147 files. Take only the
    lines whose words changed, and restore the rest.
  - Run `tests/tier1/validation/test_error_base.py` with an item that writes a message.
- **Open:** "When you prepare a file fetched from OPM in the workbench, should Prepare keep the membrane's place that
  the file came with?" Kept by default for such a file (recommended), or a choice *Height*, *Typed* by default for
  every file.
- **Next:** Item 24, by `/np-implement wp 8.19`: read `src/nanopnp/gui/workbench/suites/molecular.py` (`_fetch`, `_look`,
  `fetch`, `_prepare`) and `screens.md`, build the form as answered, and record the answer in
  `specification/history/wp8.19-the-close.md`. Then item 28.
