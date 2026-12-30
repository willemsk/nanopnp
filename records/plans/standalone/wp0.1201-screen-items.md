# WP0.1201 — The screen items with no owning phase

**Status: delivered, 30 December 2026.** Planned by Opus 5.6 at `xhigh`, the author's choice, and built by Opus 5.6 at high.

The workbench's screens lose nine open items' faults: the layer list takes one line a layer, views stand one under another
below 768 px, Analysis opens on a plot, two runs' numbers stand in a table, a time has one form, a label's term explains
itself, and a blocked tool says why. The package discharges VER-142 and amends VER-102, VER-103, VER-106, VER-107, VER-112,
VER-114, VER-116, VER-117, VER-121 and VER-125. No result changes. The author marked all 12 cards *keep*
([the marks](../../design/reviews/2026-12-30-screen-items.md)), and `kit.cjs` finds no fault
([the audit](../../design/audit/wp0.1201.json)).

Live constraints for later packages: a project's `layers` may hold `shown: false`, which earlier versions refuse; the wide
arrangement is the saved one, and `web/src/platform/stacking.ts` maps it to the column; a line over a picture is `cased`; a
label takes a glossary `term` only where the entry explains what the label names; and a recorded number keeps its zeros in
every table. REV-8.19-6 stays open (RUL-0.1201-1), and REV-0.1201-1 to REV-0.1201-4 are new.

It inherits the ten items that
[RUL-p1150-18](../../../specification/history/pr1150-v1-0-after-the-new-electrolyte.md) and RUL-0.1151-10 name, and
carries [RUL-0.1201-1 to RUL-0.1201-3](../../../specification/history/wp0.1201-screen-items.md). Its plan's review is
[here](../../code_reviews/wp0.1201.md).

It has no phase plan above it: the author's ruling sets its scope. `SPECIFICATION.md` governs; every identifier here is
a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** The workbench's screens lose the small faults that earlier reviews left. The list of a structure's
layers takes one line for each layer, opens in place and can hide a layer. In a narrow or strongly zoomed window, views
that you laid side by side stand one under another, and your wide arrangement comes back with the width. Analysis opens
on a plot, and two runs' numbers stand in a table. A run shows one time on both screens. Technical names in a form
explain themselves behind the information symbol, with a link to the guide. Blocked tools say why, and some buttons have
shorter names.

**Cost.** About 2 sessions, 9 to 13 agent hours and 10 times you act, estimated from Phase 8's mean of 1.7 sessions, 8.1
hours and 11.6 touches a package. Nothing is installed, and no result changes.

**What could go wrong.** A view closed or moved in a narrow window could be lost from the wide arrangement; tests cover
each. A project that holds a hidden layer does not open in the current alpha. Renamed buttons may surprise you: one card
of the page of screens that you will mark lists them all.

**Your call.** You settled what the package takes, how the layer list looks and what a narrow window does. The graphics
fault on the rented card stays open, as you chose. Two small questions remain. Should that fault wait with the later
phase that chooses the 3D drawing library? *Recommendation:* yes, because that phase may replace the part that failed.
Will you merge this plan? *Recommendation:* yes, because nothing else waits for your answer.

## The author's request

> the screen items with no owning phase

The author's words for starting it, passed on by the session that asked for it, are in the ruling record.

## Scope

Ruled by the author (RUL-0.1201-1). The ten items list 32 points. Each was checked again for this plan, on renders of
today's screens or in the code, except the graphics fault, which needs the card. All but one still stand (D10).

**It delivers:**

1. A layer list of one line a layer, opened in place (REV-8.14-3; D2).
2. Views laid side by side on a wide page put into one column on a narrow one, and put back after; a plot's key under
   its curves where it would leave them no width (REV-8.19-5; D3).
3. A drawer that leaves the title bar and the suite bar in sight and has a close button, and a tree that folds after a
   pick in a stacked window (REV-8.19-11; D15, D16).
4. The points of REV-8.19-8, REV-8.19-9 and REV-8.19-10 on Analysis, Meso, Molecular and Study, as D6 to D15 settle
   them.
5. The meaning of the technical term that a form's label names, with a link to the guide (REV-8.26-2; D4).
6. One form for the time of a run and of a built stage (REV-0.1151-2; D5).
7. A test of a map shown in the bottom panel in the window's picture (REV-p945-1; D18).

**It is complete when:**

1. VER-142 (a) to (o) and VER-103 (y) with the bottom panel's case pass in CI.
2. The nine items' files say `fixed`, and `kit.cjs` over the frame's states finds nothing that it did not find before,
   its result kept in `records/design/audit/wp0.1201.json`.
3. The author has marked the digest, and each mark is acted on or recorded as a review item.

**Why it is neither a chore nor a phase's work.** It held decisions for the author and takes more than one session, and
the re-plan of 28 December 2026 found that no phase owns these items. It changes no entry and no completion criterion of
an open phase.

**What it overlaps:**

| Work | What it shares with this package | Order |
|---|---|---|
| WP0.1202, the Dockview trial (pull request 1202) | It measures the workbench at a pinned commit and changes nothing under `web/`. D3's two functions work on the saved arrangement (`SavedArea`), which its D7 keeps, so a later switch of the dock keeps them. How an area is known and how a drag is placed rest on Lumino, in `workspace.ts` and `dock.ts`, and a switch writes them again | Either order |
| WP15.02, the skill and the server (its build not yet open) | `specification/` and `changelog.d/`. Its plan names no file of `gui/` or `web/` that it changes | Either order; the later merge rebases |
| WP12.01, the water at rest (its build not yet open) | `specification/07-verification/02-tier-1.md`. No file of `gui/` or `web/` | Either order; the later merge rebases |

## Execution brief

**Scope.** The section above. **Dependencies.** None is waited for.

**Requirement pointers.** FR-31, FR-32, IF-09, QR-13, QR-16; VER-142, which this plan defines; VER-102 (l) and (q),
VER-103 (y), VER-106 (b) and (c), VER-112 (i), VER-114 (k), VER-116 (g) to (i), VER-117 (i), VER-121 (h) and (m),
VER-122, VER-125 (d); WB-21, WB-24, WB-49, WB-61, WB-71 to WB-73, WB-82, WB-83, WB-103, WB-104, WB-113, WB-119, WB-120,
WB-125, WB-127, WB-140, WB-141, WB-143, WB-159, WB-160.

**Amended with this plan.** VER-142, new in §7.2, with its rows in Appendix A; REV-8.19-6, which stays open
(RUL-0.1201-1); and REV-0.1201-1, new, for Phase 9. Each work item amends the clauses and the WB rows of what it builds.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What the package takes | Nine items. REV-8.19-6 stays open, and no run is made on the card | Against the recommendation; ruled by the author (RUL-0.1201-1) |
| D2. The layer list | One line a layer: a switch that shows or hides it, its colour, what it draws and its style, and the button that removes it. A chevron opens the row in place for its other values. *Residues or chain* stands only where the layer draws one chain or residues named, and *One colour* only where that is its colour. A hidden layer draws nothing and brings the view no colour bar | Ruled by the author (RUL-0.1201-2) |
| D3. Side-by-side views in a narrow window | Below 768 px the areas stand one under another, each over the full width. The wide arrangement stays the saved one: a view closed leaves both, a view opened joins the wide area of the view it was opened from, and a view moved moves in both, to an earlier area as to a later one. *Split right* is held there, as a command and in the area's menu. A tab dragged there is placed by its height alone, so that no drop stands two areas side by side. A tool's views open as tabs. A suite's own layout, such as *Lay out as tiles*, is arranged as in a wide window and then stands one under another. A plot under 360 px wide that keys more than one series a panel has its key under the panel, each panel keeping at least 160 px in height, and the view scrolls | Ruled by the author (RUL-0.1201-3). The width is the one at which the frame stacks (WB-73). RUL-8.09-4 already opens a tool's views as tabs in a narrow view area. The plugin interface lets a layout call *Split right*, so a layout runs outside the hold. The drag, the layouts and the plot's key, which is the item's own last point: decided by the plan |
| D4. Help on a label | The (i) symbol that WB-119 set for every explanation, and no underline in the label. Its box holds the field's help, then the meaning of the term that the label names, then *Read more*, which opens the guide at its section. A label with neither has no symbol. A label takes a term only where the entry explains what the label names, so *pH* and *Layer* take none | The author's pin asked "dotted line under label or (i) symbol?", and WB-119 has since moved every explanation behind the symbol. A press on a label focuses its box, so a marker inside it could not also open the glossary. The help of *pH* and of *Layer* goes on marking *pKa* and *deployed charge*, which are other things than the two labels; decided by the plan |
| D5. A time | One function writes the time of a run and of a built stage: ISO, to the second, in the local zone of the computer that serves the page, with its offset. A line may break after its `T` and nowhere else in it | Ruled by the author (RUL-0.1151-10); the built stage, which reads UTC today, is in the scope that the author ruled on. The break keeps a run's row whole at 1440 × 900, which VER-108 (k) asks; decided by the plan |
| D6. Analysis with no plot open | Analysis opens on the selected plot group, else its first, with its form, on entry and after *Reset layout*. Once every view is closed, the area says *No plot open* with a button that opens the first plot group | WB-71 and WB-113 have Analysis open with a plot group's form and its view; decided by the plan |
| D7. The numbers of two runs | A comparison opens a table *Numbers* in the view area: quantity, first, second, difference, unit and share, equal pairs left out. Its form keeps the two runs and the case values that differ | WB-141 and WB-143 have Study show two runs this way; decided by the plan |
| D8. Trees, heads and names | A run under its study leaves the study's name out. *Project* stays in sight while Analysis' tree scrolls, and its counts stand in one column. Level 4 has its guide, and a tool's name stands `--tree-indent` right of its model's. A node's head names the item alone. A chosen value is shown whole, on as many lines as it needs. `Cl⁻ current` is the one name of an ion's current. A plot group over one run offers *Open in Runs*. A table's title takes the view's width and not the table's | WB-61, WB-83, WB-103, WB-127 and WB-160, applied; decided by the plan |
| D9. The lines on Meso's maps | Each line over a picture has a casing in the ground's colour, 3 px wider than the line, as a contour has. The line is at least 2 px wide, and its role's colour is moved towards the ink until it stands 9:1 from the ground. The key shows it in that colour. Outline draws the isolevel only where no built outline stands or an edit is open, and a built outline's key names its level. *Charge map* draws the pore's outline | WB-24. At 9:1 between a line and its casing, one of the two holds 3:1 on any colour of any map, which is the contours' own rule. In the roles' colours of today, 5.9 to 9.5 from the ground, the same casing leaves up to 24 % of a map's colours under 3, and a casing in the ink up to 47 %. A built outline is stored under the values that built it, so it is the one of the level shown, and the two lines lie on each other; decided by the plan |
| D10. The molecule's colour bar | It keeps its pale middle in the dark theme, and WB-49 says why | The bar shows the colours that the atoms have, and a dark middle would hide neutral residues on the molecule's dark ground. The point does not stand; decided by the plan |
| D11. Meso's molecule and its strip | Meso's side view stands at 1.2 times the larger of the pore's height and width, so that the pore takes about two thirds of the view's height. Its view of one subunit keeps its distance, and so do Molecular's *Orientation* and cut views, which the same code draws. In a strip under 480 px the icons stand 3 px apart | At 2.5 pore heights it takes about a third. At 3 px the strip's 15 icons need about 420 px and stand in one row of Meso's 455 px view; decided by the plan |
| D12. Prepare | A section *Structure file* holds the three ways to give one: *Browse*, *From this computer* and *PDB ID*, with a line in sight naming the file that a fetch replaces. The table of chains is *Chains in file*. The buttons are *Build* and *Save prepared* | WB-103 and WB-127. RUL-8.16-14 has the two buttons stand side by side; at 116 and 171 px they do not fit the footer's 206; decided by the plan |
| D13. Study | A swept list's name, (i) and × stand on one line over its box, which takes the row's width and shows U+2212. A point whose stages are all stored says *nothing new*. *Solves at once* links to its setting. A column of numbers alone is right-aligned. *Physics* in Overview loses its heads | WB-21, WB-82 and WB-120, applied; decided by the plan |
| D14. A tool's mark | A blocked tool says why in its mark's tooltip, in the tree, on the project map and in the footer. A tool that builds nothing has no mark in any of the three; one whose stage the model does not walk has a dash with the reason in all three. A tool's name on the map is underlined | WB-20, WB-40 and WB-41 give each mark a word; decided by the plan |
| D15. Shorter names | *Show panel*, *Hide panel*, *Hide project tree*, *Hide properties*, *Size or hide project tree* and *Size or hide properties*; *Run remaining* for *Run all not run*; *Sweep type* for *Combine rows as*; *Builds* for *Stages it builds*; *Boundary ring* for *Boundary ring, of the interior's largest* | WB-127 asks for the fewest plain words and no article. *Run the rest* stays, since the author ruled it (WB-140); decided by the plan, and shown on one card of the digest |
| D16. The narrow frame | The drawer starts under the title bar and beside the suite bar, with *Close* at its head. Below 768 px a pick of a tool's or a model's row, or of a node of a suite's tree, folds the tree to its head line, which unfolds it, and brings the properties under it into sight; a study's row and the project's do not. That fold is the page's own and is not saved. In a row, the suite bar marks the active suite on its lower edge, and *Commands* and the count of changes wrap together | WB-73 and WB-104, applied. A study's row shows more rows, which a fold would hide; decided by the plan |
| D17. How the author sees it | One digest of the changed screens after the last screen item, with today's screens beside them, its marks acted on before the ship | RUL-p782-1: a render goes to the author as cards; decided by the plan |
| D18. Verification | One new row, VER-142. VER-103 (y) gains a map in the bottom panel | VER-141 is the last number on `main` and on pull request 1202; decided by the plan |
| Delivery | One pull request | Ruled by the author, 30 December 2026, with the request |
| Lanes | Serial | Ruled by the author, 30 December 2026, with the request (RUL-p722-1) |

### Grounding

Checked at `80aaa24` against the code, whose `src/` and `web/` equal `main`'s, and at `238b2b0` for what the review
added. 32 states of the `analysis`, `study`, `meso`, `molecular` and `frame` states files were rendered in both
themes, and 19 of the shots were looked at. `S` is `src/nanopnp/gui/workbench/suites`, `W` is `src/nanopnp/gui/web`,
`F` is `web/src/frame` and `V` is `web/plugins/views`.

- **D2.** `W/layers.py:section` builds a table of one row a layer with six fields, always all six, for Molecular's
  View and Meso's three tools; `written` and `acted` take the edits, and `PARTS` names the parts that an edit may set.
  `FormTable.tsx` draws a row of two fields or more as a stacked form, about 310 px high on the render.
  `W/forms.py:TableRow` and `Row` of `web/src/workbench-api.d.ts` have no key by which a row folds;
  `examples/plugin/src/workbench-api.d.ts` is a copy that `tests/tier1/gui/test_gui_plugin_side.py` holds equal.
  `selecting.ts:focusField` opens whatever `[data-folded]` encloses a field by its `[data-fold]`, so a folded row that
  carries both is opened by a link. `io/project.py:Layer` has no key for a hidden layer; `PROJECT_SCHEMA` is `v0.10`,
  which only alphas carry. `layers.components` already passes over a layer whose set is empty. The colour bar follows
  the list too: Molecular's `S/molecular/scenes.py:bar` takes the first layer coloured by charge or variation, and
  Meso's `bar` in `S/meso/shown.py` the colourings that `W/meso/map.py:scene` collects over every layer. Each of the
  two scenes reads the list once, at its head.
- **D3.** `web/src/platform/workspace.ts` saves an arrangement as a tree of view ids (`SavedArea`). While an area is
  maximised, `saveShown` gives the whole tree through `graft`. Every saved tree reaches the dock through `lay`, or
  through `restoreAreas`. The file holds 934 lines of the 1,000 allowed (VER-134 (a)). `dock.ts:rowsOf` counts the
  areas under one another, from which `frame.css` gives the view area 480 px each below 768 px.
  `selecting.ts:openViews` opens views beside one another where the dock holds one area and the view area is at least
  640 px wide, so between 640 and 768 px it still does. *Split right* is `commands.ts`'s `workspace:split-right`,
  enabled by `canSplit`, and `ViewArea.tsx:AreaMenu` holds its entry by a rule of its own. `commands.execute` throws
  for a command that is held. `web/plugins/analysis/index.ts:layOutTiles` runs that command, and `workbench-api.d.ts`
  and the guide's `plugins-api.md` let any plugin's `layOut` do so. `layouts.ts:layOutBy` runs every one of these
  layouts, each from an empty dock, and only logs one that throws. The component test `test_ver125_l_at_320_px…`
  splits its views at 320 px. In Lumino 2.11.0, a tab bar stays the same object while tabs are added, moved or closed
  and while an area is split, and a laid arrangement makes every bar anew. A drop is placed by `findDropTarget`: the
  dock's own edges, 40 px at the left and right, then an area's outer thirds. The pointer's x counts for the left and
  right edges alone. Both facts, and the drag of *Implementation details*, were tried once in Chromium on a dock of
  two areas, outside the repository. `V/plot/figure.ts:figure` moves a narrow plot's key over its panel only where
  each panel keys one series (`lifted`); otherwise it stays at the right and leaves the curves little width.
  `V/plot/axes.ts:NARROW_PX` is 360, and `V/plot/view.ts` draws at the chart's own height.
- **D4.** `F/Form.tsx:FieldRow` draws the label as text, and `Explanation` only where the field has `help`.
  `FormField.terms` marks words of the help alone. `W/glossary.py:Term` has a name, a meaning and its sources;
  `frame/shown.py:glossary` sends the first two. `F/Help.tsx` links to the guide at
  `https://nanopnp.readthedocs.io/guide/`. `W/fields.py:FIELDS` names every case path's label in one place. `field` of
  `S/molecular/form.py`, `S/continuum/form.py` (whose form Meso's extends) and `S/physics/form.py`, and
  `_continuation` of `S/study/form.py`, build the fields of case values from it. Of the labels that name a term, only
  *Registration residues* names no case value: it is the form's own field `prepare.registration`, which `_prepare`
  builds by `own`.
- **D5.** Three writers: `W/study/runs.py:_when` (`30 Dec 11:16`, local), `S/analysis/words.py:_time_of` (UTC, and the
  time of day alone in `_told_apart`), and `W/builds.py:RECORD_TIME` (UTC). Study and Analysis both read the time at
  which the run's record was written, so one function gives one time; a run without a record has the time it was
  queued. `test_a_run_reads_whole_at_1440_by_900…` (`web/tests/suites/study.test.ts`) holds the row of `Run 12, 22 Dec
  04:55` whole, 20 characters; the new name has 33, and its longer line 19 once broken after the `T`. *Built* is no
  run's time: `W/builds.py:stage_records` reads the `created_at` that the store keeps with the stage, and
  `tests/gui/gui_record.py:recorded`, which the Continuum, Meso and Molecular side tests call, compares the two. A
  table drawn in a window of rows keeps one line a row and cuts a name, whole in its tooltip (`V/table/look.ts`).
- **D6.** `web/plugins/analysis/index.ts` registers a tree with no `layOut`, so `F/layouts.ts:layOutDefault` opens
  nothing. `F/ViewArea.tsx:NothingYet` draws `treebox.emptyOf`, which `SuiteTree.tsx` fills only where every branch is
  empty. `app:show-item` selects a node of the tree and opens its views, as `showRun` uses it.
  `test_ver112_i_analysis_opens_in_layout_b…` holds no view after a reset, which D6 changes.
- **D7.** `S/analysis/words.py:_differs` writes one sentence a quantity for `forms.py`'s table `numbers`;
  `api/results.py:quantity_differences` gives the key, both values, the difference and the share. In the plugin,
  `views` opens a view for the noun `group` alone, by the `draws` that the tree's read gives a node. A comparison is a
  node `analysis/data:<id>` of the noun `data`, whose tool opens no view. A group selected before a read has named it
  waits in `openOnceNamed`. `test_ver114_k_a_comparisons_form_tables…` reads the form's table, which D7 moves.
- **D8.** `_run_words`, `_points` and `_sweep_words` of `S/analysis/words.py` begin with the study, and
  `tree.py:_data_nodes` puts them under a node named after it; the choosers and the forms use the same labels and need
  the study. `SuiteTree` stands straight in `np-Rail`, outside the `np-RailScroll` box of the project tree.
  `frame.css` draws guides for `data-level` 2 and 3. `Rail.tsx:toolRow` draws no icon under a model, so the name
  starts 6 px left of the model's. `Properties.tsx` puts the tool's title after a node's name. A table's title is its
  `caption` (`V/table/sheet.ts`), which the browser makes as wide as the table. `W/analysis/charts.py:row_name` writes
  `currents (Cl⁻)`. `S/analysis/writes.py:_runs_of` leads to Runs for a run's node alone.
- **D9.** `V/map/draw.ts` gives a casing to the contours of a grid or a surface (`contourActors`, `inkContours`) and
  none to a layer of `lines`; `V/map/words.ts:ROLES` holds each role's token and width. `W/plane/view.py:plane`
  inserts the isolevel under the outline, and `W/plane/layers.py:_edited` replaces the outline while an edit is held.
  `W/plane/region.py:_model_loop` gives the outline in the model's frame, in which `charge_plane` draws.
  `W/meso/map.py:plane` returns every map of Meso's, and only Meso's, and
  `src/nanopnp/gui/workbench/scenes/plane.py:from_plane` turns it into the scene. `V/map/furniture.ts:drawColumn`
  reads a line's colour for the key by `look.role`, apart from `draw.ts:restyle`. A contour is 2 px in the ink over 5
  px in the ground, and `web/tests/views/map.test.ts` checks the root of their contrast against 3 (VER-125 (k)).
- **D10.** `S/molecular/words.py:_bar` and `W/molview/tables.py:_charge_rows` read the one table `diverging`.
- **D11.** `W/molview/drawing.py` places the camera at `SIDE_DISTANCE` times the pore's height, and for fewer than two
  chains times the larger of its height and twice `reach_a`; `SideView.reach_a` is given for any number of chains.
  Meso alone gives a `SideView`. `S/molecular/scenes.py` gives a `Membrane` for *Orientation* and for a cut view, and
  the same line places both. One subunit stands at `ALONE_DISTANCE`. `V/views.css:.np-views-strip` spaces the icons by
  `--gap`, 6 px.
- **D12.** `S/molecular/form.py:_prepare` puts the file, *Chains*, *Point group* and *Axis* in one untitled section,
  and `fetch` gives *PDB ID* a section after it. `W/builds.py:BUILDS` calls Prepare's and Ensemble's build *Build
  ensemble*. `W/route.py` and the guide's `route.md` quote both buttons, and `molecular.md` the second.
- **D13.** `S/study/sweep_form.py:_axis_row` gives a stepped row one field, whose (i) `FieldRow` with `compact` draws
  after the box. `F/FormControl.tsx:TypedControl` shows and reads U+2212 for a number alone, and a field with `lists`
  as text. `W/study/plans.py:point_rows` leaves the cell empty where the forecast builds nothing. `app:settings`
  ignores its arguments, and `Settings.tsx` opens on the search `opening`. `F/served.ts` draws an action as a link
  where it shows a field. `V/table/sheet.ts:valuedColumns` aligns a column right where the scene sends `values` for
  it, which *Points*, *Rungs* and *Quantities* do not. A form's table with no heads gives a row's label the whole
  width (`FormTable.tsx`, `tracks`).
- **D14.** `S/served.py:states_of` gives a `tip` to a built tool alone. `W/builds.py:tool_states` gives `none` with an
  empty word where a tool builds nothing, and with the reason where the stage is not walked. `F/RowStates.tsx:GLYPHS`
  draws both as a dash, the footer of `Properties.tsx` too, and `web/plugins/study/map.ts` draws neither. A row of the
  tree and a chip of the map show the `tip`, else the word, in a tooltip; the footer shows the word and no `tip`.
  `S/served.py:problem_words` says a file's problem in plain words, and `S/study/form.py:_ended_without` a refused
  run's reason.
- **D15.** The panel's button is in `F/BottomPanel.tsx` and the panes' menus in `F/PaneHead.tsx`;
  `tools/qa-agent/agent.md` quotes the first. *Run all not run* is in `web/plugins/study/map.ts` and in the words of
  `S/study/{words,shown}.py`, and the design document, the guide's `study.md` and VER-121 quote it. *Combine rows as*
  is in `S/study/sweep_form.py`, and `study.md` quotes it. *Stages it builds* is in `W/study/plans.py`, and the design
  document quotes it.
- **D16.** `np-DrawerOverlay` covers the window (`inset: 0`), and `App.tsx:Drawer` has no close button. At 600 px the
  page rested 12 px down, because `Rail.tsx` scrolls the selected row into sight and in a stacked frame the page is
  what scrolls. `ActivityBar.tsx`'s toolbar is `vertical` at every width. `Route.tsx:showScreen` unfolds `rail_folded`
  for a step in the tree.
- **D18.** `workspace.drawings()` reads the bottom panel's views from `embeddedHandles`, which no test reaches.
  `.claude/scripts/gui/gallery/index.js` registers one bottom tab, and `revs` in the state hook counts the draws of a
  view in the panel under `bottom:` before its id. VER-79 refuses a test file that the specification names before it
  exists.

### Implementation details

**The stacked arrangement (D3).** A new file, `web/src/platform/stacking.ts`, takes `graft`, `pathTo` and `idsOf` from
`workspace.ts`, which would otherwise pass 1,000 lines, and holds two pure functions:

- `stacked(wide)` is a vertical split of the wide tree's areas in the order in which they nest, of equal sizes, or the
  tree itself where it holds one area.
- `widened(wide, column)` takes the column's areas from the top, each as its tabs, its shown tab and `from`: the path
  in `wide` of the area that it was laid from, or null for an area made since. An area with a path takes that place
  with the tabs that it holds now, whichever they are. Areas made since stand below the area over them, or above the
  next one where none is over them, and share its room equally with it: as further parts of a vertical split that
  holds it already, else in a new one. A wide area that no area of the column comes from is left out, and a split left
  with one area is that area, as `graft` has it. Where no area has a path, the column itself is the wide tree.

`workspace.ts` knows an area by its tab bar. It keeps the wide tree as last laid and a map from each `TabBar` to its
path in it, and one function lays a tree for `lay`, `restoreAreas` and a crossing: it gives the dock `stacked(tree)`
while narrow and `tree` otherwise, then fills the map with `pathTo` of each bar's first view. `matchMedia("(width <
768px)")` says what is narrow. While it is, `saveShown` gives `widened(...)`, or with an area maximised `graft`'s
tree, as today: `maximise` holds the tree of `saveShown` and the path in it, in place of `saveDock`'s, so that the
area goes back at any width. `kept` holds wide trees alone. A crossing reads `saveShown`, restores a maximised area,
lays the tree and keeps the active view. A separator moved in the column is not saved.

- **The hold:** `canSplit(direction)` is false for `right` while narrow. `split`, the command's `enabled` and
  `AreaMenu` ask it.
- **A drag:** While narrow, `Dock.handleEvent` sets the `clientX` of an `lm-dragover` and an `lm-drop` to the dock's
  middle, by `Object.defineProperty` on the event, before Lumino's own handler reads it. No left or right edge is then
  near, and Lumino's overlay shows the place that the drop takes.
- **A layout:** `layOutBy` runs each layout through `workspace.layingOut(layOut)`, which counts those running. While
  one runs the narrow rule rests, and after the last the tree of `saveShown` is laid again as the window has it. So
  `layOutTiles` and a plugin's own `layOut` stay as they are.

**A row that folds (D2).** `TableRow` gains `folds: bool`, `swatch: list[str] | None` and `shown: FormField | None`,
and `Row` the same. A folding row is one line: the `shown` switch, the swatch (one stripe a colour, an empty square
for an empty list), the label with its `lines` after it, its actions and its chevron. Open, it shows its fields one
under another as a section does. The row carries `data-folded` and its chevron `data-fold`. The page keeps which rows
are open by the table's and the row's id; a row that was not in the last read opens if an action of this page added
it. `Layer` gains `shown: bool = True`, left out of the file where true, and `PARTS` gains `shown`. The two scenes,
`S/molecular/scenes.py`'s and `W/meso/map.py:scene`, read the shown layers alone, by `W/layers.py:drawn`, so that the
components, the addresses of the colourings and the bar never meet a hidden one. The form reads every layer. A layer's
line reads *Everything, cartoon*, *Chain A, surface* or *GLU 57, 60-64, spheres*. Its swatch is `tint` for one colour,
the first three of `CHAIN_COLOURS` for chain, the ends and middle of the table `diverging` for charge, `CHANGED` for
changed residues, and empty for the tool's and for variation.

> **Outcome — a layer's line without its removal.** At the pane's usual width the name had about 85 px and took two or three
> lines, so *Remove layer* stands under the opened row's values. *Everything, cartoon* and *Chain A, surface* now take one
> line, and *Charged residues, spheres* two. The digest's card on the list asks the author about it.

**A label's term (D4).** `FormField` gains `term: str | None`, an entry's id. `W/fields.py` gains `term_of(path)`,
over a map from case path to term beside `FIELDS`, and the four builders that *Grounding* names set it. `_prepare`
hands `own` the term of `prepare.registration` itself, by an argument `term`, as any later field of a form's own does.
`Term` of the glossary gains `page`, such as `guide/geometry/#stage-4-contour-extraction`, sent with the entry; *Read
more* opens `https://nanopnp.readthedocs.io/` and the page in a new tab. Terms already listed that a label names:
*Kernel sharpness*, *Point group*, *Titration*, *Continuation* and *Registration residues*. New entries, each checked
against the case schema's own description; the implementer keeps the sense and may shorten the words:

| Term (label, where it differs) | Meaning | Page |
|---|---|---|
| Isolevel | The density at which the pore's outline is drawn, above 0 and below 1. A higher level gives a thinner wall and a wider lumen | `geometry`, stage 4 |
| Outline smoothing (Smoothing) | Taubin smoothing takes the grid's steps out of the outline and keeps the area that it encloses | `geometry`, stage 4 |
| Outline tolerance (Tolerance) | How far the simplified outline may lie from the smoothed one. A larger one leaves fewer vertices | `geometry`, stage 4 |
| Grid spacing | The distance between the points at which the density is computed | `geometry`, stage 2 |
| Smeared atoms (Atoms smeared) | The atoms that make the density: the protonated ones, hydrogens included, or those of the file as loaded | `geometry`, stage 2 |
| Force field | The set of charges and radii that each atom takes by its residue and its name | `charge`, protonation |
| Dielectric transition width | The distance over which the permittivity goes from the protein's to the water's. At 0 it steps at the outline | `charge`, interface switches |
| Ion-exclusion offset | The width of a shell on the pore's surface that ions do not enter. At 0 there is none | `charge`, interface switches |
| Mesher | The program that makes the mesh's triangles | `meshes`, choosing the mesher |
| Size scale | A factor on every size of the mesh: 2 doubles them, and 0.5 halves them | `meshes`, customising sizes |
| Stabilisation | Terms added to the equations against the wiggles of a coarse mesh. They can change a result, and the validated default has none | `stabilisation` |
| Log concentrations | Solves for the logarithm of each concentration. A fallback for a run that does not converge, and a deviation from the validated model | `workbench/physics`, equations |
| Concentration driver (Driver) | Which local concentration the corrections follow: the ions' average or the ionic strength | `workbench/physics`, electrolyte |
| Correction (the five corrections) | A factor on a property of the electrolyte that follows the local concentration (*Bulk*) and, for some, the distance to a wall (*Wall*) | `workbench/physics`, electrolyte |
| Steric flux | A part of each ion's flux that stops ions from crowding closer than their size allows | `workbench/physics`, electrolyte |
| Distance cap | The wall distance is computed up to this value and held at it beyond | `workbench/physics`, electrolyte |
| Grounded side | The reservoir held at 0 V. The bias is the potential of the other one | `workbench/physics`, conditions |

**The numbers of two runs (D7).** The tree's read gives a comparison's node `draws: "numbers"`, and a node of another
entry none. In the plugin, `views` answers the noun `data` where `drawn` holds `numbers` for the item: one view
`views:table` of the subject `{source: "analysis/numbers", item, data: <the entry's id>, title: "Numbers, <the node's
name>"}`. `openOnceNamed` takes the noun, so that a comparison just made opens its table once a read names it. The
read `numbers(data)` of `S/analysis/marks.py`, registered in `side.py:reads` under `_dated`, returns `scenes.table`
with the columns *Quantity*, *First*, *Second*, *Difference*, *Unit* and *Share (%)*. *First* and *Second* take the
figures that tell them apart (`_in_unit_apart`), `values` holds each number in the row's unit, and a share of a first
value of 0 reads *the first is zero*, as today. Its note is *The two runs' numbers are equal.*, or *The two runs
record no number in common.* `_differs` goes with the form's table, and its names of the rows stay. The folder
`analysis/solved` gains the comparison's form and this read in its `index.json`, for the component test.

**A line over a picture (D9).** `W/meso/map.py:plane` marks each `line` and `polygon` layer that stands after an
`image`, or after a `mesh` that is not categorical, with `cased`. `LinesLayer` and `web/src/scenes.d.ts` gain `cased`,
served only where true, as `label` is. In `draw.ts` a cased layer has two actors, as `contourActors` makes them, with
the layer's own `segments`: the casing in `look.background`, 3 px wider than the line, and the line at the larger of
its role's width and 2 px. `words.ts` gains `legible(colour, look)`, the least mixture of the colour with `look.ink`
that stands 9:1 from `look.background`, by WCAG 2.2's contrast. `restyle` and the key of `furniture.ts` both take a
cased line's colour from it.

> **Outcome — two radii told apart by their dashes.** At 9:1 from the ground the four lines of Outline's map have nearly one
> lightness, so *Probe radius* is dashed, 6 px and 4, and *Lumen radius* dotted, on the map and in the key. The
> dashes are cut again for each place the camera looks, and only those in sight are made.

> **Outcome — the pore's larger side fills the view.** A pore wider than it is tall, such as the fixture `pore`, takes
> two thirds of the view's height by its width, so it is drawn no larger than before. The pore of the renders does by its
> height. The page's measure of the atoms before the cut picks on a grid of 33 by 33 for it (VER-106 (m)).

**A time's break (D5).** `F/breaks.tsx` puts a `<wbr>` after the `T` of a date and time, for the tree's names, a
form's lines and notes, and a choice's value; `V/table/sheet.ts` does so for a row's name, whose cell is `nowrap`, so
the `<wbr>` needs `white-space: normal` of its own. The text copied gains no character.

> **Outcome — a break that `nowrap` does not hold.** Chromium breaks at a `<wbr>` in a text that may not wrap, so the
> second one is drawn only in the narrow tree.

> **Outcome — a second break beside the tiles.** *Lay out as tiles* leaves the tree 160 px, which cut a run's time at
> the pane's edge. Under 176 px a time also breaks before its offset, and under 170 px the tree's levels stand 10 px
> apart in place of 12.

> **Outcome — a run's time in a wider font.** On a machine without Inter, as CI's, the page takes DejaVu Sans, in which a
> time four levels deep ran up to 4 px past its row. Under 240 px the rows of a suite's tree take the tree's own 4 px at
> each side, and VER-112 (i)'s two tests of the lines also run in that font.

**No plot open (D6).** The tree's read gains `closed`, a note like `empty`, absent where the results hold no plot
group: its title *No plot open*, its action *Open <the first group's name>* with the command `app:show-item`.
`SuiteTree` keeps it beside `empty`, and `NothingYet` draws it where the dock is empty and the tree is not. The
plugin's `layOut` runs the same command for the node selected where it is a plot group, else for the first.

> **Outcome — a run selected keeps its form.** A node of another branch selected as the layout runs, such as the run
> that *Show result* leads to, is selected again once the first group's view stands, because the layout and
> `analysis:show-run` run at once and the layout took the selection from the run.

> **Outcome — the package's review.** *Read more* leads under `/en/latest/`, since the site's root holds no page. Each area of
> the column is at least 480 px high, as RUL-0.1201-3 says: 16 px more of the view area for each area under another holds
> the separators and the dock's edges. A run or a sweep in a view's chooser says its study, which no row over it says
> there. A layout is given `shown()`, so that one that waited for a read opens nothing once the user has gone to another
> suite. A crossing of 768 px restores a maximised area, as planned above.

> **Outcome — what the package took.** Measured when the review closed, by `usage.py --summary`: 2 sessions, 18
> sub-agents, 8.6 agent hours and 5 touches; `claude-opus-5-6` 0.84 M tokens out and 188 M cached, `claude-sonnet-5-6`
> 0.36 M out and 60 M cached. The In brief estimated about 2 sessions, 9 to 13 agent hours and 10 touches. The review's
> two findings in older code are REV-0.1201-5 and REV-0.1201-6, and the review of
> the CI fix left a third, REV-0.1201-7. The author pulled the three into this package, which fixes them. With their
> review and the ship, the cost stands at 2 sessions, 28 sub-agents, 10.6 agent hours and 6 touches;
> `claude-opus-5-6` 0.95 M tokens out and 205 M cached, `claude-sonnet-5-6` 0.50 M out and 101 M cached.

**The digest's earlier pictures (D17).** The plan's renders of today's screens are in `<git common
dir>/wp0.1201/before/<states file>/`. Where they are gone, item 1 renders them again before it changes anything:
`render_workbench.py --kit <dir> --states <file> --only cut --state-ids <ids> --shots <dir>`, with the ids `map`,
`run`, `differences`, `quantities` and `tiles` of `analysis`; `overview`, `sweep-long`, `map`, `runs` and `runs-600`
of `study`; `outline`, `charge` and `density-layered` of `meso`; `prepare-fetch` and `view-layered` of `molecular`;
and `drawer-900` and `stack-700` of `frame`.

**In every item.** A change of a form, a scene or a name changes the recorded answers: record each folder that VER-122
names with `uv run just web-answers <suite>/<state>`, and never by hand. An item that puts a `test_…` for VER-142 in a
new file names the file in its row. A name that changes is changed in the design document, the guide and the
specification in the same commit, as *Grounding* lists them; a quotation in `specification/history/`, `records/` or a
decision's own words stays.

> **Outcome — what items 11 and 12 settled.** Prepare's other fields stand under *Chains and symmetry*, since an untitled
> section would read as part of *Structure file*. *Build ensemble* stays the name of Ensemble's own button. In *Every
> combination* a row holds several fields, so its list keeps its place among them and takes the row's width.

> **Outcome — what item 16 found.** Analysis' *Quantities*, as a table and in a run's form, wrote a recorded bias as `50`
> beside the `+50.00` of *Numbers*, and a negative value with a hyphen, against WB-21. Both now keep their zeros and a true minus
> (VER-142 (d)). All eight pictures of `docs/guide/img/` are taken again, from plain servers as in WP8.17, because each showed
> *Show the panel*.

### Work items

- [x] 1. The time: `W/when.py:written_at`, new, in place of `_when`, `_time_of`'s layouts and `RECORD_TIME`; the break
  of *Implementation details*; `tests/tier1/gui/test_gui_{study,analysis}_side.py`, `recorded` of
  `tests/gui/gui_record.py`, which computes *Built* from the stored stage's own `created_at`, and the names in
  `web/tests/suites/study.test.ts`; REV-0.1151-2 fixed (D5). Done when `tests/tier1/gui/test_gui_study_side.py`,
  `test_gui_analysis_side.py`, `test_gui_meso_side.py`, `test_gui_molecular_side.py`, `test_gui_continuum_side.py` and
  `test_gui_answers.py`, `web/tests/suites/{study,analysis}.test.ts` and VER-142 (a) pass. **Executor:** main
- [x] 2. Trees and heads: `F/{SuiteTree,Rail,Properties,FormControl}.tsx` and `frame.css` for the second to the fifth
  sentence of D8; WB-83, WB-103 and WB-120's sentences on them; `test_ver102_q_a_choice_cut_short…` rewritten to ask
  for the value whole in sight (D8). Done when `web/tests/frame/{layout,tools,form,project}.test.ts`,
  `web/tests/suites/analysis.test.ts` and `tests/gui/frame/test_gui_tree.py` pass. **Executor:** main
- [x] 3. The narrow frame: `F/{App,ActivityBar,TitleBar,PaneHead,BottomPanel,Rail,Route}.tsx`, `store.ts` and
  `frame.css`; the frame's names of D15, with `tools/qa-agent/agent.md`; WB-73, WB-104 and VER-102 (q); REV-8.19-11
  fixed (D15, D16). Done when `web/tests/frame/{layout,tools,route}.test.ts`, VER-142 (i) among them, and
  `tests/gui/frame/test_gui_frame.py` pass. **Executor:** main
- [x] 4. The stacked arrangement: `web/src/platform/{stacking,workspace,dock}.ts` and
  `F/{selecting,commands,layouts}.ts` with `F/ViewArea.tsx`; the guide's `plugins-api.md`, *Custom layouts*, which
  says that a layout of a narrow window is arranged as in a wide one and then stands one area under another;
  `test_ver125_l_at_320_px…` splitting its views before it narrows the window; the plot's key in
  `V/plot/{figure,view}.ts`; a new WB row for RUL-0.1201-3, with WB-73's pointer to it; REV-8.19-5 fixed (D3). Done
  when `web/tests/frame/{layout,tools}.test.ts`, VER-142 (h) among them with one test for each kind of change,
  `web/tests/suites/analysis.test.ts`, *Lay out as tiles* at 700 px among it, `web/tests/views/plot.test.ts` and
  `tests/gui/frame/{test_gui_frame,test_gui_frame_robust}.py` pass. **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. The layer list: `W/{forms,layers}.py`, `W/meso/map.py`, `S/molecular/scenes.py`, `io/project.py:Layer`,
  `web/src/workbench-api.d.ts` with its copy in `examples/plugin/src/`, `F/FormTable.tsx`, `F/served.ts`, `frame.css`;
  §5.3.5's sentence on `layers`; a new WB row for RUL-0.1201-2, with WB-125's pointer to it; VER-116 (g) and (i);
  `docs/guide/workbench/molecular.md`, *Layers*; REV-8.14-3 fixed (D2). Done when `tests/tier1/api/test_project.py`,
  `tests/tier1/gui/test_gui_{molecular,meso,plugin}_side.py`, `web/tests/frame/form.test.ts`,
  `web/tests/suites/molecular.test.ts` and VER-142 (b) and (j) pass. **Executor:** main
- [x] 7. The terms of labels: `W/{glossary,fields,forms}.py`, `S/{molecular,continuum,physics,study}/form.py`,
  `src/nanopnp/gui/workbench/frame/shown.py`, `F/{Form,FormTable,Info}.tsx`, `web/src/workbench-api.d.ts` with its
  copy; WB-72 and WB-119, and rule 8 of `.claude/agents/gui-reviewer.md`; REV-8.26-2 fixed (D4). Done when
  `tests/tier1/gui/test_gui_frame_side.py`, `test_gui_molecular_side.py`, `test_gui_answers.py` and
  `test_gui_plugin_side.py`, `web/tests/frame/{form,dialogs}.test.ts` and VER-142 (c) and (m) pass. **Executor:** main
- [x] 8. Analysis: `S/analysis/{words,tree,forms,marks,writes,side}.py`, `W/analysis/charts.py`,
  `web/plugins/analysis/index.ts`, `F/{SuiteTree,ViewArea}.tsx`, `web/src/platform/trees.ts`, and the caption of
  `V/table/look.ts`, which takes the view's width; *Quantities* sends its `values` (D13); WB-113, VER-112 (i) and
  VER-114 (k), whose test reads the table in place of the form's; REV-8.19-8 fixed (D6, D7, D8). `words.py` holds 956
  lines, so what D7 adds goes to `marks.py`. Done when `tests/tier1/gui/test_gui_analysis_side.py`,
  `web/tests/suites/analysis.test.ts` and `analysis.charged-tube.test.ts`, `web/tests/views/table.test.ts`,
  `tests/gui/suites/test_gui_analysis.py` and VER-142 (d) and (k) pass. **Executor:** main
- [x] 9. Compaction checkpoint. **Executor:** main
- [x] 10. Meso: the casing in `V/map/{draw,words,furniture}.ts`, `src/nanopnp/gui/workbench/scenes/{models,plane}.py`
  and `web/src/scenes.d.ts`; `W/plane/{view,layers}.py`, `W/meso/map.py` and `S/meso/form.py`; the camera in
  `W/molview/drawing.py`, by a factor of its own for a `SideView`, `SIDE_DISTANCE` staying Molecular's; the strip in
  `V/views.css`; the verdict kept with its mark by a no-break space, the caption's padding below 34rem in
  `V/table/look.ts` and *Boundary ring*, whose value reads *0 of the interior's largest*; WB-24, WB-49 and VER-117 (i)
  (D9, D10, D11, D15). Done when `tests/tier1/gui/test_gui_meso_side.py`, `test_gui_molecular_side.py`,
  `test_meso_charge.py` and `test_gui_scenes.py`, `web/tests/views/{map,molecule}.test.ts`,
  `web/tests/suites/meso.test.ts`, `tests/gui/suites/test_gui_meso.py` and VER-142 (e) and (n) pass, the camera tests
  of VER-107 (c) and VER-106 (m) also hold the two distances, 1.2 and 2.5, and a render of `meso.states.json`'s
  `outline` and `charge` shows the pore about two thirds of its view's height. **Executor:** main
- [x] 11. Prepare: `S/molecular/form.py`, `W/builds.py`, `W/route.py`, the guide's `molecular.md` and `route.md`;
  WB-103, VER-106 (b) and (c) and VER-116 (h); REV-8.19-9 fixed, naming REV-0.1201-1 for the list of assemblies and
  D10 for the bar (D12). Done when `tests/tier1/gui/test_gui_molecular_side.py` and `test_gui_route.py`,
  `web/tests/suites/molecular.test.ts`, `web/tests/frame/route.test.ts` and `tests/gui/suites/test_gui_molecular.py`
  pass. **Executor:** main
- [x] 12. Study: `S/study/{sweep_form,form,shown,words}.py`, `S/served.py` and its callers in
  `S/{molecular,meso,continuum}`, `W/study/plans.py`, `W/map.py`, `web/plugins/study/{map.ts,study.css}`,
  `F/{FormTable,FormControl,RowStates,Properties}.tsx`, `F/{served,commands}.ts`; the names of D15 with the design
  document, the guide's `study.md` and VER-121 (h) and (m), and VER-102 (l); REV-8.19-10 fixed (D13, D14, D15). Done
  when `tests/tier1/gui/test_gui_study_side.py`, `test_study_runs.py` and `test_gui_continuum_side.py`,
  `web/tests/suites/study.test.ts`, `web/tests/frame/{form,tools,project}.test.ts`,
  `tests/gui/suites/test_gui_study.py` and VER-142 (f), (g), (l) and (o) pass. **Executor:** main
- [x] 13. The bottom panel's picture: a second tab of `.claude/scripts/gui/gallery/index.js` that shows `views:map`
  over `gallery/field`, its case in `tests/gui/views/test_gui_views_others.py`, and VER-103 (y); REV-p945-1 fixed
  (D18). Done when `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/gui/views/test_gui_views_others.py` passes, and
  fails with `embeddedHandles` left out of `drawings()`, which is then put back. **Executor:** main
- [x] 14. Compaction checkpoint. **Executor:** main
- [x] 15. The screens: `kit.cjs`'s marks over `frame.states.json`, and `cut` over every states file, into
  `records/design/audit/wp0.1201.json`; `/np-gui review`, and each finding settled; then the digest `screen-items`,
  its twelve change cards the layer list, the stacked views, the drawer, the folded tree, Analysis on entry,
  *Numbers*, the outline's casing, the charge map's outline, a label's box, Prepare, the swept row and the list of new
  names, with today's screens beside them (D17). Done when the author's marks are collected and each is acted on.
  **Executor:** main
- [x] 16. The records: `changelog.d/wp0.1201.md`, with the key `shown` and the three keys of a table's row as
  interface changes; the guide's `analysis.md` and `study.md` read once against the screens; the nine items' files
  checked for `status: fixed`. Done when the land's push gate and `uv run just docs` pass. **Executor:** main

### Verification

Component tests draw recorded answers through `openPage` and `fresh`, or one view through `mountView`. Tier 1 tests take
the `bench` of their own file, whose project is the charged tube, or `pore_bench` for the pore. The browser suite runs
with `NANOPNP_REQUIRE_BROWSER=1`. Commands are `uv run pytest <file>` and `uv run just web-test <file>`.

| Identifier | Test file | Oracle |
|---|---|---|
| VER-142 (a) | `tests/tier1/gui/test_gui_study_side.py`, `test_gui_analysis_side.py`; for *Built*, `test_gui_{continuum,meso,molecular}_side.py` | The run record's time set by `os.utime`: one text in the three places that name the run, equal to `datetime.fromtimestamp(t).astimezone().isoformat(timespec="seconds")`. *Built* against the stored stage's own `created_at`, read as a time and written by the same expression, in `gui_record.py:recorded`, since no file's time sets it. Where `time.tzset` exists, `+01:00` and `+02:00` written out by hand for one time in January and one in July under `Europe/Brussels` |
| VER-142 (b) | `tests/tier1/api/test_project.py`, `tests/tier1/gui/test_gui_molecular_side.py`, `test_gui_meso_side.py` | The file's bytes with no layer hidden, equal to those written before the key; the key present once one is; in each suite's scene, one `component` fewer in the document, and `bar` None once the one layer coloured by charge is hidden |
| VER-142 (c) | `tests/tier1/gui/test_gui_frame_side.py`, `test_gui_molecular_side.py`, `test_gui_answers.py` | Each `term` of `W/fields.py`'s map against `GLOSSARY`; the `term` of `prepare.registration` in Prepare's served form; each `term` that a field of a recorded form holds, in every folder, against the recorded glossary; each `page` against the headings of the file under `docs/`, by the site's own slugs |
| VER-142 (d) | `tests/tier1/gui/test_gui_analysis_side.py` | `quantity_differences` of the same two runs, 10⁻¹² relative; one planted equal pair absent |
| VER-142 (e) | `tests/tier1/gui/test_gui_meso_side.py`, `test_meso_charge.py` | The layers' ids in each of the three states of Outline; the charge map's loop equal to `_model_loop`'s, exactly |
| VER-142 (f) | `tests/tier1/gui/test_gui_study_side.py`, `test_gui_meso_side.py` | One case for each of the three blocks, each `tip` against the form's own note; one tool of each kind of `none` |
| VER-142 (g) | `tests/tier1/gui/test_gui_study_side.py` | The forecast's own points: the words where it is empty, and *not known yet* before it is there |
| VER-142 (h) | `web/tests/frame/stacking.test.ts`; for the tiles, `web/tests/suites/analysis.test.ts` | Trees written out by hand for two areas and for four. One test for each of: a view closed; opened; moved to the next area; moved to an earlier one, `x` of `[a]` and `[b, x]` by *Move to next area*, which wraps to the first; split off; an area maximised. Each has the wide tree expected, written out by hand, and each box's width and height. *Split right* held in `commands.enabled` and in the area's menu. A tab dragged by the real mouse to an area's right edge and to its left, at mid-height and near its foot: no two boxes beside one another. The tiles' four boxes at 700 px, then at 1440 |
| VER-142 (i) | `web/tests/frame/layout.test.ts` | Boxes of the drawer, the title bar and the suite bar; the focused element; `rail_folded` in the saved workspace; `scrollTop` 0 at 600 px |
| VER-142 (j), (m) | `web/tests/frame/form.test.ts` | The fields in sight before and after; a read that changes nothing; `app:show-field` to a field in a shut row; the box's text and the link's address; `document.activeElement` after a press on the label |
| VER-142 (k) | `web/tests/suites/analysis.test.ts` | The open views on entry, after a reset, and after each is closed, against the tree's recorded groups; the table opened by the recorded comparison's node |
| VER-142 (l) | `web/tests/suites/study.test.ts` | The box's text and the write that the page sends |
| VER-142 (n) | `web/tests/views/map.test.ts`, `tests/tier1/gui/test_gui_meso_side.py` | On the page, over the gallery's recorded map with a `cased` line added for each role that Meso draws, as the file's `furnished` adds lines: in both themes, the contrast of WCAG 2.2 computed in the test between the colour that `legible` gives and the ground, at least 9; and that colour in the key's swatch and, with the ground beside it, in the line's pixels, as VER-125 (k) reads a contour. On the server, every line over a picture `cased` in Density, Outline and Charge map, and none where nothing is built |
| VER-142 (o) | `web/tests/frame/tools.test.ts` for the tree and the footer, `web/tests/frame/project.test.ts` for the map | The fixture tool's recorded state set to `blocked` with a `tip`, to `none` with a word and to `none` with none: the glyph and the tooltip in each place. On the map, the recorded cells that hold each of the three |
| VER-103 (y) | `tests/gui/views/test_gui_views_others.py` | The browser's own screenshot, under the row's present limits |
| VER-102, VER-106, VER-112, VER-114, VER-116, VER-117, VER-121, VER-122 | The files that the items name | Each clause as its item amends it; no tolerance moves |

### Out of scope

- The graphics fault through Vulkan: REV-8.19-6, until a report from a real computer, else Phase 16 (RUL-0.1201-1; the
  placing in Phase 16 is this plan's proposal).
- The round ticks and end ticks that WB-161 asks of a map when it is next changed: Phase 16, with REV-p1142-1
  (RUL-p1150-9; RUL-0.1201-1). D9 changes the lines on a map and not its axes.
- What an Analysis map draws: Phase 16 (REV-8.19-12). The casing reaches Meso's lines alone.
- The list of a databank entry's assemblies: Phase 9 (REV-0.1201-1).
- The dock's library: the author, on WP0.1202's report.

### Open questions

None blocks the build.
