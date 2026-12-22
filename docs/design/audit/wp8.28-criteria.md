# The criteria's walk: WCAG 2.2 A and AA over Study's runs and setup

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.28 changes in the workbench (K4; QR-16; the Phase 8 plan's
criterion 4): *Runs* with its filter, its window of rows and each sweep as a row that opens to its points; a sweep's
form and its three actions; the tabs *Manifest* and *Differences* with *Diff with* and *Diff two runs*; the quiet
notes and the queue's spoken line; *Outputs* as checkboxes; *Before the run* beside the study's column; and *Run all not
run* on the project map. 40 pass, none fails once two faults were fixed, and 15 are not applicable, so K4 is met:
A 23 pass and 8 not applicable; AA 17 pass and 7 not applicable. Study was walked by WP8.10
([its walk](wp8.10-criteria.md)), the shared table by WP8.21 ([its walk](wp8.21-criteria.md)) and the map by WP8.32
([its walk](wp8.32-criteria.md)); a row here judges what WP8.28 changes, and says where it rests on theirs.

The walk found two faults, both at 320 px wide (1.4.10) and both fixed with it. *Before the run* kept its two columns in
a narrow pane, so a value was drawn one letter to a line: under 320 px each value now stands under its name. And the
tabs of an area no longer all fit, *Manifest* and *Differences* being two more, so one past the edge could be neither
seen nor pressed: the tab bar now scrolls sideways and brings the tab shown into sight.

The walk drove the workbench with Playwright and its Chromium 159.0.8154.112 on SwiftShader, on a server in the state
`solved`, at 1440 × 900, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 × 1024 at 400 %), in the light theme, the
dark one read from K1 to K3 and the shots, and under the criterion's text spacing, reading the focus, the accessibility
tree and every `status` and `aria-live` region after each action. It cancelled a sweep of two points while one ran. The
kit's numbers are in [`wp8.28.json`](wp8.28.json). No person with a screen reader has tried these tools.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no violation. A sweep's row opens by a button named by the sweep, its arrow glyph no part of the name; the verdict's mark is hidden and its words stand beside it, "Ready to run". |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | Walk: *Runs* is a table whose rows have a row header each, the sweep's holding a button that states `aria-expanded`; a point's header names its place, "Point 1 of 2", under its sweep's row, the table's one level of rows under rows; a long table states `aria-rowcount` and each drawn row `aria-rowindex` (VER-103 (z)); *Outputs of a run* is a group of ten checkboxes, each named; *Before the run* is a region of that name with headings and a description list; *Manifest*'s groups are buttons that state `aria-expanded`. |
| 1.3.2 Meaningful Sequence | A | pass | A sweep's points follow its row; *Before the run* reads its verdict, the stages, the time, the outputs, the threads, the study's own values, then the physics, and follows the map. |
| 1.3.3 Sensory Characteristics | A | pass | The words name parts by name: "A sweep is picked. Open its row in Runs and pick a point.", "Choose a run under Diff with." |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the frame stacks at 720 and 320 px wide (WB-73). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A point's state and a sweep's counts are words; the picked row has a bar at its left edge beside its tint; a verdict has a glyph and its words. |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in either theme and density. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide on Study setup, Runs, *Manifest*, *Differences* and the project map; a table's columns past its edge are named by *More columns*. |
| 1.4.5 Images of Text | AA | pass | All text is text. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide on each, after the two fixes above. The tables and the map scroll sideways in their own boxes, as two-dimensional content may. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control's edge, focus ring or selected marker under 3:1, a checkbox's edge and a sweep's button among them. |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing: the summary, the checkboxes and the notes grow. A sweep's name in *Runs*, a path and a value of *Manifest* and a tab's title end in an ellipsis, each whole in its tooltip. |
| 1.4.13 Content on Hover or Focus | AA | pass | Nothing new shows on hover or focus but a cell's tooltip, the browser's own (WP8.21's row). |
| 2.1.1 Keyboard | A | pass | K3: 28 of 28 key actions in each theme, among them the link under *Before the run*, an output on and off, the sweep opened by Right and shut by Left, a point picked by Enter, a second run chosen under *Diff with* and *Diff two runs*. Walk: *Cancel sweep…* by Enter, its question answered by Tab and Enter; *Manifest* by Right on its tab and Enter. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions both ways; Escape closes the question of *Cancel sweep…*. |
| 2.1.4 Character Key Shortcuts | A | pass | No new shortcut; Right and Left open and shut a sweep only on its focused row. |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit. |
| 2.2.2 Pause, Stop, Hide | A | pass | A running sweep's counts and a running run's plot move for as long as they run, which the user started; *Cancel sweep…* and *Cancel run* stop them, and another run picked stills the plot. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes; a view reads a moving run at most every 500 ms. |
| 2.4.1 Bypass Blocks | A | pass | *Runs* is one Tab stop beside its filter, moved in by arrows, Home and End; a shut sweep is one row whatever its size. |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | Walk: a link under *Before the run* moves the focus to the field it names, which it was pressed to reach; the question of *Cancel sweep…* opens on *Cancel* and Escape returns to its button; once the sweep is cancelled the focus goes on to *Run the rest*; a sweep opened or shut keeps the focus on its row; *Diff two runs* keeps it on its button. |
| 2.4.4 Link Purpose (In Context) | A | pass | A link of *Before the run* is named by its value, "Bias: 20 mV", under *Set by the study*; a refusal's by its field. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | "Picked sweep", "Outputs of a run", "Before the run", "Diff with", "Away from the validated default" say what they hold; "Run the rest (2 points)" counts what it starts. |
| 2.4.7 Focus Visible | AA | pass | K3: every focus ringed, none unringed over the regions' walk. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: the focus topmost after each action; a row reached in a long table is scrolled into the window before it takes the focus (VER-103 (z)). |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture. |
| 2.5.2 Pointer Cancellation | A | pass | A row, a checkbox, a link and a button act on the pointer's release. |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | A column's width is set by dragging its head's edge; a double click on the edge shows its text whole and gives the width back, the arrows move it, and *Show the table's texts whole* in the *View* menu does so for every column (VER-103 (aa)). |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px, a checkbox with its label and a link of *Before the run* among them. A column's edge, 12 px wide as the frame's separators are and 8 px in a narrow area, passes by the equivalent of the *View* menu's command (WP8.04's row). |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All the new text is English; a manifest's keys are code. |
| 3.2.1 On Focus | A | pass | A focused row, checkbox or link changes nothing. |
| 3.2.2 On Input | A | pass | A ticked output is written, which the box says it holds; a run chosen under *Diff with* starts nothing until *Diff two runs*. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it a point's state uses the queue's words, and a verdict the marks of the map. |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | Walk: a concentration of −1 M reads "Concentration is −1 M. It must be > 0 M." in *Before the run* and in the form, each with a link to the field. |
| 3.3.2 Labels or Instructions | A | pass | A held button is described by its reason: "No point failed.", "No point is left to run.", "Choose a run under Diff with.", "Every study has a run." |
| 3.3.3 Error Suggestion | AA | pass | The refusal states the bound the value must keep. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | *Cancel sweep…* asks first, counts the points it stops and says that solved points keep their results; *Run the rest* starts the stopped ones again. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation; K11 met. Walk: the sweep's button states `aria-expanded`; *Diff two runs* and the held actions are disabled and described by their reason; *Run all not run*, held, states `aria-disabled` with its reason as its description. |
| 4.1.3 Status Messages | AA | pass | Walk: a picked run is said by its name and state and a picked sweep by its name, in the pane's `status`; over 10 s of a running sweep no region changed, the queue's reading "Queue running"; once cancelled it said the counts, "2 done, 2 stopped"; the filter says "1 of 2 rows". |
