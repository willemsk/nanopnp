# The criteria's walk: WCAG 2.2 A and AA over undo and redo

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.22 changes in the workbench (K4; QR-16; the Phase 8
plan's criterion 4; the plan's D9, item 8): the *Edit* menu after *File*, its *Undo* and *Redo* each named with the
step they would take back or put back; Ctrl+Z and Ctrl+Shift+Z outside a box, and in a box once text is typed there;
the palette's area *Edit*; the notice after an undo or a redo, "Undone: …" or "Redone: …", with *Show*; the refusal of
an undo, said in a notice; and the questions no longer asked, a value's *Reset* in its form and in the changed values,
*Stop exposing*, *Remove variable*, *Remove axis* and *Discard edit*. 37 pass, none fails and 18 are not applicable,
so K4 is met: A 21 pass and 10 not applicable, no fail; AA 16 pass and 8 not applicable, no fail. The frame was last
walked by WP8.20 ([its walk](wp8.20-criteria.md)) and the shared views by WP8.21 ([its walk](wp8.21-criteria.md));
a row here judges what WP8.22 changes, and says where it rests on theirs.

The measures and the walk found two faults a small edit fixes, each measured or walked again after. 1.4.11: the title
bar's menu button, open or under the pointer, drew its edge in the divider's colour, 1.37:1 against the bar in the
light theme and 1.31:1 in the dark; K2 found it on the new `edit-menu` state, and the button now draws the controls'
edge (`web/src/frame/frame.css:1016-1021`, fixed at `7a2a5e0`), K2 0 of 8 runs failing on the two new states after
it and 0 of 376 in the `RUN`. The second fault breaks no criterion's text: an undo refused because a file changed
outside the workbench empties the history (D4), but named no topic, so every page's *Edit* menu went on offering
"Undo: Temperature of physics model charged-tube", enabled, a step the server no longer held, until the next edit. The
emptied history now names `frame:history` and the route sends a refused write's topics where it names it
(`src/nanopnp/gui/workbench/history.py:452-455`, `src/nanopnp/gui/workbench/app.py:284-289`, fixed at `e87c49d`);
walked again, the page's history read `{undo: null, redo: null}` within 0.5 s of the refusal.

One look fails no criterion and goes to the digest: the `edit-menu` state shows the study's ✕ and "1 problem" because
the temperature it writes, 301.25 K, is outside the 298.15 K at which the electrolyte's correction is fitted, a
refusal the physics owes and the `undone` state, its step undone, no longer shows.

The walk read the measures of the `RUN` at `25868d6` ([`wp8.22.json`](wp8.22.json)): K1, axe-core, 0 of 188 runs
failing over the 94 states of `frame.states.json` and the five suites' files in both themes, `edit-menu` and `undone`
among them; K2, 0 of 376; K3, 123 of 123 key actions in each theme, the six regions reached both ways in every file
with every focus ringed and topmost; K11 met in every file; P1 met in Molecular and Meso. K1 to K3 were not measured
again after `e87c49d`, which sends a topic and draws nothing new.
The walk drove the workbench with Playwright 1.65.2 (Python) and Chromium 158.0.8127.88 on SwiftShader, on a server of
the state `charged-tube`, at 1440 × 900, 900 × 800, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 × 1024 at
400 %), in the light theme, the dark one read from K1 to K3 and the shots, and under the criterion's text spacing,
with every `status`, `alert` and `aria-live` region read after each action. The file:line evidence is this step's,
under `web/src/` unless it names another root. No person with a screen reader has tried undo and redo.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no `image-alt`, `svg-img-alt`, `role-img-alt` or `button-name` violation in 188 runs. The notice's close is an icon named "Close the notice" (`frame/Notices.tsx:72-77`); *Undo* and *Redo* are text in the menu, the palette and Meso's form. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1, 0 of 188 runs failing. *Edit* is a `menu` named "Edit" of two `menuitem`s, the chord a `kbd` in each (`frame/TitleBar.tsx:60-80`); the palette heads its two options with *Edit* (`frame/Palette.tsx:33`); the notice is an item of the notices' list in a `status` (`frame/Notices.tsx:66-80`). |
| 1.3.2 Meaningful Sequence | A | pass | The menus read *File*, *Edit*, *View*, *Go*, *Help* (`frame/TitleBar.tsx:14-47`); a menu item reads its name, then its chord; a notice its text, *Show*, then its close. |
| 1.3.3 Sensory Characteristics | A | pass | The words name the step, not a place: "Undo: Temperature of physics model charged-tube", "Undone: New continuum model walked", and *Show* opens what the step names. |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the menu and the notice keep the page's width (walk). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A *Redo* with nothing to redo is greyed and `aria-disabled`, and names no step, "Redo" against "Undo: Temperature of physics model charged-tube" (walk; VER-102 (t)). |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 376 runs over the 94 states, both themes and densities, the menu open with its greyed *Redo* (disabled, so excepted) and the notice with *Show* among them. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the menu 418 px wide from x = 133 to 551, its items 28 px tall, no text cut; the page 720 px wide. |
| 1.4.5 Images of Text | AA | pass | The step's name, the chords and the notice are text. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide; the menu 298 px wide, x = 17 to 315, "Undo: Temperature of physics model charged-tube" on two lines and "Ctrl Shift Z" wrapping in its `kbd`; the notice 288 px wide, x = 16 to 304, its text on two lines beside *Show* and the close. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control edge, focus ring or selected marker under 3:1 in 376 runs. Fixed at `7a2a5e0`: the open menu button's edge was 1.37:1 and 1.31:1 (above). |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 and 900 × 800 with the criterion's spacing: the menu 516 px wide, its name and chord inside each item, none overflowing; the notice 420 px wide at 900 × 800, its text on two lines, *Show* and the close whole. |
| 1.4.13 Content on Hover or Focus | AA | pass | *Edit* opens on a press, not a hover, and Escape closes it with the focus back on its button (walk). A notice comes from an action, not a hover; it stays while the pointer or the focus is on it (`frame/Notices.tsx:50-64`, WP8.04's row). |
| 2.1.1 Keyboard | A | pass | K3: 123 of 123 key actions in each theme over the six files. Walk: Ctrl+Z and Ctrl+Shift+Z outside a box; *Edit* by Enter, its first item focused, Enter undoing; the palette's "undo" by Enter; the notice's *Show* reached by Tab, 26 presses from the page, and Enter opening Physics with Temperature's box focused; a form's *Reset* by Enter. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions in every file. Escape leaves the menu and the palette; a box keeps Ctrl+Z only for its own typed text, and Tab leaves it (`platform/commands.ts:54-68,148-163`). |
| 2.1.4 Character Key Shortcuts | A | pass | Both chords hold Ctrl and are rebound in the settings (`frame/commands.ts:356-374`); in a box typed in since it took the focus they are left to the box (VER-102 (t)). |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit: a notice goes after 8 s unless the pointer or the focus is on it, and the log keeps its line with *Show* (`frame/Notices.tsx:11,50-56`; `frame/BottomPanel.tsx:402`). The history lasts while the workbench runs. |
| 2.2.2 Pause, Stop, Hide | A | not applicable | Nothing new moves, blinks or scrolls; a notice appears once and goes. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes; an undo redraws the form and the views once. |
| 2.4.1 Bypass Blocks | A | pass | *Edit* is one Tab stop in the title bar's `nav` "Menus"; the frame's landmarks stand (WP8.20's row). |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | K3: the regions reached in order both ways. Walk: an undo from *Edit* leaves the focus on its button; a form's *Reset*, hiding itself, leaves it in the field's box (`frame/Properties.tsx:82,182`), and Ctrl+Z there takes the reset back with the focus kept; an undo of "New continuum model walked" removes the item and leaves the focus on the branch's +; Ctrl+Z with the focus on the page leaves it there, and nothing moves (D6). |
| 2.4.4 Link Purpose (In Context) | A | not applicable | No new link: *Show* is a button, named for its action beside the step it opens. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | The menu and the palette's area say *Edit*; each item names its step; the setting's description says what still asks, "When off, an action that asks first, such as Reset layout, Cancel all, Quit or a plugin's own, acts at once." (`src/nanopnp/gui/web/settings.py:226-235`). |
| 2.4.7 Focus Visible | AA | pass | K3: each action's focus ringed, none unringed over the regions' walk. Walk: the menu's item and the *Edit* button draw a 2 px ring; *Show* and the field's box after it too. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: after each action and over the regions' walk the focus is topmost at its middle in every file. Walk: the menu's first item, the *Edit* button after Escape and after an undo, *Show* and the box it focuses each topmost. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture: each action is one click. |
| 2.5.2 Pointer Cancellation | A | pass | The menu's items, *Show* and the close act on the release (React Aria's `MenuItem` and `Button`). |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes in 188 runs. An item's name is its text, "Undo: Temperature of physics model charged-tube Ctrl Z"; the palette's "Undo Ctrl Z". |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | not applicable | Nothing new is dragged. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px in 376 runs; walk: each item 418 × 28 px, *Show* 34 × 24 and the close 24 × 24, the palette's option 26 px tall. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All text is English. |
| 3.2.1 On Focus | A | pass | A menu item's focus changes nothing; a box's focus only forgets that it was typed in (`platform/commands.ts:149-151`). |
| 3.2.2 On Input | A | pass | An undo changes the project's content and says it; it moves no suite, item or focus by itself, *Show* doing that at the user's press (D6; VER-102 (t)'s notice test: the suite stayed Continuum). |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it *Undo* and *Redo* keep their names and chords in the menu, the palette and Meso's form (`src/nanopnp/gui/workbench/suites/meso.py:1218-1219`). |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | A refused undo is said in a notice in the `status`: "models/physics/charged-tube.yaml was changed outside the workbench since this edit, so it is not undone. The history is cleared." (walk), and the menu then offers no step (fixed at `e87c49d`, above); a build not ended refuses in words. |
| 3.3.2 Labels or Instructions | A | pass | Each item names the step it acts on; the menu shows each chord. |
| 3.3.3 Error Suggestion | AA | pass | The build's refusal says what to do: "Wait for the build to end, or cancel it, before you undo this." (`src/nanopnp/gui/workbench/history.py:418-421`); the outside change's says the history is cleared, no correction being known. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | Reversible: a reset, *Stop exposing*, *Remove variable*, *Remove axis* and *Discard edit* act at once and Ctrl+Z takes each back (walk: the reset's file restored byte for byte, the box back at 299.15; VER-107 (k), VER-108 (g)); a deletion, *Cancel all*, *Reset the layout* and *Quit* still ask, *Cancel* focused (WP8.20's row). |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation in 188 runs; K11: every file's tabs wired and separators whole. *Redo* with nothing to redo is `aria-disabled`, and each item's name follows the history the page reads (VER-102 (t)), an emptied one too since `e87c49d`. |
| 4.1.3 Status Messages | AA | pass | "Undone: Temperature of physics model charged-tube" and "Redone: …", a refusal, and the undo of a creation, "Undone: New continuum model walked" with no *Show*, the item gone, stand in the notices' `status` (`frame/Notices.tsx:66`); the log keeps each line. |
