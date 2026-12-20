# WP8.14 hand-off, implement item 23 (the marks collected)

- **Step:** Implement. Item 23 is ticked: the digest `molecular`, round 3, is collected (`/np-gui collect` steps 2 to
  5) and every note and pin is acted on. All 23 items are built; the finish (`np-implement/finish.md`, *Keeping the
  record straight* and *Finishing*) is next. No package PR is open yet.
- **Done:** `118b459` *feat: act on WP8.14's round-3 marks and tick item 23* (the record
  `docs/design/reviews/2026-12-20-molecular.md`, REV-8.14-3, REV-8.24-2 extended, the code, tests, guide, changelog
  note, design rows, audit entry `after_the_digest`, `current.md`); this note.
- **Measured:** after the fixes, `ensemble-frames`, `view-layered` and `protonation-frames`: K1 0 of 10 runs failing,
  `cut` 0 listed in 20 runs; K3 and K11 over `molecular.states.json` met in both themes (2 min 27 s). The plot spans
  about 950 px (it had 470). `tests/gui/suites/test_gui_molecular.py` 19 passed after three tests' unpacking of
  Protonation's views followed the new order; `test_gui_molecular_side.py` and `test_gui_scenes.py` 61 passed;
  `-m records` 7 passed; the three static Tier 1 checks passed.
- **Decided:**
  - The `change` on `net-charge-plot`: Protonation's views open as Structure, *Net charge against pH* (down), then
    *Titratable groups* (right), so the plot spans the view area; `Chart(key="above")` draws each panel's key in one
    row above it (plugin interface version 0, additive; `web/src/scenes.d.ts`'s `key`). A key in a row was chosen
    over labels on the curves or a hover label.
  - The key's entries: *Frames*, *Mean*, *Range*, *At the case's pH*, *Groups' pKa*.
  - *Frame shown*'s hint is None where the ensemble kept each of the file's frames and the file records no time; it
    still names the file's frame and time otherwise (D8). The plan's D8 text is left as decided; the record holds
    the change.
  - View's note *For this model, until the workbench closes.* is dropped (the author corrected the pin to "Is it
    needed to state this?"); `docs/guide/workbench.md` now says how long the colours last.
  - The browser suite needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` here (Playwright
    wants build 1255, absent); `.claude/scripts/gui/` needed `npm ci` for `axe-core`.
- **Open:** none.
- **Next:** the next helper, on Opus 5.5 at high, reads `.claude/skills/np-implement/finish.md` and does *Keeping the
  record straight* and *Finishing* for WP8.14: the plan's and the phase plan's **Status** lines and summary as that
  file says, `current.md`, the knowledge log note `knowledge/log.d/<date>-wp8.14.md` if absent, the static Tier 1
  checks, then writes the PR's title and body (`.claude/workflow/finish.md`, *PR contract*; `in-brief.md`) to
  `np-pr-title` and `np-pr.md` under `$(git rev-parse --git-common-dir)`. The PR's report names the follow-up chore
  for the legend rule: REV-8.24-2's language polishing package folds it into `docs/design/workbench.md` and the GUI
  reviewer's checklist after the merge (RUL-p801-5).
