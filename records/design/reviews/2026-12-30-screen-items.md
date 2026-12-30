# The screen items: the author's verdicts

The screens that WP0.1201 changes, as 12 detail cards of the digest `screen-items` over the render of 30 December 2026
([the round](../screen-items/round-1/picks.json)), on a private page with the `verdicts` collection, at
`https://claude.ai/artifact/FVeMg7wroZc9Rxp4X4c8jP`.

**The verdicts.** Collected on 30 December 2026, round 1: 12 cards, all marked `keep`, with no note and no pin, so
nothing on the screens changes for them. A `keep` on a card that asks between two states keeps the one built: *Remove
layer* stays under the opened values (`layers`), the heads of *Numbers* stay *First* and *Second* (`numbers`), and no name
goes back (`names`).

| Card | Question | Stands for | Verdict | Direction | Pins | For the record | Disposition |
|---|---|---|---|---|---|---|---|
| `layers`, detail | Each layer is now one line, which opens in place. Can you see at a glance what is drawn, and find where to hide, change or remove a layer? | 1 | keep | — | — | D2; RUL-0.1201-2; REV-8.14-3; VER-142 (b), (j) | |
| `stacked`, detail | These four views stand two by two in a wide window. Here the window is 700 pixels wide, and they stand one under another. Is this what you want from a narrow or strongly zoomed window? | 1 | keep | — | — | D3; RUL-0.1201-3; REV-8.19-5; VER-142 (h) | |
| `drawer`, detail | The drawer now leaves the title bar and the suite bar in sight, and has a Close button. Is it clear how to open and close it? | 1 | keep | — | — | D16; REV-8.19-11; WB-73; VER-142 (i) | |
| `folded`, detail | In a window 700 pixels wide, picking an item folds the tree to its one line, Project, and brings the item's form up under it. Is that helpful, or do you lose your place? | 1 | keep | — | — | D16; REV-8.19-11; WB-104; VER-142 (i) | |
| `entry`, detail | Analysis now opens on a plot in place of an empty area. Is this the first thing you want to see? | 1 | keep | — | — | D6; REV-8.19-8; WB-113; VER-142 (k) | |
| `numbers`, detail | The numbers of two runs moved from sentences in the form to a table beside it. Is the difference easier to read, or should the heads First and Second name the runs, such as +50 mV and −50 mV? | 1 | keep | — | — | D7; WB-141, WB-143; VER-114 (k); VER-142 (d), (k) | |
| `casing`, detail | Each line over a map now has a pale edge on both sides, and the probe radius is dashed and the lumen radius dotted. Can you follow the outline and tell the two radii apart all along the map? | 1 | keep | — | — | D9; WB-24; VER-117 (i); VER-142 (e), (n) | |
| `charge-outline`, detail | The charge map now shows the pore's outline. Does it help you judge which charges lie at the surface, or is it in the way? | 1 | keep | — | — | D9; VER-142 (e) | |
| `term`, detail | The (i) beside a technical name now explains it, with a link to the guide. Is the explanation short and clear enough? | 1 | keep | — | — | D4; REV-8.26-2; WB-72, WB-119; VER-142 (c), (m) | |
| `prepare`, detail | Browsing, a file from your computer and a PDB ID now stand in one section, and a line over Fetch says which file a fetch replaces. Is it clear that these are three ways to the same thing? | 1 | keep | — | — | D12; REV-8.19-9; WB-103; VER-106 (b), (c); VER-116 (h) | |
| `swept`, detail | The list now takes the whole width, with its name, its (i) and its cross on the line above. Is it easier to read and to edit? | 1 | keep | — | — | D13; REV-8.19-10; WB-82; VER-142 (l) | |
| `names`, detail | Run remaining, at the top right, was Run all not run. Four more changed: Sweep type was Combine rows as, Builds was Stages it builds, Boundary ring was Boundary ring, of the interior's largest, and the commands Show panel, Hide panel, Hide project tree and Hide properties lost the word the. Would you change any of them back? | 1 | keep | — | — | D14, D15; WB-127; VER-121 (h), (m) | |

**The findings of the screen review and the critique without a fix.** Both ran over the same render before the digest.
Their other findings are fixed in the package (item 15 of
[the plan](../../plans/standalone/wp0.1201-screen-items.md)).

| Finding | Why it stands |
|---|---|
| The head of a pane cuts a long name | WB-103 keeps the head on one line, with the whole name in its title. |
| Study's *Differences* cuts a long key | WB-84 keeps a name on one line, with the whole name in its tooltip. |
| *First* and *Second* do not name the runs | The author kept them on the card `numbers`. |
| A long name, such as *Charged residues, spheres*, takes two lines in the layer list | The author kept the list on the card `layers`. |
| Outline's key wraps beside the map | VER-103 (ab) puts the key beside a map that its height limits. |
| The axes of a map lack the ticks of WB-161 | Phase 16 owns them (RUL-p1150-9, REV-p1142-1). |
| Prepare shows no trace of *PDB ID* while fetching is off | WB-109 offers it only once the setting is on. |
| A table's title stands 8 px in from the view's edge | It stands over the first column's words, as WB-86 allows. |
| A time is smaller in the deep rows of a narrow tree, and an empty *Label* has its line at the left of a wide form | Both are as designed (`web/src/frame/frame.css`). |
| A table's last column is cut through its numbers | It is older than the package and open as REV-0.1201-3. |
| A probe's words are crossed by a map's contours | It is older than the package and open as REV-0.1201-4. |
