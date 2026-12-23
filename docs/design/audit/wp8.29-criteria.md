# The criteria's walk: WCAG 2.2 A and AA over Sweep's form

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.29 changes in the workbench (K4; QR-16; the Phase 8 plan's
criterion 4): Sweep's form in its three modes, with an axis's steps and origin, a sample's ranges, method, count and
seed, *Points from a CSV* with a CSV linked, gone and copied in, *Plan*'s estimate and *Cluster script*; and the column
*Start* of *Points*. 39 pass, none fails, and 16 are not applicable, so K4 is met: A 22 pass and 9 not applicable; AA
17 pass and 7 not applicable. Study was walked by WP8.10 ([its walk](wp8.10-criteria.md)) and WP8.28
([its walk](wp8.28-criteria.md)), and the shared table by WP8.21 ([its walk](wp8.21-criteria.md)); a row here judges what
WP8.29 changes, and says where it rests on theirs.

The walk found two faults of wording, which fail no criterion, both fixed with it. Where a sweep did not plan, *Plan* was
an empty box that a screen reader heard as "Note:"; it now says where the reason stands. And a CSV that is gone was
refused in the loader's words, "1 problem in the case document axes.0: The axis 'steps':" before the reason; the row and
*Points* now give the reason alone.

The walk drove the workbench with Playwright and its Chromium 159.0.8154.112 on SwiftShader, on a server in the state
`solved`, at 1440 × 900, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 × 1024 at 400 %), in the light theme, the
dark one read from K1 to K3 and the shots, and under the criterion's text spacing, reading the focus, the fields' names
and every `status`, `alert` and `aria-live` region after each action. It renamed a linked CSV while Sweep was open, and
put it back. The kit's numbers are in [`wp8.29.json`](wp8.29.json). No person with a screen reader has tried the form.
The explanations went behind (i) symbols and the names above their boxes after the walk, by the author's marks; the rows
that this changes, 1.4.10, 1.4.13, 3.2.2 and 3.3.2, say what holds now.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no violation. A removal's cross and a note's mark are hidden beside their words: "Remove axis, bias, V", "Passed: Script written". |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | Walk: an axis is a row of the table *Axes*, a field in it that heads no column named by its own label and its row's, "Origin, bias, V", "Minimum, bias, V"; the *Points* table's column *Start* has a head as the others do; *Points from a CSV*, *Sample*, *Plan* and *Cluster script* are headed sections. |
| 1.3.2 Meaningful Sequence | A | pass | The mode comes first, then the axes, then what the mode adds (the sample's method, count and seed, or the CSV), a new axis, the plan and the script. |
| 1.3.3 Sensory Characteristics | A | pass | The words name parts by name: "Its axis says why.", "Solves at once: 1, as set in Settings." One hint says that a CSV's points "replace the axes above", the section before it in reading order too. |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the frame stacks at 720 and 320 px wide (WB-73). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A refusal is a sentence at its field and a written script a note with a mark and the words "Script written". |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in either theme and density. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide in each of the three modes and with a CSV that is gone. |
| 1.4.5 Images of Text | AA | pass | All text is text. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide in each mode and with a CSV that is gone, no part of the form past its edge; the names, above their boxes since, were read again in the usual pane, 230 px wide, and not at 320 × 256 (VER-123 (m)); a linked file's long path wraps. *Points* scrolls sideways in its own box, as a data table may. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control's edge, focus ring or selected marker under 3:1. |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing, over *Sample* with a refusal shown: the rows, hints and refusal grow. *Method*'s value ends in an ellipsis, whole in its opened list. |
| 1.4.13 Content on Hover or Focus | AA | pass | An (i) symbol's box opens on hover and on focus, stays while the pointer is on it, and shuts on Escape without moving the pointer (VER-123 (m)); a term's explanation is the glossary's own (WP8.21's row). |
| 2.1.1 Keyboard | A | pass | K3: 35 of 35 key actions in each theme, seven of them the package's: *Sample* chosen, *New seed*, *Every combination*, *Symmetric* steps, another origin, the five writes undone by Ctrl+Z, and *Write cluster script*. A CSV is chosen by *Browse…*, the dialog of every file field. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions both ways; Escape closes the dialog of *Import points…*. |
| 2.1.4 Character Key Shortcuts | A | pass | No new shortcut. |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit. |
| 2.2.2 Pause, Stop, Hide | A | not applicable | Nothing on Sweep moves by itself. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes. |
| 2.4.1 Bypass Blocks | A | pass | The regions stand (WP8.04's row); K3 crosses the six in 65 presses of Tab. |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | Walk: the focus stays on the choice of a mode or of steps though the fields after it change, and on *New seed* and *Write cluster script*; after *Copy into the sweep*, whose button leaves, it is on *Keep the file linked*; Escape in the file dialog returns it to *Browse…*. K3: once an axis is removed it is on *Combine rows as*. |
| 2.4.4 Link Purpose (In Context) | A | pass | No new link but the glossary's terms, each named by its term. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | "Combine rows as", "Steps of bias, V", "Count each side", "Points from a CSV", "Keep the file linked" and "Cluster script" say what they hold. |
| 2.4.7 Focus Visible | AA | pass | K3: every focus ringed, none unringed over the regions' walk. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: the focus topmost after each action. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture. |
| 2.5.2 Pointer Cancellation | A | pass | A choice, a switch and a button act on the pointer's release. |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes; a row's field is named by the label it shows, then its row's. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | No new drag; a column's width in *Points* is set as WP8.28's row says. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px, a removal's cross and a switch among them. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All the new text is English; a case key in the CSV's hint is code. |
| 3.2.1 On Focus | A | pass | A focused field, choice or button changes nothing. |
| 3.2.2 On Input | A | pass | A choice of the mode or of an axis's steps changes the fields after it and moves no focus; the (i) symbol by the mode says what it does, and Ctrl+Z takes it back. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it a point's state uses the queue's words, and a verdict the marks of the map. |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | Walk: each refusal stands at its field: "Logarithmic steps need two ends of one sign, neither 0. The ends are -0.05 and 0.05.", "The count of steps on each side is 0. Set count >= 1.", "A logarithmic range needs a minimum above 0." A linked CSV that is gone is named in its axis's row. |
| 3.3.2 Labels or Instructions | A | pass | The explanations stand behind (i) symbols by the names and are the controls' descriptions: *Values* says "Values apart by commas."; the CSV's says what its first row holds, with an example. *Run sweep*, held, is described by its reason, "The CSV of points is not read. Its axis says why." |
| 3.3.3 Error Suggestion | AA | pass | Each refusal says what to do: "Copy them into the sweep first, or remove its axis.", "Put it back, or name another file." |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | Each write is one step that Ctrl+Z undoes, an axis removed among them; K3 undoes six. A script is written and not run. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation, and none with a CSV that is gone or a script written; K11 met. The added fields are the form's own kinds, each with a name. |
| 4.1.3 Status Messages | AA | pass | Walk: a refusal is an alert; *Plan*'s first line and the count of rows are said as they change, "Note: Waves: 6, over 6 points."; the script's note is said, "Passed: Script written", with its folder and files. |
