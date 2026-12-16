# WP8.13 hand-off, plan draft

- **Step:** Plan, at `np-plan/wp.md`'s *Putting the decisions to the author*: the draft is committed and two
  questions are handed back.
- **Done:** `0cb727a` docs: WP8.13 plan draft (the plan's status, brief's scope, D1 to D8 and the grounding at
  `f8714cb`, in `wp8.13-todays-workbench-leaves.md`; the list of 52 lines in `wp8.13-what-todays-workbench-does.md`).
- **Measured:** The plan holds about 1,840 words, about 880 of them outside `### Grounding` (cap 1,650 with its
  allowance): the In brief, work items, verification and out-of-scope must fit in about 770, so D2 and D3 shrink once
  ruled. The list: 44 present, 1 later (WP8.27), 3 restored, 2 asked, 2 leave.
- **Decided:** Lanes serial (the author, before the plan). Model: Opus 5.5 at `xhigh` (the author). The build's
  estimate for the In brief: about three to four sessions (the removal, tests and records two; D2 one if kept here;
  D3 half; the digest half), so the In brief reads "a few sessions".
- **Open:**
  1. "Should the new workbench keep colour themes of your own, which only today's workbench offers? Today you can
     duplicate the light or dark theme in Settings and edit each of its 53 colours, as you asked on 5 November; the new
     workbench offers the system's choice, light and dark, and ignores a theme you made. Today's workbench is removed in
     this step, so the editor goes unless the new one gets it. (§8.2.33 AI1; the plan's D2)" Offered: "Keep, built in
     this step (Recommended)"; "Keep, built with the plugin step" (WP8.23); "Drop them".
  2. "Should the new workbench keep the store's size and its two clean-up buttons, which only today's Settings offers?
     Today Settings shows how much disk the project's stored results take, with 'Remove the unused results…' and
     'Remove every result…', as you asked on 10 November; the new workbench has only the size cap, which removes unused
     results after each run. They go with today's workbench in this step unless the new one gets them. (§8.2.38 AN5;
     the plan's D3)" Offered: "Keep, in Settings (Recommended)"; "Drop them".
- **Next:** Read this note, then `docs/plans/phase-8/wp8.13-todays-workbench-leaves.md` and
  `docs/plans/phase-8/wp8.13-what-todays-workbench-does.md`. Record the answers as RUL-8.13-1 (themes) and RUL-8.13-2
  (the store) in a new `specification/history/wp8.13-todays-workbench-leaves.md` with its `.holds.yaml`
  (`np-plan/rulings.md`); where a ruling drops a feature, its lettered ruling's line in `holds-now.yaml` (AI1, AN5)
  gains `superseded by RUL-8.13-<k>` and the clause it names (QR-16's last clause, §5.3.2's NOTE) is amended in the
  same commit. Where a ruling builds D2 here, the Phase 8 plan's WP8.13 entry widens and its old text goes to
  `phase-8-record.md`. Rewrite D2, D3 and the list's lines 20 and 21, then continue at `np-plan/write.md`'s *Work
  items*.

Notes for the work items, none held in the plan yet:

- Amend with the build, each in the item whose behaviour it states: VER-78 restated (D7), VER-43's self-test clause,
  VER-44's field-viewer clauses, ADR-004's decision and its v0.6 front-end NOTE, §2.6's NiceGUI row and NOTE, §5.1's
  `gui/` row, §5.3.5 (`layout`; "Until WP8.13 removes today's workbench"), QR-16's keyboard NOTE ("`--classic` keeps all
  three"), Appendix A's FR-31, FR-33 to FR-35 rows (they name `test_gui_screens.py`), RUL-P8.3-1's holds line and
  RUL-p827-4's (spent by D7's files).
- The records item: `changelog.d/wp8.13.md`; `THIRD-PARTY-LICENSES.md` (NiceGUI, `webgui` and its LGPL source
  paragraph, uPlot; Mol* and KaTeX paths); `knowledge/07-software-stack/05-gui-and-packaging.md` and
  `01-fem-backend-ngsolvenetgen.md` (claims tagged by removed tests become history, per
  `knowledge/00-orientation/04-provenance-and-how-to-extend-this.md`); `docs/design/workbench.md`'s renderers table
  and its lines naming today's shell; `CONTRIBUTING.md`'s `--classic --dev`; `frame.states.json`'s `not-moved`;
  `docs/project/modularity-layering.yaml` if `test_layering.py` finds an edge gone.
- Out of scope: the charge map's redraw on the rebuilt workbench, `redraw.cjs`'s successor (WP8.15); a term's
  unverified mark (WP8.27).
