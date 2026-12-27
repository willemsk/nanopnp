# WP8.19 hand-off, implement, part 2 at item 38's choice

- **Step:** Implement, part 2 of the stack (D2), on `claude/loving-ride-9az0rw-part2`, whose base is part 1's branch.
  Items 29 to 37 are ticked. Item 38 is drawn and handed back as an `ASK`. Part 2's pull request is opened at item 40.
- **Done:** a commit an item, `git log --grep 'WP8.19 item 3[567]'`; this commit, the hand-off.
- **Measured:** The map's plot at 1440 × 900 on a pore cut to residues 100 to 130, whose map is limited by its width:
  Charge map 214 px today, 274 in A and in B; Outline 214, 282 and 303. A list of eight biases needs 257 px in a box of
  170, so `cut` fails it today and in B.
- **Decided:**
  - A step between the project map and an item's view in one suite is a place of its own (item 36).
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
  - REV-8.19-1 (Phase 11's) and REV-8.19-2 (low) need a ruled status.
- **For every helper's tools:**
  - Browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, exported in each Bash call.
  - Format in an earlier call than the commit, and run `uv run just web` after a change under `web/`, since the commit
    hook runs no Biome.
  - `npx vitest run <file> -t <words>` in `web/` runs one component test.
  - A render of the whole pore builds it for 12 minutes, a `RUN`. `NANOPNP_GUI_CACHE=<folder>` with a pore cut by
    `cutpore.py` in `<folder>/wp8.08/pore-<digest>` takes 18 s.
- **Open:** three questions: the furniture beside a map, long names in Analysis' tree, and a long list in a table's
  cell. Their pictures are `panel-*.png` in `.git/np-item38/` of the main checkout, with each whole screen beside them.
- **Next:** Record the three answers in the plan as an Outcome after *The panel of item 38* and tick item 38 with item
  39's commit. Then item 39: `variants.patch` in that folder draws every variant behind the address's `?v38=a` or `b`.
  Take the marked parts from it and leave out the switch. Not in the patch: the map's picture (`paint`) with the key
  below the plot; the two heights sent by the server (`gui/web/plane.py`, *Worst plane*) and not parsed from a title;
  a field that says it is a list, in place of a pattern on its text; `cutBoxes` reading a `textarea`; the tests, the
  state `long` (`s38.json`), WB-120 and WB-127.
