# The criteria's walk: WCAG 2.2 A and AA over Meso's outline editor and charge probe

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.26 changes in the workbench (K4; QR-16; the Phase 8
plan's criterion 4; the plan's item 12): Outline's vertex tools as icons on the map's strip, each named and held with
its reason (*Insert vertex*, *Delete vertex*, *Select all*, *Smooth*, *Snap to isolevel*, *Align r*, *Align z*,
*Paste vertices*, *Undo*, *Redo*); a selection of vertices made by a click, Shift and a click, Shift and a drag, and
Shift+`[` and Shift+`]`, drawn half filled and edged wider; *Zoom to* and its places; the vertex marks sized to the
loop; the isolevel's line in its own colour, named in the map's key; the *Vertices* table beside *Residues*, its
cells typed and its rows pasted; Charge map's probe, its density on the map and in the readout, *Residues at the
probe* and *Clear probe*; and the deployed charge's drawing, its steps said and *Cancel drawing*. 39 pass, none
fails and 16 are not applicable, so K4 is met: A 22 pass and 9 not applicable, no fail; AA 17 pass and 7 not
applicable, no fail. Meso was walked by WP8.09 ([its walk](wp8.09-criteria.md)), the shared views by WP8.21 ([its
walk](wp8.21-criteria.md)) and undo by WP8.22 ([its walk](wp8.22-criteria.md)); a row here judges what WP8.26
changes, and says where it rests on theirs.

The walk found two faults a small edit fixes, each walked again after. 1.4.13: a strip's tooltip shown by the
pointer's rest hid on Escape only while its own button held the focus, so with the focus in the edit's name it stayed
over the map; Escape anywhere now hides it, and still reaches the focused element (`plugins/views/chrome.ts:49-60`;
`test_ver117_k_a_tools_tooltip_the_pointer_shows_hides_on_escape_with_the_focus_elsewhere`). 1.4.12: under the
criterion's spacing a *Vertices* z box, 7 em wide, cut the last figure of "-7.445683" by 3 px; a number box is ten
characters wide with the spacing's letters (`plugins/views/table/view.ts:84`), and none of the 312 is cut after.
Both are older than WP8.26 in their code, the tooltip WP8.21's and the box WP8.14's; WP8.26's tools and table showed
them. One test that flaked under four workers, VER-117 (k)'s Shift and a click, aimed its second press by the map as
it stood before the first, whose readout can wrap and move the plot; it aims each press after the one before settles.

Two looks fail no criterion and go to the digest: a probe's text, haloed, is crossed between its words by a
conservation check's line drawn at the same height; and at the model's own isolevel the isolevel's line lies under
the built outline, showing only where a typed level moves it.

The walk read the measures of the run on `e8eef5b` with this item's states ([`wp8.26.json`](wp8.26.json)): K1,
axe-core, 0 of 38 runs failing over Meso's 19 states in both themes, `outline-selected`, `outline-vertices` and
`charge-probed` among them; K2, 0 of 76; `cut`, 0 of 76; K3, 26 of 26 key actions in each theme once the states
file's two new actions were mended (below), the six regions reached both ways with every focus ringed and topmost;
K11 met. After the fixes, K1 and K2 over `outline-edit`, `outline-selected`, `outline-vertices` and `charge-probed`,
0 of 8 and 0 of 16 runs failing. The walk drove the workbench with Playwright 1.65.2 (Python) and Chromium
158.0.8127.88 on SwiftShader, on a `pore` server of `meso.states.json`, at 1440 × 900, 720 × 450 (1440 × 900 at
200 %) and 320 × 256 (1280 × 1024 at 400 %), in the light theme, the dark one read from K1 to K3 and the shots, and
under the criterion's text spacing, with every `status`, `log` and `aria-live` region read after each action. The
file:line evidence is this step's, under `web/` unless it names another root. No person with a screen reader has
tried the editor's tools.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no `button-name`, `svg-img-alt` or `role-img-alt` violation in 38 runs. Walk: each of the strip's ten tools is an icon named by its label, "Smooth", "Snap to isolevel", "Align r" (`aria-label`); the map is named "Map of Outline, pore". |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1, 0 of 38 runs failing. Walk: *Vertices* is a table captioned "Vertices, pore" with the headers Vertex, r (nm) and z (nm); each box is named by its column and row, "r (nm) of 1"; *Residues at the probe* is the caption while a probe stands; *Zoom to* is a `select` labelled by its text. |
| 1.3.2 Meaningful Sequence | A | pass | The strip reads the map's modes, then Outline's tools in their order, then the view's zoom, fit, link and picture; the table its rows in the loop's order. |
| 1.3.3 Sensory Characteristics | A | pass | The words name parts by name: "Choose a vertex on the map first.", "Select one run to paste over.", "Zoomed to Constriction." |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the frame stacks at 720 and 320 px wide (WB-73). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A selected vertex is half filled and edged 2.5 px, not 1.5, the chosen one filled whole (`plugins/views/map/map.css:337-345`), and its row in *Vertices* is marked by a bar; the isolevel's line is named "Isolevel 0.25" in the map's key; a probe's density is written as its text, "ρ = 1.309 e nm⁻³". |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 76 runs over the 19 states, both themes and densities; a probe's text is K2's `unmeasured` SVG text, haloed in the plot's colour as WP8.09 walked it. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide, the frame stacked, no text cut. |
| 1.4.5 Images of Text | AA | pass | The tools' icons are pictures with names, not text; the table's values, the probe's density and the key are text. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide; the map's strip wraps its icons in rows within its view, 134 px wide with nothing past it. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control edge, focus ring or selected marker under 3:1 in 76 runs; the isolevel's line is 5.9:1 on the plot in the light theme and 6.8:1 in the dark (`--canvas-plot-isolevel`). |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing: no *Vertices* box cut after the fix (above), and the readout wraps whole. |
| 1.4.13 Content on Hover or Focus | AA | pass | A tool's tooltip, shown after 300 ms on hover or at once on the keyboard's focus, stays while the pointer is on it and hides on Escape wherever the focus is after the fix (above); it adds nothing the tool's name and description do not hold. |
| 2.1.1 Keyboard | A | pass | K3: 26 of 26 actions in each theme, `extend-run` (`]`, Shift+`]`), `smooth` (the strip's tool by Enter), `probe-charge` (P, Shift and the arrows, Enter) and `clear-probe` among them. Walk: Shift+`]` twice selects vertices 0 to 2; an arrow steps all three; *Zoom to* by the arrows; a typed r in *Vertices*; Ctrl+V on the table. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions both ways; the map keeps its own keys and leaves Tab to the page. |
| 2.1.4 Character Key Shortcuts | A | pass | `[`, `]`, P, M, Insert and Delete act only while the map holds the focus, as `aria-keyshortcuts` names them (`plugins/views/map/view.ts:121`). |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit. |
| 2.2.2 Pause, Stop, Hide | A | pass | The deployed charge's drawing says each step, "step 2 of 4, placing the charge on the mesh", in the form's `status`, beside *Cancel drawing*, which ends it (VER-117 (o)). |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes; a write redraws the loop once. |
| 2.4.1 Bypass Blocks | A | pass | The strip is one `toolbar`, one Tab stop; *Vertices* one more tab in the dock's `tablist` (WP8.20's row). |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | K3: the regions reached in order both ways. Walk: after *Smooth* by Enter the focus stays on *Smooth*; after *Clear probe*, which leaves the form with the probe, it passes to *Unlink*, the next button. |
| 2.4.4 Link Purpose (In Context) | A | not applicable | No new link. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | The tools are labelled by their action; the table's headers carry their units; *Zoom to*'s first entry is "Choose a place"; the Residues caption says "at the probe". |
| 2.4.7 Focus Visible | AA | pass | K3: each action's focus ringed, none unringed over the regions' walk; a table box's ring is drawn outside its edge. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: after each action and over the regions' walk the focus is topmost at its middle; a tooltip is drawn under its tool, not over it. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture: the box is a drag between two points, and each tool a press. |
| 2.5.2 Pointer Cancellation | A | pass | A tool acts on the release; a press on a vertex, Shift and a press, and a box each act on the pointer's release, not its press (`plugins/views/map/gestures.ts:93-97`). |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes in 38 runs; each tool's name is its tooltip's first words. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | The box has a single-pointer path: a click and Shift and a click select the run between them (walk: 20, then 26, gave 20 to 26); a vertex moves by *Move* and a click (VER-117 (k)). |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px in 76 runs; each strip tool is 24 × 24; a vertex's square, 2 to 5 px, falls under the equivalent's exception, its row in *Vertices*, 24 px tall, choosing it as a click does. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All the new text is English. |
| 3.2.1 On Focus | A | pass | A tool's or a box's focus changes nothing; a tooltip shows on focus and moves nothing. |
| 3.2.2 On Input | A | pass | A typed r is written when it is entered, not as it is typed; choosing a place in *Zoom to* moves the camera alone and says "Zoomed to Constriction.", which the user asked for. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it *Undo* and *Redo* keep the Edit menu's names. |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | A box typed "abc" is marked `aria-invalid` and described by its refusal; a paste of "1 2 3 4" is refused in the view's `status`, "Refused: Line 2 reads “1 2 3 4”. Write r and z in nm, or the vertex's number, r and z."; a held tool says its reason, "Smooth: Choose a vertex on the map first." |
| 3.3.2 Labels or Instructions | A | pass | The map's readout says what the keys do, "arrows or a click move it, Escape leaves."; *Paste vertices* held says where to paste. |
| 3.3.3 Error Suggestion | AA | pass | Each refusal names its fix (above); Escape on a refused box puts its value back. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | Reversible: each tool is one step of the history, undone by Ctrl+Z (VER-117 (f); walk: *Smooth* undone gives the loop back exactly); a refused paste leaves the loop. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation in 38 runs; K11 met. Walk: a held tool is `aria-disabled` with its reason as its `aria-description`, and stays in the strip's focus order (`plugins/views/chrome.ts:269-280`); the map's modes state `aria-pressed`. |
| 4.1.3 Status Messages | AA | pass | Each answer is said in a polite `status` without moving the focus: "Probe placed at r = 3.73 nm, z = −0.35 nm: ρ = −3.338 e nm⁻³.", "Zoomed to Constriction.", "The pasted rows are placed.", the drawing's steps, and the molecule's "LEU 148 picked in 12 chains." |
