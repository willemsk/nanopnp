# Continuum in the rebuilt workbench: the author's verdicts

WP8.07's Continuum, the second suite moved to the rebuilt workbench, shown on the charged tube in each state of
`continuum.states.json`: 22 shots, light and dark, of which the 11 dark are unjudged, published as 14 cards (two
feel, twelve detail, five with today's screen beside them; [the round](../continuum/round-1/picks.json)), one private
page with the `verdicts` collection, at `https://claude.ai/artifact/Wq1xGJEjzVk82bSz8VbYVq`.

**The verdicts.** Collected on 10 December 2026, round 1: 14 cards standing for the 11 light shots, all marked. Seven
are `keep` with no note and no pin (`tool-rows`, `grip`, `preview`, `mesh-parts`, `mesh-map`, `part-picked`,
`exposed`); seven are `change`, six of them with a note, and one card carries one pin. No card is `drop`. The notes
ask for five things: a changed value's mark in line with its box; Mesh's part tables folded; a crowded name on the
map moved off with a line to its place; a thing said once, not three times, at the form's head and under each held
field; and a colour scale whose range the user sets, in the plotting system itself. One note asks to discuss the
wording of a build a check stops.

**What the notes ask, answered.** *The changes value symbol seems not properly aligned with the box?* It was: the
mark stood at the top of a label of two lines, above the box's line. *Should a name that does not fit its domain be
left out?* No: the author's offset name with a thin line is built, so each name stays. *Should the scale span the
mesh's own range?* Not in this package: a range of the user's for every colour scale is a design wish,
[REV-8.07-1](../../project/review/REV-8.07-1.md), for WP8.16. *How should a blocked build be worded?* Put to the
author with three alternatives, as the note asks, who chose a plain title and remedy written by the workbench
(`blocked`; RUL-8.07-3, WB-89).

**What is fixed, and what waits.** Each fault of the move is fixed in the package, item 11, and shot again at 1440
by 900 and at 2560 by 1440 on the charged tube (`render_workbench.py --kit`, seven states, K1 0 of 14 runs failing)
before the commit. Four notes state a rule beyond the screen they mark: a held reason is said once a form; a long
table of a form folds; a name on a map that would overlap another moves off with a line to its place; and every
colour scale takes a range of the user's. The first three are built here for every form and map, the fourth waits
for WP8.16 (REV-8.07-1); the chore after WP8.07's merge folds the four into the design document and the GUI
reviewer's checklist (RUL-p801-5). Two faults seen while choosing the cards are fixed with them: Mesh's key now
names the materials in the domains' order, Protein, Membrane, Electrolyte, as Region's does (D10); and a choice with
no value reads *Choose one*, not the library's "Select an item", as Expose did.

| Card | Question | Stands for | Verdict | Direction | Pins | For the record | Disposition |
|---|---|---|---|---|---|---|---|
| `continuum`, feel | The tree with Continuum's tools, Region's form and its map: does the layout read well? | 2 | change | — | ① (430, 519): "The changes value symbol seems not properly aligned with the box?" | D1, D3, D4, D6; the Phase 8 plan's criterion 3. | ① Fixed: where a label stands beside its box, its changed mark stands at the label column's end, centred on the box's line (`.np-FieldHead > .np-Label`, `web/src/frame/frame.css`), for every form |
| `continuum-2560`, feel | At 2560 by 1440, does Mesh use the room well? | 1 | change | "Make the Domains, Boundaries, ... foldable so the layout becomes a bit more scalable." | — | D12; the plan's one state at 2560; REV-245's equal scale. | Fixed: a form's table may fold (`Table.folds`, the interface's version 0, added), its title a button with the tree's chevron and its rows' count while folded; Mesh's *Domains*, *Boundaries*, *Global* and its quality bands fold. A link to a field in a folded table unfolds it (`app:show-field`). Each opens unfolded; whether a long table should open folded is the chore's to rule with the rest |
| `tool-rows`, detail | Each tool's row now says whether its part is built, not built or blocked, by a mark at its end: is that clear? | 1 | keep | — | — | D1; REV-245's progress; WB-23, WB-40. | — |
| `grip`, detail | The reservoir's edge is chosen by the keys, ringed, its value beside it and its keys under the map: is it clear what moves and how? | 1 | keep | — | — | D3, D4; RUL-8.07-1; WB-87; QR-16's NOTE; REV-245's canvas labels. | — |
| `domain-names`, detail | Zoomed out, the names Protein and Membrane overlap: should a name that does not fit its domain be left out? | 1 | change | "Maybe we need a better way to do this. How about offset annotations with a thin line to connect to the relevant domain?" | — | The criteria walk's 1.4.1 and 1.4.10; REV-245's colour. | Fixed as the note asks, for every name on the (r, z) map: a name that would overlap one placed before it, or run past the plot, moves to the nearest free place above or below, up to four of its heights, with a thin line in the plot's ink from a dot at its place (`Furniture.spread`, `web/plugins/views/map/furniture.ts`). Shot again on `region-grip`: *Membrane* stands under *Protein*, joined to its place, where they overlapped |
| `preview`, detail | After a typed value, the region is plain lines with a note in the key until it is built: is it clear that it needs building? | 1 | keep | — | — | D5; WB-87. | — |
| `blocked`, detail | A build stopped by a check says why here: are these words clear enough to act on? | 1 | change | "The wording reads strange again... Just state it plain words. Let's discuss a few alternatives when you read this." | — | D1; WB-81. | Put to the author with three wordings, as the note asks: a plain title and remedy written by the workbench (the recommendation), the library's own messages rewritten, or a plain title now and the message's words in WP8.16. The author chose the first: "The workbench words each check of the region and the mesh itself: what is wrong, the numbers rounded, and what to change, with a link to the field. The library's full message stays one click away." (RUL-8.07-3, WB-89). Built: each check of stage 5 and 6 has its title, its sentence of what is wrong with the measured numbers the gate errors now carry, its remedy and its link (`gui/web/checks.py`); the library's message is folded under *Details*. Shot again on `region-blocked`: *The pore reaches outside the reservoir*, "A point of the pore is 6.708 nm from the reservoir's centre. The reservoir radius is 6 nm. Make the reservoir radius larger than 6.708 nm.", the link *Reservoir radius* beside *Dismiss* |
| `built-over`, detail | Where the model draws its own pore, the head says so in three places: should it say it once? | 1 | change | "Once is enough." | — | D10; REV-245's layout. | Fixed: the note that repeated what the model is built over is gone; *Built over* says it once, as its held reason where the model draws its own pore. The `exposed` card's `keep` stands, as its form loses the same note |
| `mesh-parts`, detail | Each part has its size box in its row, the size used under its name: is the table easy to read? | 1 | keep | — | — | D7; RUL-8.07-2; WB-88. | — |
| `mesh-map`, detail | The mesh with each material named inside it: does it read well? | 1 | keep | — | — | D8; REV-245's colour; the criteria walk's 1.4.1. | — |
| `part-picked`, detail | The wall picked in the parts table is drawn on the mesh in the accent: is it easy to see? | 1 | keep | — | — | D7, D8; the criteria walk's 4.1.3. | — |
| `sicn`, detail | Coloured by SICN, this good mesh is all one pale colour: should the scale span the mesh's own range rather than 0 to 1? | 1 | change | "You should be able to adjust the range as is desired. That should be inherent to the plotting system though." | — | D8. | A design wish, [REV-8.07-1](../../project/review/REV-8.07-1.md), for WP8.16: a range of the user's for every colour scale, the map's and the plots'. SICN and gamma keep 0 to 1 until then |
| `exposed`, detail | This tool builds nothing, yet opens with Built over and the pore's note: should it show only its values? | 1 | keep | — | — | D9, D10; RUL-8.06-2, RUL-8.06-3; REV-262. | — |
| `refused`, detail | The same sentence stands under each field: should the form say it once, at its head? | 1 | change | "Yes, once" | — | D1; WB-81. | Fixed, for every form: a held reason is said once, at the first field or action it holds (`FormView`, `web/src/frame/Form.tsx`); a later one keeps it for a screen reader alone. *Build region*, held while the file does not load, gives the fields' reason. The form now says "The model's file does not load" once, under *Built over* |
