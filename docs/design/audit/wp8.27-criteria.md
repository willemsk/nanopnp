# The criteria's walk: WCAG 2.2 A and AA over Continuum's and Physics' second pass

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.27 changes in the workbench (K4; QR-16; the Phase 8
plan's criterion 4; the plan's item 10). On Continuum: *Mesh quality* opened under Mesh's map, its bars picking a band;
*Worst elements* and the map's *Zoom to* their places; the map's *Edges*; Region's *Membrane centre* grip, the grips'
texts, its *Zoom to* and a picked domain's own section; *Mesh parts* as one table of folding groups; the held `gmsh`
mesher and *Built over*'s words. On Physics: *Parameter set* chosen, added from the computer and cloned, the copy's
*Text* edited; the set's summary and the two presets; sections that fold where the model reads none of their values,
and the chart's series not applied, faded and named; the wall factor's graph; a click or Enter on Conditions' map
picking a solid and showing its field; *Variable names*' units; a range written with one end; and the equations'
*Unverified* mark. 38 pass, none fails and 17 are not applicable, so K4 is met: A 21 pass and 10 not applicable, no
fail; AA 17 pass and 7 not applicable, no fail. Continuum was walked by WP8.07, Physics by WP8.06, the shared views
by WP8.21 ([its walk](wp8.21-criteria.md)) and undo by WP8.22 ([its walk](wp8.22-criteria.md)); a row here judges
what WP8.27 changes, and says where it rests on theirs.

The walk found no fault in the workbench. Two faults in the measures' harness were fixed (`wp8.27.json`,
`faults_fixed`): the kit's writes named no browser tab, so a state's pick on Conditions landed where the page does not
read it, and Continuum's dock split an area that Mesh now splits itself. One state, `electrolyte-folded`, first
unfolded *Corrections* by a click, and the pointer resting on the header drew its hover fill at 1.07:1, which K2
measures as a fill; a hover fill identifies neither the control nor a state the user set (1.4.11), and the state
unfolds the section by Enter, as a keyboard user does.

Four looks fail no criterion and go to the digest: *Edges* read twice on Mesh's map, the group's name and its toggle's;
a long set's name cut by an ellipsis in *Parameter set*'s chooser, whole in its list; the copy's *Text* box 132 px
wide and 24 rows tall in the form's default width; and the centre grip's text drawn over the cis face's line at
*Whole region*.

The walk read the measures of the runs on `0602029` with this item's states ([`wp8.27.json`](wp8.27.json)): K1,
axe-core, 0 of 54 runs failing over Continuum's 13 states and Physics' 14 in both themes, the five new among them; K2,
0 of 108; `cut`, 0 of 108; K3, 17 of 17 key actions in each theme on Continuum and 20 of 20 on Physics, the six regions
reached both ways with every focus ringed and topmost; K11 met in both files. The walk drove the workbench with
Playwright 1.65.2 (Python) and Chromium 158.0.8127.88 on SwiftShader, on a `charged-tube` server of the states files,
at 1440 × 900, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 × 1024 at 400 %), in the light theme, the dark one
read from K1 to K3 and the shots, and under the criterion's text spacing, reading every `status` and `aria-live`
region after each action. No person with a screen reader has tried these tools.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no `button-name`, `svg-img-alt` or `role-img-alt` violation in 54 runs. Walk: the quality plot is an `application` named "The elements counted by SICN and by gamma, in bars of 0.1", described by its list of picks; each curve of the wall factor's graph is named in its key. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1, 0 of 54 runs failing. Walk: *Mesh parts* is one table whose groups *Domains*, *Boundaries* and *Global* are buttons stating `aria-expanded`; a folding section's title is a button stating `aria-expanded`, its note read while folded; *Variable names* is a table captioned "Variable names" with the headers Name, Library name, Field and Unit; *Text* is labelled "Text" and described by its help. |
| 1.3.2 Meaningful Sequence | A | pass | Mesh's form reads its colouring, the bands, then *Worst elements* in rank; Electrolyte's *Parameter set*, *Add a parameter set*, *Clone*, then *Electrolyte*, the summary and the corrections. |
| 1.3.3 Sensory Characteristics | A | pass | The words name parts by name: "pnp-ns reads none of these values. Choose another model in Equations.", "Zoomed to Worst element 1: 1020.", "Protein, picked: Enter unpicks it, Escape leaves." |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the frame stacks at 720 and 320 px wide (WB-73). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A correction not applied is faded and named "<property>, not applied" in the chart's key (`electrolyte`, `electrolyte-folded`); a picked worst element or band is marked `aria-pressed` beside its row's tint, and the map's readout and outline say it; a picked solid's row is marked `data-pressed`, its field takes the focus and the readout says "Protein, picked". |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 108 runs over the 27 states, both themes and densities; the plots' axis and key texts are K2's `unmeasured` SVG text, drawn in the theme's text colour as WP8.21 walked them. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide on Mesh and Electrolyte, no box of either form cut. |
| 1.4.5 Images of Text | AA | pass | The marks and the keys are text; *Unverified* is text beside the block's title. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide on Mesh and Electrolyte. A set's name cut by an ellipsis in *Parameter set*'s chooser, as at 1440 px, stays whole in its list (a look, above). |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control edge, focus ring or selected marker under 3:1 in 108 runs. A folding header's hover fill, 1.07:1, marks neither the control nor a state the user set (above). |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing on Mesh and Electrolyte: no form box, row or note cut; the breadcrumb's model name and the chooser's set name end in an ellipsis as without the spacing, each whole in its own list. |
| 1.4.13 Content on Hover or Focus | AA | pass | Nothing new shows on hover or focus; a strip tool's tooltip is WP8.26's row. |
| 2.1.1 Keyboard | A | pass | K3: 17 of 17 and 20 of 20 actions in each theme, `band` (the SICN row by Enter) and `part` (the parts table's row) among them. Walk: a worst row outlined by Enter, the focus kept and the row pressed; *Zoom to* by an arrow said "Zoomed to Worst element 1: 1020."; the quality plot's last SICN bar by ArrowDown, End and Enter (VER-118 (n)); the centre grip by `]` three times; *Clone* by Enter; a folded section by Enter on its title; the protein by `[` three times and Enter. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions both ways in both files; the maps and the plot keep their own keys and leave Tab to the page; the *Text* box leaves on Tab. |
| 2.1.4 Character Key Shortcuts | A | pass | `[`, `]` and Enter act only while the map holds the focus, as `aria-keyshortcuts` names them (`plugins/views/map/view.ts:128-138`). |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit. |
| 2.2.2 Pause, Stop, Hide | A | not applicable | Nothing moves, blinks or updates by itself among the changes. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes; a pick redraws the map once. |
| 2.4.1 Bypass Blocks | A | pass | *Mesh parts* is one table, its groups folding; a folded section is one Tab stop; *Mesh quality* is a view in its own area (WP8.20's row). |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | K3: the regions reached in order both ways. Walk: after *Clone* by Enter the focus stays on *Clone*; after a worst row by Enter on the row; a pick on Conditions moves the focus to the field it shows, "Solid permittivities, protein", which the pick was made to reach (D11). |
| 2.4.4 Link Purpose (In Context) | A | not applicable | No new link. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | *Worst elements*, *Mesh parts*, *Parameter set*, *Add a parameter set* and *Text* say what they hold; a worst row is named "Element 1020", a band row "0.7 to 0.8"; *Zoom to*'s first entry is "Choose a place". |
| 2.4.7 Focus Visible | AA | pass | K3: each action's focus ringed, none unringed over the regions' walk; `electrolyte-folded`'s header ringed after Enter (K2's focus ring, 0 of 8 failing). |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: after each action and over the regions' walk the focus is topmost at its middle. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture: a bar, a row and a solid are each picked by a click. |
| 2.5.2 Pointer Cancellation | A | pass | A pick acts on the pointer's release (WP8.26's row, `plugins/views/map/gestures.ts`); a button on its release. |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes in 54 runs; each button's name is its text, "Clone", "All corrections", "Element 1020". |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | A grip dragged, the centre's among them, also moves by an arrow once chosen by `[` or `]` (VER-118 (n)); Zoom to needs no drag. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px in 108 runs; a quality bar's marker falls under the equivalent's exception, its band row choosing it as a click does. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All the new text is English; a set's YAML in *Text* is code, as its fixed-width font shows. |
| 3.2.1 On Focus | A | pass | A row's, a header's or a box's focus changes nothing; *Text* is saved on leaving, which the help says. |
| 3.2.2 On Input | A | pass | A chosen place moves the camera alone and says so; *Text* is written when left, not as it is typed; a set chosen moves with it the corrections that name the earlier set (D6), in the one step that choosing makes. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it *Zoom to* and its prompt are Meso's; a fold is the same button in every section. |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | A text that is not a correction file is refused at its box: its description gains "inputs/willems2020_nacl-copy.yaml: The text is not YAML at line 1.", the text typed stays, and the file is left (VER-118 (g)). |
| 3.3.2 Labels or Instructions | A | pass | *Text*'s help says "Leaving the box saves the text. A text the reader refuses is not saved."; a held preset is described by its reason; the map's readout says what Enter and Escape do. |
| 3.3.3 Error Suggestion | AA | pass | The refusal names the file and the line; Escape puts the saved text back (walk). |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | Reversible: a set's text saved, a preset and a set chosen are each one step of the history, undone by Ctrl+Z; a clone stays through its undo (VER-111 (a)); a refused text leaves the file. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation in 54 runs; K11 met. Walk: a worst or band row states `aria-pressed`; a folding title `aria-expanded`; *All corrections* and *No corrections* held under `pnp-ns` are disabled and described by their reason; *Edges* states `aria-pressed`; the *Unverified* mark is named in its block's accessible name (VER-118 (p)). |
| 4.1.3 Status Messages | AA | pass | Each answer is said in a polite `status` without moving the focus: "Zoomed to Worst element 1: 1020.", "Membrane centre at z = 0 nm: centre 0 nm: arrows or a click move it along z, Escape leaves.", "Protein, picked: Enter unpicks it, Escape leaves." |
