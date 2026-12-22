# The criteria's walk: WCAG 2.2 A and AA over the project tree, the map and the Library

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.32 changes in the workbench (K4; QR-16; the Phase 8
plan's criterion 4): the project tree by study with its foot, *Back*, the project map and Study setup's one column, the
Library suite with its table, matrix and forms, the *Change…* window, the shared model's note, the ladder's note and
the out-of-date marks. 38 pass, none fails once one fault was fixed, and 17 are not applicable, so K4 is met: A 21 pass
and 10 not applicable; AA 17 pass and 7 not applicable. The frame was walked by WP8.04 and WP8.20, the shared table by
WP8.21, and undo by WP8.22; a row here judges what WP8.32 changes, and says where it rests on theirs.

The walk found one fault, fixed with it: at 320 px wide the *Change…* window kept its three columns, so its title and
its models were read by scrolling both ways (1.4.10). The columns now stack below 640 px and the window scrolls one way.
The kit found three more, each fixed before the walk (`wp8.32.json`, `faults_fixed`).

The walk drove the workbench with Playwright and its Chromium on SwiftShader, on a server in the state `shared`, at
1440 × 900, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 × 1024 at 400 %), in the light theme, the dark one read
from K1 to K3, and under the criterion's text spacing, reading the focus and every `status` and `aria-live` region after
each action. The kit's numbers are in [`wp8.32.json`](wp8.32.json); K1, K2 and `cut` there read
all 18 of Molecular's states, after the review's fixes. No person with a screen reader has tried these tools.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no violation. A tree row's marks are read as words, ", used by 3 studies", ", changed"; the map's fork, link and state glyphs are hidden and their words stand in the button's name. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | The tree is a `treegrid` whose rows state level and expansion; a map button names its stage and its study, "Physics model of second: charged-tube, used by 3 studies"; the *Change…* window's models are a named radio group, its sources a group and its differences a region. |
| 1.3.2 Meaningful Sequence | A | pass | The map reads its columns' heads, then each stage across the studies; the window its sources, its models, then the differences. |
| 1.3.3 Sensory Characteristics | A | pass | The words name parts by name, "Pick a model to see what it would change." |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the frame stacks at 720 and 320 px wide (WB-73). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user. |
| 1.4.1 Use of Color | A | pass | A run out of date has its own glyph and its words; a cell a change reaches gains an outline; the picked source and model are pressed or checked beside their tint. |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in either theme and density. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450: the page 720 px wide on the tree, the map, the Library, the *Change…* window and the shared note; no text cut. |
| 1.4.5 Images of Text | AA | pass | Every mark is text or a glyph with its words. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide on each. The map and the Library's table and matrix scroll sideways in their own boxes, as two-dimensional content may; the *Change…* window stacks, after the fix above. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control's edge, focus ring or selected marker under 3:1, after the row menu's ground and the foot's edge were fixed. |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 with the criterion's spacing: the map's cells, the notes and the window grow. A model's name in the tree breaks onto a second line after a hyphen or an underscore, and ends in an ellipsis only where one part of it is wider than its row. That name, a model's name in a map cell, a map column's head and the breadcrumb end in an ellipsis sooner than without the spacing, each whole in its tooltip, its accessible name and a wider pane. |
| 1.4.13 Content on Hover or Focus | AA | pass | The map lights the same cells on focus as on hover and covers nothing; a tooltip is the frame's (WP8.20's row). |
| 2.1.1 Keyboard | A | pass | K3: every key action of the Library's, Study's and the frame's files in both themes, among them the tree, the map's cells by arrows, *Change…*, the matrix, fork, undo and *Back*. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions both ways; Escape closes the *Change…* window. |
| 2.1.4 Character Key Shortcuts | A | pass | `Alt+Left` and `Ctrl+Alt+0` hold modifiers; the tree's type-ahead acts only under its focus. |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit. |
| 2.2.2 Pause, Stop, Hide | A | not applicable | Nothing moves, blinks or updates by itself among the changes. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes. |
| 2.4.1 Bypass Blocks | A | pass | The tree and the map are each one Tab stop, moved in by arrows. |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | Walk: the *Change…* window opens on *Find a model* and Escape returns the focus to the button that opened it; the question of *Tidy unused* opens on *Cancel* and returns likewise; a fork moves the focus to the fork's heading. |
| 2.4.4 Link Purpose (In Context) | A | not applicable | No new link. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | "Physics model for second", "Differences from charged-tube", "Change the physics model of second…", "Clone second…" say what they hold or do. |
| 2.4.7 Focus Visible | AA | pass | K3: every focus ringed. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: the focus topmost after each action. The tree's rows scroll above its foot, never under it. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture. |
| 2.5.2 Pointer Cancellation | A | pass | A row, a cell and a button act on the pointer's release. |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes, after the map's column head was fixed. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | No new drag. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px, after the tree's foot was fixed. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All the new text is English. |
| 3.2.1 On Focus | A | pass | A focused cell lights what it reaches and opens nothing. |
| 3.2.2 On Input | A | pass | A picked model shows its differences; nothing is written until *Use* or *Copy in and use*. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it a stale run, a shared model and a fork carry one mark each on every screen. |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | A refused action says why in an `alert` beside its button. |
| 3.3.2 Labels or Instructions | A | pass | The map's first line says how it is used; a field of a fork shows its source's value. |
| 3.3.3 Error Suggestion | AA | pass | The ladder's note offers *Turn the ladder on*. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | *Use*, *Fork* and *Tidy unused* are each one step that Ctrl+Z undoes; *Tidy unused* asks first and names what it deletes. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation. The model in use is a disabled radio named "in use here"; a source states `aria-pressed`; the selected row `aria-selected`. |
| 4.1.3 Status Messages | AA | pass | "Pick a model to see what it would change.", "0 of 1 rows" and "Undone: …" are said in a `status` without moving the focus. |
