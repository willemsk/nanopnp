# WP8.09 hand-off

**Step**: implement, item 10b ticked; item 11 next.

**Done**

- `def65c20` fix: a map's crowded names stand within its plot (WP8.09 item 10b), the walk's one fault, by
  `np-reviewer`.
- `37a6f42f` docs: WP8.09's K4 walked again (WP8.09 item 10b): the rows 1.4.10, 1.4.12 and 4.1.3 of
  `docs/design/audit/wp8.09-criteria.md` and K4 in `docs/design/audit/wp8.09.json`, by `np-reviewer`.
- `60049b90` docs: WP8.09 item 10b ticked, with its Outcome.
- Landed with these: `bd5cd0ba` fix: name a write's reloads in shoot.cjs's step list (the rebase's review).

**Measured**

- K4: 40 pass, 0 fail, 15 not applicable; Level A 23, 0, 8; Level AA 17, 0, 7; 8 faults fixed.
- After `def65c20`, the browser required: `test_gui_views_map.py` 16 pass in 76 s, `test_gui_meso.py` 15 pass in
  189 s (the walker's runs).
- At 320 × 256 the three failed checks' names stand at y 764 to 797, 801 to 834 and 838 to 871, in a plot from
  759 to 871.

**Decided**

- Left to the author, not a fail of any row: Meso opened at 1440 × 900 and then zoomed to 400 % keeps its three
  areas (WB-96 acts when views open), the bar's row 54 px wide cutting the high end by 15 px; *Reset layout* mends
  it. A fix would measure the bar's room by its content or re-tab on narrowing, either moving WB-96. Item 12 may
  carry it as a review item for WP8.16, should the author's verdicts ask for it.

**Open**

None put to the author.

**Next**

Go on at item 11 of `docs/plans/phase-8/wp8.09-meso.md`: read `.claude/skills/np-implement/finish.md`, *Keeping the
record straight*, and do it; then `/np-gui publish` steps 1 to 6 and 9 for WP8.09 (`.claude/skills/np-gui/`), commit,
and hand back `PUBLISH` (`.claude/workflow/handbacks.md`).
