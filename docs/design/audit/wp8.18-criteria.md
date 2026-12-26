# The criteria's walk: WCAG 2.2 A and AA over the composer

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.18 changes in the workbench (K4; QR-16; the Phase 8
plan's criterion 4; the plan's item 14): *Equations* as RUL-8.18-5 and RUL-8.18-6 have it, with one card for each
equation, the chips of its terms and of its switches, the column *Terms you can add*, the form's box that says which
terms differ, and the sentence that names the forces of the momentum. 41 pass, none fails, and 14 are not applicable, so
K4 is met: A 22 pass and 9 not applicable; AA 19 pass and 5 not applicable.
Physics was walked by WP8.06 and WP8.27 ([its walk](wp8.27-criteria.md)), and every screen by WP8.16; a row here judges
what WP8.18 changes, and says where it rests on theirs.

The walk found four faults, fixed with it, each held by a component test (VER-129 (f)) except the third:

- In a narrow view the column stands above the equations, and its row shrank below its content. With the flow off at
  1024 × 900 it had 349 px for 718 px of terms, and the first equations were drawn over them (1.4.10).
- The tooltip always opened below its button, so that a chip at the window's foot at 320 × 256 showed it wholly below
  the window (1.4.13). It opens above where the window ends first.
- A focused chip's ring was cut by 1 px at the window's edge at 320 × 256 (2.4.7). A chip keeps 6 px about it.
- In a narrow view a press on *Flow* adds terms to the column above, which moved the pressed chip out of the window
  (2.4.11). The chip keeps its place.

Two looks fail no criterion. One is a card of the closing digest: the refusal beside the ladder ends "or remove Terms",
while the button that does so reads *Use every term of pnp-ns*; the author kept it
([the record](../reviews/2026-12-26-composer-2.md)). No picture shows the other, which is
[REV-8.18-2](../../project/review/REV-8.18-2.md): the hidden status of the form's pane, which every suite shares, still
holds "Study blocked" after the block is gone, while the line *Queue* says "0 problems".

After the walk, part 2's review added a *Remove* button on a listed term that the model can never solve, a note in the
form where the shown study sets its own terms, and a view without the column where a scene composes no model. No state
of the kit shows any of them, so K4 judges them by reading. The note and the absent column pass. The button's name,
"Remove X from the model's list", begins with its visible word (2.5.3). The focus after its press fell to the page,
because the term's row then has no button (2.4.3); it is fixed, and stands on the row, which is ringed and described by
the term's reason. Component tests of VER-129 (f), one of them for that focus, and
`tests/tier1/gui/test_gui_physics_side.py` hold the three.

The walk drove the workbench with Playwright and Chromium 159.0.8154.112 on SwiftShader, on a `charged-tube` server with
the package of the state `composer-added`, at 1440 × 900, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 × 1024 at
400 %), and again under the criterion's text spacing. At each size it took Advection out and back, turned Flow off,
followed *Go to Flow* and turned it on again, by keys alone, reading the focus, every `status`, the tooltip's box and
each box cut or past the window's edge. The kit's numbers are in [`wp8.18.json`](wp8.18.json). No person with a screen
reader has tried these screens.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no violation. Each equation carries its MathML; a chip's tick, lock, plus and arrow stand beside its words, and its name says the state. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | Each card is headed by its equation's name, its chips are a `toolbar` named "Terms of Momentum", and the terms to add are lists, each under its package's heading, in a region named "Terms you can add". |
| 1.3.2 Meaningful Sequence | A | pass | The column reads before the equations, as it stands; a card reads its title, equation, chips, definitions, then its notes. |
| 1.3.3 Sensory Characteristics | A | pass | The words name terms and controls by name: "Advection is left out.", "Go to Flow". |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the column moves above the equations in a narrow view. |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A term in force has a tick, one locked a lock, one out a dashed edge and a plus; a switch says "on" or "off"; a changed one has its mark; *Unverified* is a word. |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in either theme and density, the locked chips' and the notes' among them. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide, no box cut. |
| 1.4.5 Images of Text | AA | pass | The equations are text set by KaTeX. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide. An equation wider than its card scrolls in it, which the criterion allows for what needs two dimensions. The column stands whole above the equations since its fix. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no chip's edge or focus ring under 3:1. A locked chip has no edge, since it cannot be pressed, and a lock in the text's colour. |
| 1.4.12 Text Spacing | AA | pass | Walk at the three sizes with the criterion's spacing: the chips wrap, and nothing is cut. |
| 1.4.13 Content on Hover or Focus | AA | pass | A chip's tooltip hides on Escape, stays while the pointer is on it, and stands within the window at the three sizes since its fix. |
| 2.1.1 Keyboard | A | pass | K3: Advection out by Enter on its chip and back by *Add*, Flow off and reset, and the form's button that puts every term back, in both themes. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions both ways. |
| 2.1.4 Character Key Shortcuts | A | not applicable | The arrow keys, Home and End are no character keys, and act only within a row of chips. |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit. |
| 2.2.2 Pause, Stop, Hide | A | not applicable | Nothing moves by itself. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes; a press draws the equations once. |
| 2.4.1 Bypass Blocks | A | pass | The chips of one equation are one stop of the Tab key, and each column is a region. |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | Walk: the focus follows the term pressed, from its chip to "Add Advection" and back; *Go to Flow* leads to Flow's chip; the form's button, which leaves with its box, gives it to *Model*. |
| 2.4.4 Link Purpose (In Context) | A | pass | "Go to Flow, for Advection" names the control and the term. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | "Momentum", "Terms you can add" and "1 term differs from pnp-ns" say what they hold. |
| 2.4.7 Focus Visible | AA | pass | K3: every focus ringed, the chips' and *Add*'s among them. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: every focus topmost. Walk: the pressed chip is in the window after each press at the three sizes, since its fix. |
| 2.5.1 Pointer Gestures | A | pass | Nothing is dragged; each press is a click. |
| 2.5.2 Pointer Cancellation | A | pass | A chip acts on the pointer's release. |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes; a chip's name begins with the words that it shows. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | Nothing is dragged. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All the new text is English. |
| 3.2.1 On Focus | A | pass | The focus on a chip marks its term's place in the equation and moves nothing. |
| 3.2.2 On Input | A | pass | A press writes what the chip's description says; the view keeps its place. |
| 3.2.3 Consistent Navigation | AA | pass | The equations stand in one order, and an essential one keeps its card while it is not solved. |
| 3.2.4 Consistent Identification | AA | pass | A switch at its equation has the name, the mark and the reset that a form's field has. |
| 3.2.6 Consistent Help | A | pass | The *Help* menu stands as before (WP8.04's row); each switch keeps the help that its field had. |
| 3.3.1 Error Identification | A | pass | A model that its study's steps cannot solve is refused at the head of the form, "Study blocked", and at the switch concerned, in words. |
| 3.3.2 Labels or Instructions | A | pass | Each chip's description says what a press does, "Press to leave the term out."; each term to add says where it goes. |
| 3.3.3 Error Suggestion | AA | pass | "Set Continuation: none, or remove Terms.", with *Go to Continuation* under it (a look, above). |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | A press is one step of Undo, *Add* or a second press takes it back, and the form's button puts every term back. |
| 3.3.7 Redundant Entry | A | not applicable | Nothing is typed. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation. A chip is a button whose name says its term and state, pressed or not; a locked one is disabled and described by its reason. |
| 4.1.3 Status Messages | AA | pass | Walk: a locked chip pressed says its reason in the view's `status`, "Poisson: It is the main part of its equation, which cannot be solved without it.", and a refusal is said in a `status`, the focus unmoved. |
