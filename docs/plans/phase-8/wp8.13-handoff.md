# WP8.13 hand-off, item 14 done

- **Step:** Implement. Item 14 (the records) is done and ticked; item 15 (the digest) is next and last. No package PR
  is open yet: `finish.md` opens it at the package's end, after the digest's marks and the review.
- **Done:**
  - `3104968` docs: the records of today's workbench leaving (WP8.13 item 14).
  - `2d44ae2` docs: WP8.13 item 14 ticked.
  - This note.
- **Measured:**
  - `uv run just docs`: exit 0 (2,848 relative links, 0 broken; 45 user-facing files, 0 findings; the strict
    build passed).
  - `links.py --anchors`: 6 findings, all older than WP8.13 (README's changelog anchors, two phase-1 plans).
  - `pytest -m records`: 3 passed. `test_error_base.py`, `test_layering.py`, `test_public_api.py`: 38 passed.
- **Decided:**
  - The guide's `workbench.md` lost *Rebuilt workbench vs classic workbench*, *Classic workbench suites* and *Known
    limitations of the classic workbench*; no link pointed at their anchors. It gained *Settings* (search, *Modified
    only*, your own themes, *The store*) under *Workspace layout*, and each suite's section ends with its picture.
  - The knowledge note `05-gui-and-packaging.md` keeps its NiceGUI, Quasar and `webgui` sections, framed as what the
    removed shell measured, as it already did for PySide6: `wp7.01`'s plan links one of their anchors, and the library
    facts still hold for those versions. Its table and the licence summary drop them as dependencies.
  - `docs/design/workbench.md` drops the renderers table's four rows of the first shell (`webgui`, the canvas,
    uPlot, NiceGUI's Mermaid) and the `webgui` controls table; the decision log's rows stay verbatim.
  - The changelog note's *Fixed* bullet names the five faults the item 13 walk fixed.
- **Open:** None.
- **Next:** Begin item 15 in `docs/plans/phase-8/wp8.13-todays-workbench-leaves.md`: `/np-gui publish frame`
  (`.claude/skills/np-gui/publish.md`), its cards the plan's D1 to D3 on screen (About's licence line, *Modified
  only*, a suite whose plugin did not load, *Colours* and *Duplicate this theme*, *The store* and its question), drawn
  from a `render_workbench.py --kit` render of `frame.states.json`'s Settings states. Step 2's Haiku describers are
  a `WORKER` hand-back; steps 7 and 8 are the main session's `PUBLISH`. Earlier rounds of the topic are under
  `docs/design/frame/round-<n>/`. On this host the pytest browser tests need
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`, and `.claude/scripts/gui` needs `npm ci`.
