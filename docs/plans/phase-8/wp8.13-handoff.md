# WP8.13 hand-off, item 15's marks collected and acted on

- **Step:** Implement. Item 15 is ticked: round 4's marks are collected (`.claude/skills/np-gui/collect.md` steps 2
  to 5) and acted on. Every item of the plan is now ticked; next comes `.claude/skills/np-implement/finish.md`.
- **Done:** `0230edc4` `feat: WP8.13's round-4 marks acted on (WP8.13 item 15)`: the review record
  `docs/design/reviews/2026-12-16-frame.md`, REV-8.13-1, Settings' 15 descriptions shortened
  (`gui/web/settings.py`), *Colours* and *Duplicate this theme* in the controls' column, the store's line and
  questions reworded, About's tagline gone, a form's number box widened (`web/src/frame/frame.css`, `.np-FieldHead`),
  and `test_gui_frame.py`'s store line text followed.
- **Measured:** K1 and K2 over the states `layout-a`, `settings`, `settings-keys`, `settings-colours`,
  `theme-shipped`, `theme-yours`, `settings-store` and `store-ask`: 14 K1 runs and 28 K2 runs, 0 failing.
  `test_gui_settings.py` and `test_gui_frame.py` under `NANOPNP_REQUIRE_BROWSER=1`: 96 passed. `test_gui_analysis.py`,
  `test_gui_molecular.py` and `test_gui_study.py` likewise: 50 passed.
- **Decided:**
  - `range-cut`'s `change` is fixed in WP8.13, since the author wrote "Widen." (the earlier hand-off left it to the
    owning package unless the author said otherwise). Beside its label, the controls' column is at least
    `7ch + 18px + var(--gap) + 1.5em + 6px + var(--icon-button)` wide, so the label's column gives way in a narrow pane
    and a long label such as Molecular's *Point group* wraps onto two lines. The other boxes are REV-8.13-1.
  - Two general rules (short setting descriptions; no box cuts its value) go to a follow-up chore after the merge,
    folding them into `docs/design/workbench.md`'s words and the GUI reviewer's checklist (RUL-p801-5). Name it in
    the package's report and PR.
  - `structure-none` is answered, not changed: a PQR file is the protonation stage's output supplied, so *Structure
    file* is empty.
  - The research the feel note asks for draws on the session's own knowledge of other programs (no web search tool
    was available); the record says so.
  - The About board shot was not re-rendered: `render_workbench.py --only boards` takes over 4 minutes. The change
    removes one sentence.
- **Open:** None.
- **Next:**
  1. Follow `.claude/skills/np-implement/finish.md` from *Keeping the record straight*: the WP plan's delivered summary
     and **Status** line, the phase plan's WP8.13 line, `docs/plans/phase-8/current.md`, then *Finishing*'s checks.
  2. Check with `gh api repos/{owner}/{repo}/pulls?state=open` whether the package's PR is open, then write its title
     and body to `$(git rev-parse --git-common-dir)/np-pr-title` and `np-pr.md`
     (`.claude/workflow/finish.md`, *PR contract*), naming REV-8.13-1 and the follow-up chore, and hand back `DONE`
     with `land: yes`.
