# WP8.09 hand-off

**Step**: implement, item 10 done and ticked; K4 missed on three AA criteria, put to the author as `ASK`
(RUL-P8.1-8) before item 11.

**Done**

- The walk's commits, taken from the `np-reviewer` worker: `c76982b`, `2d692e2`, `6105e1f`, `f5cbca0`, `2e9b8cb`,
  `133787e`, `05fcb67` (fixes), `e25b91c` docs: WP8.09's criteria walked (`docs/design/audit/wp8.09-criteria.md`,
  REV-8.09-2, REV-8.09-3)
- `e875850` docs: WP8.09's K4 mark, three AA fails put to the author (`wp8.09.json`'s K4 and faults, item 10's
  Outcome)
- `4adfc9f` docs: WP8.09 item 10 ticked

**Measured**

- K4: 55 criteria, 37 pass, 3 fail (AA: 1.4.10, 1.4.12, 4.1.3), 15 not applicable.
- After the walk's fixes, browser required: `test_gui_views_map.py` with `test_gui_frame.py` 41 pass in 185 s;
  `test_gui_meso.py` with `test_meso_charge.py` 20 pass in 160 s. The walk saw `test_ver103_e` or `test_ver103_j`
  (a drag) fail in 7 of 10 runs of the map's file, 1 of 7 at its base; not seen in this run, undiagnosed.

**Decided**

- K4 stands `met: false` in `wp8.09.json` until the author rules; item 10 is ticked, its done-criterion (each mark
  held) met. A fix the author chooses is a new item 10b before item 11, as WP8.01's 10b was.
- The ASK's option 1, if chosen: (a) the frame keeps one polite `status` per properties pane that says a note
  which appears or changes after the form's first draw, its tone, title and first line (`web/src/frame/Form.tsx`,
  `FormNote.tsx`), and Meso's side adds a note at the deployed drawing's end, "The deployed charge is drawn."
  (`suites/meso.py`); (b) the bar's ends wrap within the column and the row, the room grown to hold them
  (`web/plugins/views/map/map.css:149-154`, `furniture.ts:72-111`); (c) below a narrow width of the views, Meso's
  *beside* views open as tabs of one area (`web/src/frame/commands.ts:openViews`), RUL-8.09-1 amended for narrow
  windows in `specification/history/wp8.09-meso.md` and WB-93. Option 2 is (a) and (b) alone, 1.4.10 left to
  WP8.16 by REV-8.09-3; option 3 is none, both REV items WP8.16's.

**Open**

The question handed back, verbatim:

> Meso fails three of the accessibility criteria the phase asks every screen to pass (WCAG 2.2 level AA, the
> mark K4). (1) After Measure, Seed from the map or the deployed charge's drawing, the answer appears in the form
> but a screen reader says nothing. (2) The map's colour key cuts off the ends of its labels: on the deployed
> charge always (the unit's power), with wider letter spacing by 5 px. (3) In a window 320 px wide, Meso's three
> side-by-side views leave the map 72 px wide, its key's labels overlapping. The rule is: fix a missed mark in
> the package, or ask you. Fix them here, or leave them to the audit package, WP8.16?

Options: *Fix all three here (Recommended)*; *Fix two here, the narrow window by WP8.16*; *Leave all three to
WP8.16*.

**Next**

With the author's answer: write it in `specification/history/wp8.09-meso.md` as RUL-8.09-4 (and its
`.holds.yaml` line), set K4's `ruling` in `docs/design/audit/wp8.09.json`, and add item 10b to the plan for the
fixes chosen (option 1 or 2: *Decided*'s (a) to (c)); build it with VER-102's and VER-103's new letters in
`specification/07-verification/02-tier-1.md`, tested in `tests/tier1/test_gui_frame.py` and
`test_gui_views_map.py` with `NANOPNP_REQUIRE_BROWSER=1`, and a fixed REV's `status: fixed`; hand back `WORKER`
for `np-reviewer`'s walk again of the criteria fixed. With option 3: set both REV items' `ruling` to the
author's deferral to WP8.16 and go on at item 11 (`.claude/skills/np-implement/finish.md`, *Keeping the record
straight*, then `/np-gui publish`).
