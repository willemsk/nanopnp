# The criteria's walk: WCAG 2.2 A and AA over the guided route, the first study and a study's deletion

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.17 changes in the workbench (K4; QR-16; the Phase 8
plan's criterion 4): the guided route's layer with its ring and its card, the panel *Start from a structure*, the button
of each empty table, plot, map and molecule, the question before a study is deleted, and the clean-up of deleted
studies' runs in the settings. 45 pass, none fails, and 10 are not applicable, so K4 is met: A 26 pass and 5 not
applicable; AA 19 pass and 5 not applicable.
The frame was walked by WP8.04 and WP8.20, the project tree and the map by WP8.32, and every screen by WP8.16; a row
here judges what WP8.17 changes, and says where it rests on theirs.

The walk found two faults, fixed with it. The route's ring dimmed the page by a quarter while every control of it stays
in use, so text on a selected row fell to 4.1:1 (1.4.3) and a box's edge to 2.5:1 in the dark theme (1.4.11). It dims
by 12 % now. The kit reads each colour as set and did not see it, so a test computes the ratios. The other no criterion
names: after the shown study was deleted, *Study* kept a blank view area. The project map now opens in its place, and
holds *New study…* where no study is left.

The walk drove the workbench with Playwright and its Chromium on SwiftShader, on servers in the states `charged-tube`,
`shared` and `solved` and on an empty project, at 1440 × 900, 720 × 450 (1440 × 900 at 200 %) and 320 × 256
(1280 × 1024 at 400 %), and again under the criterion's text spacing. At each size it pressed *Back* from step 6 to
step 1 and left the route, reading the focus, every `status` and `alert`, and each box cut or past the window's edge.
The kit's numbers are in [`wp8.17.json`](wp8.17.json). No person with a screen reader has tried these screens.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no violation. The ring is `aria-hidden`, since the card names the control; the ✓ of a step done stands before "Done. Press Next.". |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | The card is a dialog named by its step's heading and described by its text; the first study's panel is a region named by its heading, its PDB ID a labelled box. |
| 1.3.2 Meaningful Sequence | A | pass | The card reads its count, title, text, state, then its buttons; the panel the drop, the PDB ID, the example, then the Library. |
| 1.3.3 Sensory Characteristics | A | pass | Each step names its control in words, "Press Build mesh", and *Show it* moves the focus there, so the ring is not needed to find it. |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation. Under 768 px the card stands at the window's foot or head. |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A step done says "Done. Press Next." beside its mark; a held step gives its reason in words. |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text of the card, the panel or a dialog under 4.5:1 in either theme and density. The page under the ring's dimming keeps 4.64:1 or more in the light theme and 5.09:1 in the dark one (VER-126 (l)). |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide at each step, no box cut. |
| 1.4.5 Images of Text | AA | pass | All text is text. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide at each step and on the panel. The card's text scrolls one way in the card, its buttons in sight. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control's edge or focus ring under 3:1. Under the dimming a control's edge keeps 3.41:1 on a panel or the frame in the light theme and 3.04:1 in the dark one (VER-126 (l)). Against the tint of a pressed button's fill it keeps 3.04:1 and 2.64:1; such an edge meets the panel on its outer side, where it keeps the ratios above. |
| 1.4.12 Text Spacing | AA | pass | Walk at the three sizes with the criterion's spacing: the card and the panel grow, and nothing is cut or out of the window. |
| 1.4.13 Content on Hover or Focus | AA | not applicable | Nothing new shows on hover or focus. |
| 2.1.1 Keyboard | A | pass | K3: the route is opened from the palette, stepped back, its control reached by *Show it* and left by Escape, in both themes. VER-126 (l) tabs through the page's controls beside the card. The drop has *Choose a file…* and *Browse…* beside it. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab leaves the card for the page, and Escape in it leaves the route; the six regions are reached both ways after it. |
| 2.1.4 Character Key Shortcuts | A | pass | No new shortcut. |
| 2.2.1 Timing Adjustable | A | pass | No step has a time limit. *Next* never moves by itself, and a run goes on with the page closed. |
| 2.2.2 Pause, Stop, Hide | A | pass | The bar of an upload or a fetch moves only while the work lasts, and an upload can be cancelled. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes. With *reduced motion*, no part of the layer moves or fades. |
| 2.4.1 Bypass Blocks | A | pass | The card takes the focus as its step opens, and *Show it* takes it to the lit control past every other. |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | Walk: the card holds the focus at each step; the route left gives it to the views, or over an empty project to the first study's panel (VER-126 (l)). A deletion asked from a study's row opens on *Cancel* and, once done, gives the focus to the project tree. |
| 2.4.4 Link Purpose (In Context) | A | pass | "Switch on Fetch structures by PDB ID", "Make a model, or take a shipped one, in the Library", and a held step's link names the tool it opens. |
| 2.4.5 Multiple Ways | AA | pass | The route opens from the start page, the *Help* menu and the palette. |
| 2.4.6 Headings and Labels | AA | pass | "Load a structure", "Set the salt", "Start from a structure", "Delete the study charged-tube?" say what they hold or ask. |
| 2.4.7 Focus Visible | AA | pass | K3: every focus ringed, the card's among them. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: the lit control, focused by *Show it*, is topmost. VER-126 (l) holds that the card never covers it at the three sizes, and the layer takes no pointer from the page. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture. |
| 2.5.2 Pointer Cancellation | A | pass | Each button acts on the pointer's release; the card takes no press before it has its place. |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | A structure dropped has two buttons that do the same. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All the new text is English. |
| 3.2.1 On Focus | A | pass | Nothing opens or moves on focus. |
| 3.2.2 On Input | A | pass | A file chosen makes the study, which the button and the text before it say; a PDB ID typed waits for *Fetch*. |
| 3.2.3 Consistent Navigation | AA | pass | *Back*, *Next*, *Show it* and *Leave the route* stand in one order on each step; the last step's *Next* reads *Finish*. |
| 3.2.4 Consistent Identification | AA | pass | An empty state's button has the name of the tool or the action that it leads to on every screen. |
| 3.2.6 Consistent Help | A | pass | *Guided route* stands in the *Help* menu whatever is open. |
| 3.3.1 Error Identification | A | pass | A refused file is named with its fault in an `alert` on the panel, or in a notice where the user has gone to another suite; a step that cannot go on says why above its buttons. |
| 3.3.2 Labels or Instructions | A | pass | Each step says what to type and the range that holds, "The corrections hold for 0 < c ≤ 5.3 M". |
| 3.3.3 Error Suggestion | AA | pass | "At 0 V there is no conductance. Set a bias that is not 0."; a damaged file, "Check the file, or fetch it again." |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | A study's deletion asks first, says how many runs stay, and Ctrl+Z undoes it. The clean-up asks first whatever the settings say, and says that it cannot be undone. A write from a tab that shows an earlier project is refused, and what was typed stays (VER-126 (q)). |
| 3.3.7 Redundant Entry | A | pass | The route asks for nothing twice: the salt box holds the model's value, and a bias set earlier is kept. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation. A held *Next* is disabled and described by its reason. |
| 4.1.3 Status Messages | AA | pass | Walk: "No run has started. Press Run study first." and "Done. Press Next." are said in a `status`, and an upload's progress too, without moving the focus. |
