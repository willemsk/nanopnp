# WP8.26 hand-off, item 14's marks acted on

- **Step:** Implement. Items 1 to 14 are built and ticked; round 2 of the `meso` digest is collected
  ([the record](../../design/reviews/2026-12-21-meso.md)). What remains is the package's finish
  (`.claude/skills/np-implement/finish.md`, *Keeping the record straight* and *Finishing*).
- **Done:** `4088678` `feat: act on WP8.26's round-2 marks and tick item 14`: Outline's *Simplification*
  label reads *Tolerance* (`gui/web/fields.py`); in a form under 400 px a row of several fields sets its column heads
  in the row label's column and its fields in the first field's, so a layer's boxes start at one edge
  (`web/src/frame/frame.css`); REV-8.26-1 to REV-8.26-3 filed; the changelog fragment, the design document's Outline
  row and `docs/design/audit/wp8.26.json`'s `after_marks` written.
- **Measured:** `cut` mark: 0 listed and 0 failing in 40 runs (10 states of `meso.states.json` and
  `molecular.states.json`, both themes and densities). Browser suites `test_gui_meso.py`, `test_gui_molecular.py` and
  `test_gui_frame.py` under `NANOPNP_REQUIRE_BROWSER=1`: 94 passed. Tier 1 `test_gui_scenes.py`,
  `test_gui_follow.py` and `test_gui_meso_side.py`: 103 passed.
- **Decided:**
  - The author's marks were acted on autonomously, at the author's request; each choice is in the record's
    *Disposition*. `label-cut`'s `mend it another way` became a shorter noun, *Tolerance*, rather than a wider label
    column (the 232 px form cannot give it without cutting the box's seven figures) or a label above its box.
  - The note on the map's column of bar and key is answered, not built: the map's fit is limited by its height here,
    and the column is drawn by every map, so its lean form goes to the author as a choice panel (REV-8.26-1).
  - The wish for a label's term on hover is beyond the package (every suite's form, the glossary's entries, and
    `Form.tsx`, which REV-8.14-2 also waits on): REV-8.26-2.
  - The two pins stating rules beyond the screen (a label stands whole; a form's boxes start at one edge) are folded
    into the design document and the GUI reviewer's checklist by REV-8.26-3's chore after the merge (RUL-p801-5);
    the package's report must name it.
  - Browser tests in this container need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`,
    and the render's kit needs `npm ci` in `.claude/scripts/gui` first.
- **Open:** None.
- **Next:** The next helper (Opus 5.5 at high) runs `/np-implement wp 8.26` from `.claude/skills/np-implement/finish.md`:
  the delivered summary and **Status** line in `docs/plans/phase-8/wp8.26-mesos-outline-editor-and-charge-probe.md`
  (open items REV-8.26-1 to REV-8.26-3), the phase plan's WP8.26 line, `docs/plans/phase-8/current.md`, then the PR
  body under `.claude/workflow/finish.md`'s *PR contract*, written to `np-pr-title` and `np-pr.md` in
  `$(git rev-parse --git-common-dir)` if no PR is open, and `DONE` with `land: yes`.
