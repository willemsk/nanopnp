# The criteria's walk: WCAG 2.2 A and AA over the whole workbench

This walks WCAG 2.2's 31 A and 24 AA criteria over the whole workbench as WP8.19 closes Phase 8 (its D7; QR-16; the
Phase 8 plan's criterion 4), WP8.17's guided route and WP8.18's composer among its screens. 46 pass (A 26, AA 20),
9 are not applicable (A 5, AA 4), and none fails once the faults below were fixed, so K4 is met. 15 of those that pass
(A 8, AA 7) rest on a number of the package's audit over the nine states files (K1, K2, K3, K11 or `words`;
[the record](wp8.19.json)), which each such row names.

The walk found eight faults, each fixed with it:

- **1.4.4 and 1.4.10, two areas one under the other.** On a stacked page they shared the height of one, and Mesh's map
  kept 40 px, its key and its bar cut. Each now adds its own 480 px (WB-73; VER-102 (q)).
- **1.4.10, a map narrower than 160 px of plot.** Its key took the plot's width, as little as 54 px, and was cut with no
  scroll. It now takes the map's, and scrolls (VER-103 (ab)).
- **1.4.10 and 1.4.12, a plot of two panels.** A section plot's title left the plot by 15 px under the criterion's
  spacing and by 73 px at 320 px, where its panels were some 40 px high. A long title now folds, each panel has 180 px,
  a narrow plot's key stands over its panel, and the view scrolls (VER-125 (o)).
- **1.4.10, a chooser of runs.** Its box was wider than a view at 320 px. It now ends at the view's edge (VER-103 (ab)).
- **1.4.10, the console.** Its placeholder ran onto a second line that the box hid. The box now grows to hold it
  (VER-115 (l)).
- **1.4.4, a choice cut short in its box** had its whole words nowhere. Its tooltip now holds them (VER-102 (q)).
- **2.4.7, the settings.** The search box lost its focus ring at the top and the left, other controls at the left, and
  *Unused models* in the tree on three sides. Each ring is now whole there (VER-102 (q)).
- **The changed values' table** made the page longer than what it held, some 400 px of blank at 320 px. No criterion
  failed (VER-102 (q)).

The walk drove 102 states, of all nine states files, in Playwright's Chromium on SwiftShader, at 320 × 256 (1280 × 1024
at 400 %), 720 × 450 (1440 × 900 at 200 %) and 1440 × 900 with and without the criterion's text spacing, in the light
theme. At each it read the page's width, each text past an edge, each part that scrolls sideways and each text cut in
height, with the focus rings that a box cuts at the last, and its shots were looked at. The states with a plot were
drawn again with the spacing set before the plot. The faults' states were walked again after the fixes.

What needs an action rests on K1 to K3, on [WP8.16's walk of the whole](wp8.16-criteria.md) and on the walks that it
names, and on those of [the guided route](wp8.17-criteria.md) and [the composer](wp8.18-criteria.md), which drove their
screens by hand. A row says so by "earlier walks". No person with a screen reader has tried the workbench.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: axe-core found nothing in 454 runs. Each icon button has its name; the guided route's ring is hidden from a screen reader, since the card names the control (WP8.17's walk), and an equation carries its MathML (WP8.18's). |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1: axe-core found nothing in 454 runs. *Record* and each folded section are a heading with a button that states `aria-expanded`; tables have their header cells; the route's card is a dialog named by its step, and an equation's chips a named `toolbar`. |
| 1.3.2 Meaningful Sequence | A | pass | Walk at 320 px: the frame reads the suites, the tree, the properties, the views, then the panel; a setting its name, then its control. The areas of the views read from the top and from the left. |
| 1.3.3 Sensory Characteristics | A | pass | The texts name a part by its label, a refusal its field (WB-81), and a step of the guided route its control in words, "Press Build mesh". |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the frame stacks on a narrow page (WB-73). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | Each state in colour has a glyph or a word beside it: a pressed tool an accent edge, a term in force a tick, a step done "Done. Press Next.". |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: 0 of 908 checks failed. WP8.17's walk found 4.64:1 or more under the route's dimming. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide in every state, and no text cut after the fixes above. A long name and a file's path end in an ellipsis, whole in their tooltip, a choice in its box now too. |
| 1.4.5 Images of Text | AA | pass | Every text is text, those of the plots, the maps and the equations among them; the molecule's canvas holds none but its axes' glyph. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide in every state, after the fixes above. Tables, the matrix, the project map, the keys' table, the text editor and an equation scroll sideways in their own box, as two-dimensional content may. Views side by side on a wide page stay so at 320 px, about 150 px each, and *Maximise* gives one the whole width; a key of many entries leaves a plot's curves little of it, whose numbers the plot's table holds ([REV-8.19-5](../../project/review/REV-8.19-5.md)). |
| 1.4.11 Non-text Contrast | AA | pass | K2: 0 of 908 checks failed. A contour is the theme's ink within a line of the canvas's ground, so that it is read on either end of a colour map (VER-125 (k)). |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing: no text lost after the section plot's fix above. A name of Electrolyte's or *Mesh quality*'s key passes its plot's edge where the spacing is set on a plot already drawn, and is whole once the plot is drawn under it, as a reader's own style sheet has it. |
| 1.4.13 Content on Hover or Focus | AA | pass | A tooltip and an (i) box stay under the pointer and shut on Escape; WP8.16's walk. A cut choice's tooltip is the browser's own. |
| 2.1.1 Keyboard | A | pass | K3: 220 of 220 actions by keys alone, in both themes, over the nine states files. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach each of the six regions, in the nine states files and both themes. Escape leaves the guided route's card, and Tab goes from it to the page (WP8.17's walk). |
| 2.1.4 Character Key Shortcuts | A | pass | A single letter acts only while the view that names it holds the focus; every other shortcut holds a modifier and can be changed; WP8.16's walk, and no single-letter shortcut since. |
| 2.2.1 Timing Adjustable | A | pass | No step of the guided route has a time limit, and a run goes on with the page closed; WP8.17's walk. |
| 2.2.2 Pause, Stop, Hide | A | pass | The bar of a build, an upload or a fetch moves only while the work lasts, and can be stopped with it; the queue and the log hide with the panel. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes. |
| 2.4.1 Bypass Blocks | A | pass | The regions are landmarks, each reached by Tab; Ctrl+B and Ctrl+J fold the tree and the panel, and *Show it* takes the focus from the route's card to its control. |
| 2.4.2 Page Titled | A | pass | The page is "nanopnp workbench". |
| 2.4.3 Focus Order | A | pass | K3: after each of its 220 actions the focus is kept, in both themes. By earlier walks the route's card takes the focus at each step and gives it to the views, and the composer's focus follows the term pressed. |
| 2.4.4 Link Purpose (In Context) | A | pass | A link names its place, as "nanopnp user guide" or "Go to Flow, for Advection"; earlier walks. |
| 2.4.5 Multiple Ways | AA | pass | The guided route opens from the start page, the *Help* menu and the palette, and each tool from the tree, the suites and the palette. The workbench is one page, so that the criterion asks for nothing more. |
| 2.4.6 Headings and Labels | AA | pass | The mark `words`: none refused in 228 states. |
| 2.4.7 Focus Visible | AA | pass | K3: the focus has its ring after each of its 220 actions, in both themes. The walk also looked for a ring cut by its box: the settings' are whole after the fix above. The tree's first row, a table's head, the ends of a map's bar and *Show the panel* lose one side of four, and stay seen. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: the focused control lies on top after each of its 220 actions, in both themes. The route's card never covers the control that it lights, at three sizes (VER-126 (l)). |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture; earlier walks. |
| 2.5.2 Pointer Cancellation | A | pass | A control acts on the release, the composer's chips and the route's buttons too; earlier walks. |
| 2.5.3 Label in Name | A | pass | K1: axe-core's `label-content-name-mismatch` found nothing in 454 runs. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | K11: the dock's separators move by keys in each of the nine states files. Every other drag has its keys or its buttons, a structure dropped on the first study's panel *Choose a file…* and *Browse…*; earlier walks. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: 0 of 908 checks failed, those for targets under 24 × 24 px among them. |
| 3.1.1 Language of Page | A | pass | `lang="en"` on the page. |
| 3.1.2 Language of Parts | AA | pass | All the text is English. |
| 3.2.1 On Focus | A | pass | A focused control opens nothing but its tooltip; a focused view becomes the active one, whose section the properties show; earlier walks. |
| 3.2.2 On Input | A | pass | A value typed or chosen writes that value; a PDB ID typed waits for *Fetch*; earlier walks. |
| 3.2.3 Consistent Navigation | AA | pass | The route's buttons stand in one order on each step, and the menus, the suites and the status bar where they were whatever suite is open. |
| 3.2.4 Consistent Identification | AA | pass | *Export* has one icon and one place on every plot and table, and an empty state's button the name of the tool that it leads to; earlier walks. |
| 3.2.6 Consistent Help | A | pass | The *Help* menu, with *Guided route* in it, stands in one place whatever is open; WP8.17's walk. |
| 3.3.1 Error Identification | A | pass | A refusal stands at its field as an `alert` and names it by its label (VER-125 (a)); a refused file is named with its fault on the first study's panel. |
| 3.3.2 Labels or Instructions | A | pass | K1: axe-core found nothing in 454 runs. A unit stands beside its box, and a step of the route gives the range that holds. |
| 3.3.3 Error Suggestion | AA | pass | A refusal says what to write or where to go, "Set a bias that is not 0." or "Set Continuation: none, or remove Terms."; earlier walks. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | A write is one step that Ctrl+Z undoes, a model's or a study's deletion asks first, and the clean-up says that it cannot be undone; earlier walks. |
| 3.3.7 Redundant Entry | A | pass | The guided route asks for nothing twice: a box holds the model's value; WP8.17's walk. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: axe-core found nothing in 454 runs. A switch, a chip and a tool state whether they are pressed; earlier walks. |
| 4.1.3 Status Messages | AA | pass | A copy, a save, a step done and a view's readout are said in a `status` with the focus kept; earlier walks. |
