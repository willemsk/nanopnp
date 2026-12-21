I found 3 blocking and 13 minor findings across the five boards. In `index.json` every shot has an empty `contrast`, `nontext`, `unmeasured` and `console` list and no `cut` list, and its only `targets` entries are the inline links on B and D, which are excepted.

**Blocking**

1. **A and B draw different projects** (`a-study-tree-1440-light`, tree rows under 2wcd-ref, and its note "Shared by 3 studies… a change here reaches all three"). In A, *Charge map* is one tool under the shared continuum model. B's row "Charge on the mesh" has one charge map per study, and asp21n's is "2wcd-asp21n on 2wcd-ref". A hides that difference, and its note is untrue for the charge map. Change: make one data model for both boards, either a charge map per study under each study in A or a shared one in B.
2. **B overflows at 1280** (`b-project-map-1280-light`, map). The column heads wrap mid-name ("2wcd-low-/salt", "not/run", "5/runs"). "+ New stud" and the "drop here" column are cut at the right edge. The charge-map lines are cut to "2wcd-asp21n on 2w…", which loses the very name that tells the three maps apart, and there is no tooltip (no `title` in `b-project-map.html`; WB-84). Part of the cause applies to every board (finding 4). Change: keep the heads on one line, give truncated cells a tooltip, and fix the pane widths.
3. **D's table is cut at 1280** (`d-library-suite-1280-light`, Source column). "Copied from Shippe" runs past the edge with no ellipsis, and that column shows the board's main claim, where a model came from. Change: narrow the "What it is" column or truncate with an ellipsis and a tooltip.

**Minor**

4. **Pane widths differ from the built frame on all boards** (every 1280 shot). The `boxes` show the tree at 236 px and properties at 252 px, but WB-103 opens them at 188 px and 230 px at 1280. The view area is about 70 px narrower than built, which hurts B most.
5. **A carries an in-frame caption** (`a-…-1440-light`, view strip). The chip "Continuum · brought up by the tree" reads like a control. Move it to the caption.
6. **A shows less than its caption** (A tree). A carries the Library icon on the rail and links "3 models in no study → Library", so it quietly depends on D, which C and E do not. A also has no headings for each kind, so the + that WB-110 and WB-126 require for a new model is gone and nothing shows where a model is made.
7. **A's Sweep mark is unclear** (A tree, Sweep row). "bias, 4" is cryptic; B says "bias sweep, 4 points". The Sweep and Results rows also have no state mark.
8. **B's caption is wrong** (`b-…-1440-light`, caption). It says "The rail holds the library", but the rail's first icon is the map and the library sits in the tree pane.
9. **B's properties head and actions are unclear** (B properties).
   - The head "nacl-1m › in 2wcd-charged" breaks WB-103's `item › tool` head and contradicts the selected cell, which spans two studies.
   - Nothing explains how "Change for this study…" differs from "Clone for this study".
10. **C's select text is cut** (`c-…-1440-light` and `c-…-1280-light`, properties). "As in the settings" runs under the select's arrow.
11. **C is staged unevenly** (C).
    - The properties note explains the board's mechanism ("Selecting 2wcd-ref or nacl-1m… first tool"), which breaks WB-119. C only tells what A shows working.
    - The caption claims "models in no study fold under *Not in a study*", but only *One study* is drawn. Add the *All* state, or drop the claim.
12. **C's dash mark is unexplained** (C tree, Charge edit, View, Exposed values). The "–" mark is undefined here and in B's key.
13. **D's marks and badges are unclear** (`d-…-1440-light` and dark).
    - The "PNP-NS" badge overflows its box.
    - The "—" in Used by and State has no key, though B has one.
    - "Delete: 3 studies use it" chains a colon (WB-119 and WB-81). WB-110 instead refuses Delete with a message that names each study.
    - Used by "2wcd-asp21n" is a study with the same name as the model.
14. **D's names are long** (D tree, WB-127). "Newer at its source" should be *Updates*. "Shipped with nanopnp" should be *Shipped*, as B and E's left list already call it.
15. **E's note and marks** (`e-…-1440-light`, dialog).
    - The note is five sentences explaining the mechanism (WB-119); one line such as *Copied in; later changes are offered* is enough.
    - "copied in" sits on an item that has not yet been copied.
    - The capitals in "KCL-1M AGAINST NACL-0.15M" make the names read as KCl and NaCl.
    - The "Name in the project" box has no reset icon (WB-82).
16. **E's caption claims a control that is not visible** (E, model-slot area behind the dialog). It says every slot has *Change…*, but the only visible slot, Molecular, is a dropdown.

**Doubts**

- Numbers in A's mesh-parts table and E's comparison table use `--font-num`. WB-84 keeps that font only for identifiers the user types, but this may be the built frame's habit.
- "Not in a study" and "In a study" may be longer than WB-127 allows (*Unused* and *Used*).
- In WB-83, guide lines show in A and C. I could not make them out in B's library tree, D or E at this resolution, although `board.css` draws them for every node with a depth.

**Not checked**

- Tooltips, accessible names, hover and click behaviour.
- Whether an empty `contrast` list means the shot was measured and passed.
- I opened all five 1440 light shots, the 1280 light shots of B, C, D and E, A at 1280 dark, and D and E at 1440 dark. I did not open B's or C's dark shots, A at 1440 dark or 1280 light, or D's and E's 1280 dark shots.

Files are in /tmp/claude-0/s/118719984539/scratchpad/gui-render/library-b63595c/ and the board sources in /home/user/nanopnp/docs/design/concepts/library/.
