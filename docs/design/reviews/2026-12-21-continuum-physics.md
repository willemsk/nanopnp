# Continuum and Physics, a second pass: the author's verdicts, round 1

WP8.27's Continuum and Physics, the render of `continuum.states.json`'s `mesh-quality`, `region-places`, `mesh-part`
and `region-domain` and `physics.states.json`'s `electrolyte`, `electrolyte-own`, `electrolyte-folded`,
`conditions-solid`, `names` and `exposed` (20 shots, of which the dark ones and `frame-exposed-light` are unjudged;
[the round](../continuum-physics/round-1/picks.json)), published as 15 cards as round 1 of the digest
`continuum-physics`, on a private page with the `verdicts` collection, at
`https://claude.ai/artifact/WvJ5NJP1PwwdKgFhrhMHxS`.

**The verdicts.** Collected on 21 December 2026, round 1: 15 cards (three feel and twelve detail) standing for nine
light shots, all marked. Nine are `keep`. Of the six cards that offered their own verdicts, `centre-grip` is `move it
clear`, `edges-switch` `drop the name`, `set-text` `widen it`, `label-cut` `wrap or make room`, and `worst-zoom` and
`set-name-cut` `leave it`. One card carries a note; none carries a pin.

**What the marks ask.** Three mends are made as marked. The chosen grip's text stands past its segment's end, clear
of the membrane's faces; Mesh's *Edges* switch stands without its group's name; and a parameter set's text stands under
its label across the form's width. `label-cut`'s note asks whether the boxes could move further right and how other
programs solve this consistently. Its answer is in the table below. The way to make room in every form was put to the
author, because each way changes every form or the frame's default widths. Asked "How should the workbench's forms
make room for a label longer than its column? (WB-120, WB-103; REV-8.26-3)", and offered the label column as wide as
the longest label, each label above its box when the panel is narrow (*the recommendation*), and a split the user
drags, the author chose "Labels above their boxes (Recommended)". It is built: a form one of whose labels beside its
box would run past its column stands every label above its box, as a pane narrower than 220 px already does. Variable
names' units, which the same card stands for, now stand under each field beside its library name, so the table's edge
cuts none.

**What is fixed.** `mesh-quality` and `region-places` were shot again (`render_workbench.py --kit … --states
continuum.states.json --only k1`), as were `electrolyte-own`, `names` and `electrolyte-folded`
(`physics.states.json`): K1 0 of 10 runs failing, no page error. The light shots were inspected by eye. *Membrane
centre at z = 0 nm: centre 0 nm* stands right of the reservoir's edge on the grip's line. *Edges* stands alone on
Mesh's strip. The set's text box is 206 px wide, up from 132. *c_Na, mol/m³* stands under *Concentration of Na+*, and
each name box ends inside the table.

After the author's answer, `electrolyte`, `electrolyte-folded`, `electrolyte-own`, `names`, `equations` and
`conditions` (`physics.states.json`), `region`, `region-places` and `mesh` (`continuum.states.json`) and Molecular's
`view` and `prepare` were shot again (`--only k1,cut`): K1 0 of 22 runs failing, `cut` 0 of 44, no page error. By eye,
Electrolyte's *Concentration*, *Trans concentration* and *Temperature* stand whole above their boxes, as do Region's
*Membrane thickness* and View's *Background*; Variable names' form, whose labels fit, keeps them beside its boxes.

**Rules beyond the screen.** The answer states a rule for every form: where one label would run past its column, the
form's labels all stand above their boxes. The frame's forms hold it here (`useLabelsAbove` in
`web/src/frame/Form.tsx`). The follow-up chore is [REV-8.26-3](../../project/review/REV-8.26-3.md)'s, now reworded:
after the merge it folds the rule into `docs/design/workbench.md` beside WB-120, amending WB-79's labels beside their
controls, and into the GUI reviewer's checklist,
and extends the kit's `cut` mark to a label wider than its column (RUL-p801-5).

| Card | Question | Stands for | Verdict | Direction | Pins | For the record | Disposition |
|---|---|---|---|---|---|---|---|
| `mesh`, feel | With Mesh quality under the map and the ten worst elements listed in the form, does Mesh read well? | 1 | keep | — | — | D2, D3; ledger 4.3-1; criteria 8 and 18. |  |
| `electrolyte-own`, feel | With a cloned parameter set chosen and its text open in the form, does Electrolyte read well? | 1 | keep | — | — | D6, D7, D9; RUL-8.27-2; WB-130; ledger 4.4-2, 4.4-3. |  |
| `electrolyte-folded`, feel | Under pnp-ns, the corrections fold away under one sentence and the chart's curves fade: is it clear that they do not apply? | 2 | keep | — | — | D8, D9; RUL-8.27-3; WB-131; ledger 2-4, 4.4-3, 4.4-4. |  |
| `quality-bars`, detail | SICN and gamma are drawn together whatever the map's colouring, each bar with a dot to pick its elements: is that clear? | 1 | keep | — | — | D2; ledger 4.3-1. |  |
| `worst-zoom`, detail | Zoom to Worst element 1 puts the element near the map's left edge, with empty room to its right: should it sit in the middle? | 1 | leave it | — | — | D3; a defect seen while picking this round. | Left as it stands |
| `edges-switch`, detail | The switch reads Edges beside its group's name, also Edges: should the group's name go? | 1 | drop the name | — | — | D3; the measures' looks (wp8.27.json). | Dropped in the views' strip (`web/plugins/views/chrome.ts`): a chooser of one switch with the chooser's own label shows the switch alone, and the group keeps its name for a screen reader. The plugins guide says so. Shot again |
| `centre-grip`, detail | The chosen grip's text is drawn over the membrane's upper face: should it move clear of the line? | 1 | move it clear | — | — | D4; WB-87; ledger 4.3-5; the measures' looks (wp8.27.json). | Moved (`web/plugins/views/map/furniture.ts`): a chosen grip's text stands past its segment's end with the more room, on the segment's line for a grip along z and beyond its end for one along r, so it crosses neither the segment nor a face beside it; where neither end leaves room, it stands beside the grip as before. Region's row in the design document says so. Shot again |
| `domain-values`, detail | With the membrane picked, its values stand first under its name and the rest under Other values: is that clear? | 1 | keep | — | — | D4; ledger 4.3-5. |  |
| `mesh-parts`, detail | The part sizes are now one table with one header, Domains, Boundaries and Global its folding groups: does it read well? | 1 | keep | — | — | D5; ledger 4.3-6. |  |
| `set-name-cut`, detail | The chooser cuts the copy's name, willems2020_nacl-copy, to willems2: should the name show whole? | 1 | leave it | — | — | D6; ledger 4.4-2; the measures' looks (wp8.27.json). | Left as it stands |
| `set-text`, detail | The set's text stands in a box 132 pixels wide and 24 rows tall at the form's usual width: is it wide enough to edit? | 1 | widen it | — | — | D7; RUL-8.27-2; WB-130; the measures' looks (wp8.27.json). | Widened (`web/src/frame/frame.css`): a code box stands under its label across the form's width, 206 px at the form's usual width, and wider as the pane is dragged wider. WB-130 says so. Shot again |
| `wall-factor`, detail | The lower graph now draws each correction's wall factor alone against the distance from the wall: does it read well? | 1 | keep | — | — | D10; ledger 4.4-5; criterion 18. |  |
| `conditions-pick`, detail | Picking the protein on the map opens its permittivity in the form, its row marked: is it clear what the pick chose? | 1 | keep | — | — | D11; WB-42; ledger 4.4-6. |  |
| `names-unit`, detail | The table now gives each field's unit and names a vector's two parts: does it read well? | 1 | keep | — | — | D12; ledger 4.4-7. |  |
| `label-cut`, detail | Concentration, Trans concentration and Temperature are cut short by their boxes: should the labels wrap or the boxes give way? | 1 | wrap or make room | "Can the boxes not move further to the right? How do other programs solve this in a consistent manner?" | — | A defect seen while picking this round; the cut check measures values, not labels or units. | Variable names' units are fixed: each now stands under its field beside the library name (*c_Na, mol/m³*), not beside the box, so the table's edge cuts none (`suites/physics.py`). Shot again. The answer: the boxes can move right only if they narrow or the form widens. At the form's usual 232 px, the boxes' column keeps seven figures, a short unit and the reset's place (134 px, WB-120), which leaves a label 64 px; *Concentration* needs about 85. Desktop programs keep one rule for a whole form. Qt's form layout and ParaView size the label column to the longest label and give the boxes the rest; COMSOL's Settings window and Qt's "wrap rows" policy put each label above its box in a narrow panel; Visual Studio's and Qt Designer's property grids let the user drag the split. Asked, the author chose "Labels above their boxes (Recommended)": a form one of whose labels beside its box would run past its column stands every label above its box, measured each time the form's width or content changes (`useLabelsAbove`, `.np-Form[data-labels-above]`). Shot again; the three labels stand whole. The rule's chore is REV-8.26-3's (RUL-p801-5) |
