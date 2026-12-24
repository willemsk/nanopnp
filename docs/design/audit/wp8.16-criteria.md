# The criteria's walk: WCAG 2.2 A and AA over the whole workbench

This walks WCAG 2.2's 31 A and 24 AA criteria over every suite of the rebuilt workbench, the frame and the shared
views, as WP8.16's audit (K4; QR-16; the Phase 8 plan's criterion 4). 40 pass, none fails once four faults were fixed,
and 15 are not applicable, so K4 is met: A 23 pass and 8 not applicable; AA 17 pass and 7 not applicable.

The walk found four faults, each fixed with it:

- **1.4.4 and 1.4.10, the settings.** A setting's name kept one column beside its control, 47 px wide at 720 px and
  19 px at 320 px, so that names were cut and *Density*'s changed mark lay on its (i). Below 800 px the control now
  stands under the name (VER-102 (q)).
- **1.4.10, every dialog.** A sheet began 72 px down whatever the page's height, so that on a page of 256 px the
  settings ended 36 px below it, with no way to scroll there. It now begins at 8 % of a page lower than 900 px
  (VER-102 (q)).
- **1.4.10, the *Change…* window.** At 320 × 256 its models lay over its differences, and a press on a model did not
  reach it. Its parts now stand one under the other (VER-120 (k)).
- **1.4.12, Electrolyte's plot.** Under the criterion's spacing, one name of its key, which joins four curves, left the
  plot 40 px, and the axis's title was cut. Such a name takes a line for each curve, and the plot is wide with and
  without the spacing (VER-125 (o)).

The walk drove 46 states, some of each of the nine states files, in Playwright's Chromium on SwiftShader, at
320 × 256 (1280 × 1024 at 400 %), 720 × 450 (1440 × 900 at 200 %) and 1440 × 900 under the criterion's text spacing, in
the light theme. At each it read the page's width, each text past an edge, each part that scrolls sideways and each text
cut in height, and its shots were looked at. The states with a plot were taken again with the spacing set before the
plot was drawn, as a reader's own style sheet sets it. The faults' states were walked again after the fixes.

What needs an action rests on K1 to K3 and the tests of [`wp8.16.json`](wp8.16.json), and on each package's own walk,
which drove its screens by hand: [the frame](wp8.04-criteria.md) and [its later parts](wp8.20-criteria.md),
[the shared views](wp8.21-criteria.md), [undo](wp8.22-criteria.md), [Molecular](wp8.08-criteria.md),
[Meso](wp8.09-criteria.md), [Continuum](wp8.07-criteria.md), [Physics](wp8.27-criteria.md),
[Study](wp8.28-criteria.md) and [Sweep](wp8.29-criteria.md), [Analysis](wp8.12-criteria.md) and
[the Library](wp8.32-criteria.md). A row below says so by "earlier walks". No person with a screen reader has tried
the workbench.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no violation in 404 runs. Each icon button has its name, the molecule's switches, now icons, among them. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1: no violation. *Record* and each folded section are a heading with a button that states `aria-expanded`; tables have their header cells. |
| 1.3.2 Meaningful Sequence | A | pass | At 320 px the frame reads the suites, the tree, the properties, the views, then the panel; a setting its name, then its control. |
| 1.3.3 Sensory Characteristics | A | pass | The texts name a part by its label, and a refusal names the field by its label (WB-81). |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the frame stacks on a narrow page (WB-73). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | Each state in colour has a glyph or a word beside it, and a pressed tool an accent edge; earlier walks. |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 808 runs, both themes and densities. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide in every state, no text cut after the settings' fix above. A long run's name and a file's path end in an ellipsis, whole in their tooltip. |
| 1.4.5 Images of Text | AA | pass | Every text is text, those of the plots and the maps among them; the molecule's canvas holds none but its axes' glyph. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide in every state, after the fixes above. Tables, the project map, the matrix, the changed values, the keys' table and an equation scroll sideways in their own box, as two-dimensional content may. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control's edge, focus ring or selected marker under 3:1. A contour is the theme's ink within a line of the canvas's ground, so that it is read on either end of a colour map (VER-125 (k)). |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing: no text lost after Electrolyte's fix above. In *Overview*'s narrow table "Concentration" breaks onto a second line, all of it drawn; a name cut in the tree or a tab is whole in its tooltip. |
| 1.4.13 Content on Hover or Focus | AA | pass | A tooltip and an (i) box stay under the pointer and shut on Escape; earlier walks. The switches' tooltips are the strips' own. |
| 2.1.1 Keyboard | A | pass | K3: each of the 210 key actions of the nine files passes in both themes, *Export* and the switches by VER-125 (i) and (j). |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions both ways in each file. |
| 2.1.4 Character Key Shortcuts | A | pass | A single letter acts only while the view that names it holds the focus; every other shortcut holds a modifier and can be changed; earlier walks. |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit. |
| 2.2.2 Pause, Stop, Hide | A | pass | A running build's bar moves and stops with it, still under reduced motion; the queue and the log hide with the panel. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes. |
| 2.4.1 Bypass Blocks | A | pass | The regions are landmarks, each reached by Tab, and Ctrl+B and Ctrl+J fold the tree and the panel. |
| 2.4.2 Page Titled | A | pass | The page is "nanopnp workbench". |
| 2.4.3 Focus Order | A | pass | K3: the regions reached in order both ways, and each action keeps or places the focus. *Export*'s menu gives it back to its button (VER-125 (i)). |
| 2.4.4 Link Purpose (In Context) | A | pass | A link names its place, as "nanopnp user guide" in the help; earlier walks. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | The mark `words`: no text of the 203 states breaks a rule of WB-21, WB-52 or WB-79 to WB-81. |
| 2.4.7 Focus Visible | AA | pass | K3: no stop without its ring. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: the focus is topmost after each action. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture; earlier walks. |
| 2.5.2 Pointer Cancellation | A | pass | A control acts on the release. The press that now makes a view active is no action: it changes no value, and another press undoes it. |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | Every drag has its keys or its buttons, the dock's by K11; no new drag. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px. |
| 3.1.1 Language of Page | A | pass | `lang="en"` on the page. |
| 3.1.2 Language of Parts | AA | pass | All the text is English. |
| 3.2.1 On Focus | A | pass | A focused control opens nothing but its tooltip; a focused view becomes the active one, whose section the properties show. |
| 3.2.2 On Input | A | pass | A value typed or chosen writes that value; *Units* rewrites the units in place and moves nothing. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it *Export* has one icon and one place on every plot and table. |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | A refusal stands at its field as an `alert` and names it by its label (VER-125 (a)). |
| 3.3.2 Labels or Instructions | A | pass | K1: every control has a label; a unit stands beside its box, a plot's axis range among them (WB-79). |
| 3.3.3 Error Suggestion | AA | pass | A refusal says what to write or where to go, "Choose another model in Equations."; earlier walks. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | A write is one step that Ctrl+Z undoes, and a deletion asks first; earlier walks. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation. A switch of the molecule states `aria-pressed`. |
| 4.1.3 Status Messages | AA | pass | A copy, a save and a view's readout are said in a `status` with the focus kept; earlier walks. |
