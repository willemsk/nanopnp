# The criteria's walk: WCAG 2.2 A and AA over Analysis

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.12's Analysis adds to the workbench (K4; QR-16; the Phase
8 plan's criterion 4; the plan's D13, item 12): the tree of results in place of the project's items while Analysis is
shown, *Data* (the shown run, each study with its runs and its sweeps with their points, the comparisons and the
revolutions), *Definitions*, *Probes and cuts*, *Quantities* and *Plot groups*, each head's +, each node's actions menu
reached from its row by ArrowRight, and the warning mark with its count and its words; the forms of a run (its
deviations in one line with *Show the 7* and *Hide them*, *Open in Runs*, *Show this run*, *Follow newest*, and *Solve
again* where the store lost the solve), of a sweep and a comparison, of a plot group (its layers, colour scale,
arrows, the two-run view, and a revolution's materials with an opacity and a colour), of a probe or a cut, of a
quantity and of a definition; the views, the map with its layers and its strip's choosers (*Data*, the sweep's point,
*Two runs*), a comparison mirrored, side by side or as a difference, the line along a cut, the point plot, the current
against the bias with a point picked to show its run, and `views:revolved`, turned by a drag or the arrows, zoomed by +
and −, fitted by 0; the bottom panel's *Probes*, *Quantities* and *Cut values*, listed only in Analysis; a probe placed
on the map by P, the arrows and Enter; *Lay out as tiles* and its question; and a queue line's *Result*, Study's *Show
result* and *Follow newest*. 38 pass, none fails and 17 are not applicable, so K4 is met: A 21 pass and 10 not
applicable, no fail; AA 17 pass and 7 not applicable, no fail. The frame was walked by WP8.04 and last by WP8.20
([its walk](wp8.20-criteria.md)), the shared views by WP8.05 and WP8.21 ([its walk](wp8.21-criteria.md)), the served
form by WP8.06 ([its walk](wp8.06-criteria.md)) and undo by WP8.22 ([its walk](wp8.22-criteria.md)); a row here judges
what Analysis adds, and says where it rests on theirs.

The walk found six faults a small edit fixes and fixed each, walked again after. 1.4.10: at 320 × 256, where the frame
stacks, Analysis's three tabs after the frame's four widened the page to 481 px; the tab list now wraps and the page
keeps 320 px, at `de8c3a2`. 3.3.1 and 3.3.3: a revolution's colour typed as "red" was refused at its box with
Pydantic's own text, "1 validation error for MapGroup", the input as a dictionary and a link to errors.pydantic.dev;
the group's check now says "A colour is written as # and six hexadecimal digits, as #a0a0a0. It is red.", at
`7ed820d`. 2.4.6: a map's *Arrows* choice and its layer's switch named the vector by its key, "u_m_s" and "Arrows of
u_m_s"; they now say "velocity u", an ion's "Na+ current density j", at `60cebbb`. 1.1.1: a served table's group
chevron and a sorted column's arrow were generated content read into the button's name, "▸ Cut axis, r = 0 nm"; each
glyph takes an empty alternative, the name the cut's and the state said by `aria-expanded` and `aria-sort`, at
`2c3f626`. 3.3.2: a definition's held *Name* said why in the words of a run's read value, "It is read from the run and
not set here.", which is false; it now says "A definition keeps the name it was added with.", at `df742de`. 2.4.3:
*Lay out as tiles* run by the palette from a button of the properties folded the pane over that button before any
view stood, and the views' region took no focus, so it fell to the page's body, as WP8.20 found of a fold; the region
now takes it, ringed, and Tab goes on to the map's tab, at `93fc812`.

Four findings fail no criterion and are the author's. Choosing *Mirrored* or *Side by side* in a comparison's strip
or form writes the group's view, and the open view goes on drawing the difference until the group is selected again
after *Reset the layout*, as VER-112 (j)'s test does it (WB-117); the recommendation is that the plugin, on a read of
the tree whose `draws` changed for the selected group, closes its views and opens the new drawing's, as
`openOnceNamed` does for a new group (`web/plugins/analysis/index.ts:194-199`). A point picked on the current against
the bias, by a click or by the arrows and Enter, shows its run in silence, and the plot's description names no Enter
(`web/plugins/views/plot/view.ts:493-494,807-809`); the recommendation is that a pickable scene's description says
Enter shows the point's run and the readout names the run shown. Every write of the tree is one step named "Change of
the results" in the *Edit* menu and its notice, "Undo: Change of the results" for a probe placed as for a group
deleted (`src/nanopnp/gui/workbench/history.py:365-372`); the recommendation is that a suite's write names its step,
"Probe p1 placed". And VER-112 (j)'s comparison test fails in 2 of 4 runs of `test_gui_analysis.py` with
`test_gui_plugins.py` at `7f6e6e9` and in 2 of 5 after the fixes, and in none of 5 runs of the file alone or with
the side's tests, its *difference* view not yet open when read; the recommendation is that the test waits for the view
its read names.

The walk read the measures of [`wp8.12.json`](wp8.12.json) at `52616e6`: K1, axe-core, 0 of 24 runs failing over the
12 states of `analysis.states.json` in both themes; K2, 0 of 48; K3, 14 of 14 key actions in each theme, the six
regions reached in 42 presses one way and 41 the other in the light theme and 41 each way in the dark, each focus
ringed and topmost; K11, 2 of 2 tabs wired and 1 of 1 separator whole, moved from 50 to 57; C3 and P3 met. They were
not measured again after the fixes, which wrap a tab list below 768 px, change four texts, keep three glyphs out of
names and let the views' region take the focus. The walk drove Analysis with Playwright 1.63.0 (Node, through
`.claude/scripts/gui/frames.cjs`) and Chromium 158.0.8127.88 on SwiftShader, on servers of the state `solved`
(`python -m nanopnp.gui.web.server --state solved`: the charged tube's study solved at 0.05 V and swept over −0.05 and
0.05 V, with the comparison `tube-bias`), at 1440 × 900, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 × 1024
at 400 %), in the light theme, the dark one read from K1 to K3, and at 1440 × 900 under the criterion's text spacing,
with Chromium's accessibility tree for names, roles and states, and every `status`, `alert`, `log` and `aria-live`
region read by a mutation observer after each action; one run of the study gave a queue line its *Result*. The file:line evidence is `93fc812`'s, under `web/` unless it names another root. No person with a screen
reader has tried Analysis.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no `image-alt`, `svg-img-alt`, `role-img-alt` or `button-name` violation in 24 runs. A node's icon is hidden beside its label; the warning mark's "▲ 7" is hidden and said ", 7 deviations from the validated model" (`src/frame/SuiteTree.tsx:124-136`); the row's menu is "Actions of charged-tube, −50 mV" and a head's + "Add a probe" (`src/frame/SuiteTree.tsx:144,261`). The revolution is the `application` "The field turned about the pore's axis", its bar beneath reading "potential φ -49.97 mV 49.97 mV" (`plugins/views/revolved/view.ts:286-291,322-350`); the map and the plot are WP8.05's. Fixed at `2c3f626`: the table's glyphs (above; `plugins/views/table/view.ts:50-51,69`). |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | Analysis has no audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1, 0 of 24 runs failing. The tree is a `treegrid` "Tree of the suite": each head a level-1 row with its count, each node a row at its level, expanded where it holds nodes, its name its label and its mark's word (`src/frame/SuiteTree.tsx:169-195,229-278`). A run's deviations are a note, "Warning: 7 settings away from the validated model", its list a `list`; the forms' sections are named regions with headings, a group's toggles `aria-pressed`. *Probes*, *Quantities* and *Cut values* are tables with a caption, column heads and row heads, a cut's rows under a `rowgroup` head. The strip's choosers are a labelled `select` or a `group` of pressed buttons (`plugins/views/chrome.ts:453-500`). |
| 1.3.2 Meaningful Sequence | A | pass | The tree reads *Data*, *Definitions*, *Probes and cuts*, *Quantities*, *Plot groups*, a study's runs before its sweeps and a sweep's points under it; a run's form reads its actions, its deviations, its label, its quantities, then *About*; a view its strip, its choosers, its picture, its readout. The dock's order in tiles is WP8.04's (its 1.3.2 row). |
| 1.3.3 Sensory Characteristics | A | pass | The words name things, not places: "Show the 7", "Open in Runs", "Turn it in 3D", "Grey. Type a colour as # and six hexadecimal digits, as #a0a0a0.", and the empty tree's *Open Study's Runs*. |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the frame stacks below 768 px wide (WB-73). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | The mark is a glyph, a count and words, not its amber alone; a pressed chooser is filled and edged below in the accent, as a pressed tool (`plugins/views/views.css:156-159`; WP8.05's row); a map's or a revolution's colours carry values whose numbers the bar, a probe and the tables give (WP8.05's row). On the current against the bias the sweep is a line and a study's runs markers, the key naming each. |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 48 runs over the 12 states, both themes and densities, the mark, the deviations' note, the strip's choosers and the three tables among them. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide in the tree, a run's form, the map, the comparison, the current against the bias and *Cut values*; no text cut but the dock's tab titles, WP8.04's, each with its full name. |
| 1.4.5 Images of Text | AA | pass | The labels, the marks' counts, the bars' ends and the tables are text; the revolution's bar is HTML beneath its canvas. |
| 1.4.10 Reflow | AA | pass | Fixed at `de8c3a2` (above; `src/frame/frame.css:1856-1860`). Walked again at 320 × 256: the page 320 px wide in the tree, a run's form, the map, the comparison, the current against the bias and *Cut values*, the seven tabs on two lines; a tree label cut is whole in its `title` and its name, as the project's rows (WP8.20's row). |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control edge, focus ring or selected marker under 3:1 in 48 runs. |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing: the page 1440 px wide; the tree's labels and the form's choices cut with an ellipsis, each whole in its name and its list, the panes widened by their separators (WP8.06's row); no text overlapped, the three tables whole. |
| 1.4.13 Content on Hover or Focus | AA | pass | The heads' + show their tooltips by React Aria's `Tooltip`, which Escape closes and the pointer may enter (WP8.04's row); the rows' and the revolution's tips are the browser's `title`. A row's menu button stands on hover, focus or selection and is reached by ArrowRight (`src/frame/frame.css:2518-2527`). |
| 2.1.1 Keyboard | A | pass | K3: 14 of 14 key actions in each theme, among them a probe placed by P, Shift+ArrowRight and Enter, undone and redone; *Turn it in 3D* from a row's menu by ArrowRight; the revolution turned by an arrow; *Lay out as tiles* and *Reset the layout* by the palette. Walk: + of *Definitions* and *Probes and cuts* by ArrowRight and Enter; *Show the 7* and *Hide them* by Enter; *Follow newest* from the shown run's menu; a point of the current against the bias chosen by ArrowRight and shown by Enter (`plugins/views/plot/view.ts:807-809`); the strip's `select`s; the bottom tabs; *Result* by Enter, Analysis shown with *Shown run* selected. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions in every state. Escape leaves a row's menu to its row; the revolution takes its arrows, +, −, 0 and no Tab (`plugins/views/revolved/view.ts:446-450`); the map's is WP8.05's. |
| 2.1.4 Character Key Shortcuts | A | pass | P, C, R, M, [, ], +, − and 0 act only while the map or the revolution has the focus (`aria-keyshortcuts` on each), the criterion's exception; the palette's chords hold Ctrl (WP8.20's row). |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit: an undo's notice is WP8.22's, kept in the log. |
| 2.2.2 Pause, Stop, Hide | A | not applicable | Nothing moves by itself: the revolution turns only by a drag or a key, a sweep's point only by its chooser. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes; a write redraws the tree and its views once. |
| 2.4.1 Bypass Blocks | A | pass | The tree stands in the frame's `complementary` "Project", the forms in "Properties", the views in `main` "Views", the tables in the bottom panel's `region`; the regions' keys are WP8.20's. |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | K3: the regions reached in order both ways. Fixed at `93fc812` (above; `src/frame/ViewArea.tsx:186-192`), walked again: tiles from *Open in Runs* leaves the focus on "Views", ringed, and Tab reaches "Map of potential φ, shown run"; from a row it stays on the row. *Show the 7* keeps the focus on its button, then *Hide them*; a row's menu closed by Escape gives it back to the row; *Turn it in 3D* leaves it on the row; *Result* leaves it on the button, Analysis shown. |
| 2.4.4 Link Purpose (In Context) | A | not applicable | No link: *Result*, *Open in Runs* and *Show result* are buttons named for their action. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | Fixed at `60cebbb`: the arrows' "u_m_s" (above). The heads name the branches; a form heads with its node, "Shown: charged-tube, +50 mV, 21:38:37, Data"; a view is titled as its row; each table's caption names the run, "Cut values, charged-tube, +50 mV, 21:38:37"; the deviations' list names each case path and its validated value. |
| 2.4.7 Focus Visible | AA | pass | K3: each action's focus ringed. Walk: a row, its menu button and its items, *Show the 7*, a chooser and the revolution draw a 2 px ring; the views' region, 2 px in the focus colour after tiles. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: after each action and over the regions' walk the focus is topmost at its middle in every state. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture: the revolution turns by the drag's moves, each move acting alone, and by *Turn left*, *Turn right*, *Turn up* and *Turn down* (`plugins/views/revolved/view.ts:428-434`); the map is WP8.05's. |
| 2.5.2 Pointer Cancellation | A | pass | A row selects on the release (`src/frame/SuiteTree.tsx:234`); a menu item, a button and a picked point (Plotly's `plotly_click`, `plugins/views/plot/view.ts:770`) act on the release. |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes in 24 runs. *Result* is "Show the result of Run 1 of charged-tube in Analysis" (`src/frame/BottomPanel.tsx:295-303`); *Show the 7* "Show the 7, 7 settings away from the validated model" (`src/frame/Form.tsx:625`); a row's name starts with its label. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | The revolution's drag has the strip's four turns and the arrows; a probe is placed by a click or by P and Enter, a mark moved by M and a click (WP8.21's row). |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px in 48 runs, the rows' menu buttons, the heads' +, the choosers and the tables' heads among them. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All text is English; the deviations name the case's own values, "willems2020_nacl", which are names, not words of another language. |
| 3.2.1 On Focus | A | pass | A row's focus selects nothing: the arrows move it and Enter or a press selects (walk: ArrowLeft to *Data* left the selection on *Shown run*). |
| 3.2.2 On Input | A | pass | A chooser's choice sets its group's data or view and redraws, a change of content; the suite changes only on a press of *Result*, *Show result* or *Open in Runs*, each named for it. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it a run is shown by *Show this run* in the tree, *Show result* in Study and *Result* on a queue line, each named "in Analysis" where Analysis is not shown. |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | Fixed at `7ed820d` (above; `src/nanopnp/gui/workbench/suites/analysis.py:2676-2679`), walked again. A refusal stands under its box, its description: "An opacity is from 0 to 1: 0 ≤ opacity ≤ 1. It is 2.", "A probe's r is a finite number in nm, not abc.", a definition's unit "not a unit that the units library knows"; a probe outside the domain says "no value here" on the map. |
| 3.3.2 Labels or Instructions | A | pass | Fixed at `df742de` (above; `src/nanopnp/gui/workbench/suites/analysis.py:2460-2467,2809`). Each box is labelled, its unit beside it; *Value or expression* says "A number, or an expression of the fields and the other definitions."; a colour box shows its form; the probe's keys are said on P, "Probe at the centre: arrows move it, Enter places it, Escape leaves." |
| 3.3.3 Error Suggestion | AA | pass | Each refusal says what is taken: the colour's form, the opacity's range, an expression's operators and functions, "Write another unit." |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | Reversible: each write of the tree is a step Ctrl+Z takes back (RUL-8.12-3; walk: a probe placed, undone and redone); *Delete* asks first, "… is removed from the results." (`src/nanopnp/gui/workbench/suites/analysis.py:2223`), and *Shown run* is refused deletion; *Lay out as tiles* asks, *Cancel* focused. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation in 24 runs; K11: 2 of 2 tabs wired, 1 of 1 separator whole. The tree's rows expose level, expansion and selection; a held menu item is disabled with its reason (`src/frame/SuiteTree.tsx:151-160`); the choosers, toggles and switches expose their values; the bottom tabs are `tab`s of "Bottom panel". |
| 4.1.3 Status Messages | AA | pass | The probe's steps are said in the map's readout, a `status`: "Probe placed at r = 6.35 nm, z = 0.00 nm: Probe p1 at r = 6.35 nm, z = 0 nm: 23.08 mV."; an undo in WP8.22's notice; a table's count, "3 rows", in its `status`; a node's selection in the log. |
