# The criteria's walk: WCAG 2.2 A and AA over the frame tightened

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.20 changes in the workbench (K4; QR-16; the Phase 8 plan's
criterion 4; the plan's D13, item 13): the suite bar of icons, each named with its chord, its tooltip and, the tree
folded, its branch's count and state; the tree and the properties pane folded by Ctrl+B and Ctrl+Alt+B and both with
the bottom panel by *Focus* (Ctrl+Shift+F); the drawer from 768 to 960 px, a modal of the tree and the properties; the
pane's one head, `<icon> item › tool`, and its sticky footer with the tool's verdict and main action; the tree's + on
*Continuum models* and *Physics models* and a model's menu, *Clone…*, *Rename…* and *Delete…*, with their dialogs, a
deletion refused while the model is in use and else asked first; a number typed with its power or unit, refused at its
box where it is not one; the dock's *Close the view* (Ctrl+Alt+W), *Go to the next area* (Ctrl+Alt+G) and its area's
menu; the stream lost and its notice; and the bottom panel's progress bars, *Clear finished*, *Cancel all…*, *Retry*
and the log, searched and copied. 40 pass, none fails and 15 are not applicable, so K4 is met: A 23 pass and 8 not
applicable, no fail; AA 17 pass and 7 not applicable, no fail. The frame was walked by WP8.04 ([its walk](wp8.04-criteria.md)),
the shared views by WP8.05 ([its walk](wp8.05-criteria.md)), the served form by WP8.06 ([its walk](wp8.06-criteria.md)),
Continuum by WP8.07 ([its walk](wp8.07-criteria.md)), Molecular by WP8.08 ([its walk](wp8.08-criteria.md)), Meso by
WP8.09 ([its walk](wp8.09-criteria.md)) and Study by WP8.10 ([its walk](wp8.10-criteria.md)); a row here judges what
WP8.20 changes, and says where it rests on theirs.

The walk found seven faults a small edit fixes and fixed each at `5cfee43`, walked again after: 2.4.3, *Focus* or a
pane's fold over the focus left it on the page's body, now the views' tab shown; 2.4.3, *Clone…* or *Rename…* from a
model's menu, closed by Escape, left the focus on the body, the menu's item React Aria returns it to being gone, now the
menu's button, and after a rename or a deletion the tree; 2.4.3, *Clear finished* left the focus on the body, the
button held or gone with the rows it cleared, now the queue's tab; 2.4.3, Ctrl+Alt+W on a focused tab closed the view
last made active, "Mesh quality" behind the focused "Mesh", and then left the focus on the body, as the bar had not
drawn its tabs again, the area had gone with its last view, or no view was left; now it closes the focused tab's view
and the focus goes to the tab then shown, the first area left or the suite's button; a page error, Ctrl+Alt+G with
one area, and Ctrl+Alt+W with no view, threw their refusal from the key's handler, "the workspace has one area"; the
chords are now unrun where they do not apply; 4.1.3, a search of the log said nothing of the lines it found, now "2
lines hold the words typed." and "No lines hold the words typed."; and 1.4.12, the head cut its two parts under the
criterion's spacing at 230 px, "charged-tube" 105 px in 59 and "Prepare structure" 139 in 78, with no whole text; it is
whole in the head's title, as a cut tab's name is (WP8.05's row).

The hand-off's two looks were judged under 1.4.10 and fail no criterion. At the tree's 188 px a model's name breaks
inside a word, "charge" / "d-tube", and a tool's, "Protonatio" / "n" (`.np-RowLabel`'s `overflow-wrap: anywhere`): a
level-2 label has 51 px of the pane, after the 20 px indent (WB-83's `--tree-indent`), the chevron's 24 px, the kind's
icon, the changed mark and the menu's 24 px button, where "charged-tube" needs 86 px, and a tool's label 69 px. Every
letter is drawn and the row's name holds the whole name, "charged-tube , changed"; at 320 × 256 and 720 × 450 the
stacked tree is the page's width and breaks no word. The properties' head is one line by WB-103 and cuts both parts at
230 px, "charged-tube" 86 px in 61 and "Prepare structure" 110 in 78, the heading's name whole, "charged-tube ,
Prepare structure"; at 320 × 256 and 720 × 450 it is whole, and its title now holds it (1.4.12). Neither is a miss
under RUL-P7.1-8; both stand on the author's rulings, the 188 and 230 px of RUL-P8.4-6 and WB-103's one line, so they
go to the digest's cards at 1280 and 1440 px for the author's marks (item 15), with these widths. After the marks (`reviews/2026-12-14-frame.md`) the indent is 12 px, giving a level-2 label 59 px, and above
1440 px both panes grow with the window.

The walk read the measures of the second `RUN` at `b1bd7d8` ([`wp8.20.json`](wp8.20.json)): K1, axe-core, 0 of 208
runs failing over the 104 states of the seven states files in both themes; K2, 0 of 416; K3, 144 of 144 key actions
in each theme, the six regions reached by Tab and Shift+Tab in every file, each focus ringed and topmost; K11, every
file's tabs wired and separators whole, one moved from 50 to 57; the view area 802 px wide at 1280 × 800 and 1,228
with *Focus*. K1 and K2 were not measured again after `5cfee43`, whose edits move the focus, say a count and add a title;
`test_gui_frame.py`, `test_gui_frame_side.py` and the five suites' browser tests pass on it with the browser required
(138 passed). K3 and K11 over `frame.states.json` alone at `5cfee43` (`--only k3,k11`): dark 20 of 20, the regions in
24 presses each way; light 18 of 20, `suite` and `theme-dark` held by the run's order the hand-off at `8afb0a3`
recorded, K3 first in the run leaving the focus on the cut's *Cut position z*, a text field where a Ctrl+Alt chord is
the field's (WB-70), as in five of five such runs before `840d84f`; K11 met, 50 to 57; no page error.
The walk drove the workbench with Playwright 1.65.2 (Python) and Chromium 158.0.8127.88 on SwiftShader, on a server of
the state `charged-tube`, at 1440 × 900, 1280 × 800, 900 × 800 (the drawer), 720 × 450 (1440 × 900 at 200 %), 700 ×
800 and 320 × 256 (1280 × 1024 at 400 %), in the light theme, the dark one read from K1 to K3, and under the criterion's text spacing, with Chromium's
accessibility tree for names, roles and states, focus traced by `focusin` and `focusout`, and every `status`, `alert`
and `aria-live` region read after each action. The file:line evidence is `5cfee43`'s, under `web/` unless it names
another root. No person with a screen reader has tried the frame.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no `image-alt`, `svg-img-alt`, `role-img-alt` or `button-name` violation in 208 runs. Each icon is hidden (`src/frame/icons.tsx:71,83`) and its button named: the suite bar's "Molecular", "Continuum, 1 model, changed" folded; the drawer's "Project and properties"; the tree's "New continuum model", "Clone, rename or delete charged-tube"; the head's kind icon beside its words. The bar's ◆ and ✕ are hidden, said as "changed" and "blocked" in the button's name (`src/frame/ActivityBar.tsx:78-84`). |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1, 0 of 208 runs failing. The suite bar is the `navigation` "Suites" holding a vertical `toolbar`; the panes the `complementary` "Project" and "Properties", the views `main` "Views", the panel the `region` "Queue, log and problems" (walk). The head is the pane's `h2`, "charged-tube , Prepare structure", its › hidden and said as a comma (`src/frame/Properties.tsx:310-326`). The queue is a `table` with `th scope="col"`; a running entry's bar a `progressbar` "Progress of …" with its value, "rung 7 of 20", or indeterminate (`src/frame/BottomPanel.tsx:139-170`); the log a `grid` "Log lines" of rows, each with its `time`. The drawer is a `dialog` "Project and properties" holding both panes. |
| 1.3.2 Meaningful Sequence | A | pass | The document follows the screen: title bar, suite bar, tree, properties with its head first and the footer its last child (walk, `.np-Footer` the pane's `lastElementChild`), views, bottom panel. The footer holds the verdict, then the main action, "Passed: Quality gate passed", "Least SICN 0.7246, …", *Build mesh*. |
| 1.3.3 Sensory Characteristics | A | pass | The words name what to do, not where: "Choose another model there first.", "Type a new name.", "Write a number, and its unit if it has one, as 1e-6 or 100 mM.". |
| 1.3.4 Orientation | AA | pass | The drawer and the stack follow the window's width alone (`src/frame/App.tsx`'s `DRAWER_WIDTHS`; WB-73); nothing locks an orientation. |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user: a model's name and the form's values. |
| 1.4.1 Use of Color | A | pass | The current suite is `aria-current` with an accent edge as well as a fill (K2's selected markers); the folded tree's state is ◆ or ✕ beside the count, and its word in the name. The verdict says its tone in words, "Passed:", "Error:" (`src/frame/FormNote.tsx`); the queue's states their glyph and word (WP8.04's row). A refused box has its refusal's words under it. |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 416 runs over the 104 states, both themes and densities, the suite bar's counts, the footer, the drawer and the panel's bars among them. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450, the frame stacked: the page 720 px wide and 1,988 tall, no text past its edges, none clipped but the screen readers' own text; the head whole. |
| 1.4.5 Images of Text | AA | pass | The suite bar's icons stand for no text but their names; the counts and states are text. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256, loaded at that size: the page 320 px wide and 2,254 tall, no frame text past its edges, none clipped; at 700 × 800 the stack, 700 px wide; at 900 × 800 the drawer, the views 848 px wide (`frame.json`'s `view_area`). The hand-off's two looks, judged above, fail no criterion: the tree's broken words are all drawn, the head whole at these widths. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control edge, focus ring, selected marker or colour bar under 3:1 in 416 runs; at `840d84f` the settings' scope choice gained an accent border along its foot (K2 at `fc683c5`, 8 of 120 failing; 0 at `b1bd7d8`). |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 and 900 × 800 with the criterion's spacing over Prepare structure, Region, Mesh, the log, the folded tree and the drawer: no text past the page's edges. Fixed at `5cfee43`: the head cut both parts with no whole text; its title holds them (`src/frame/Properties.tsx:311-312`). A choice's value cut by the spacing, "All domains" 90 px in 83, is whole in its name and its list (WP8.06's row). |
| 1.4.13 Content on Hover or Focus | AA | pass | A suite's tooltip, "Continuum Ctrl Alt 3", shows on the button's focus and hover, is dismissed by Escape with the focus kept (walk) and stays while hovered (react-aria's `Tooltip`); the drawer button's tooltip the same. The head's title is the browser's. |
| 2.1.1 Keyboard | A | pass | K3: 144 of 144 key actions in each theme over the seven files. Walk: the suites by the toolbar's arrows; Ctrl+B, Ctrl+Alt+B and Ctrl+Shift+F; the drawer by Enter; a model's menu reached from its row by ArrowRight and opened by Enter, its three items by the arrows; each dialog's name typed and sent by Enter; the area's menu by Enter; Ctrl+Alt+W and Ctrl+Alt+G; the log's search typed and *Copy the lines shown* by Tab and Enter; *Clear finished* by Enter. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions in every file. The drawer holds 60 presses of Tab within it and Escape closes it, the focus back on its button; the model dialogs and the confirmation close on Escape. |
| 2.1.4 Character Key Shortcuts | A | pass | Every new chord holds Ctrl (`src/frame/commands.ts:310-339,405-426`); a Ctrl+Alt chord in a text field is left to the field (WB-70). |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit; a notice stays while hovered or focused (WP8.04's row). |
| 2.2.2 Pause, Stop, Hide | A | pass | A build's indeterminate bar moves while the build the user started runs, and stops at its end; *Cancel all…* stops it. Under reduced motion, or the setting *Reduce*, the bar and the drawer's slide are still (`src/frame/frame.css:2375-2390`). |
| 2.3.1 Three Flashes or Below Threshold | A | pass | Nothing flashes. |
| 2.4.1 Bypass Blocks | A | pass | The suite bar is a landmark of its own, a toolbar one Tab stop; the frame's landmarks stand (WP8.04's row). |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | K3: the regions reached in order both ways. Fixed at `5cfee43`, each walked again: a fold over the focus gives it to the views' tab, "Region" after Ctrl+Alt+B in the properties and after Ctrl+Shift+F in the tree (`src/frame/App.tsx:177-188`); *Rename…* and *Clone…* closed by Escape give it back to "Clone, rename or delete charged-tube", a rename or a deletion to the tree "Project items", the confirmation's Escape to the row (`src/frame/Dialogs.tsx:613-649`); *Clear finished* to the tab "Queue" (`src/frame/BottomPanel.tsx:184-191`); Ctrl+Alt+W on "Mesh" closes "Mesh" and focuses "Mesh quality", then "Region", then the suite's button "Continuum" (`src/platform/workspace.ts:300-306,342-352,575-600`; `src/frame/commands.ts:405-426`). Ctrl+Alt+G moves it to the next area's tab, "Mesh quality", then "Mesh". The drawer's Escape returns it to its button; the deletion refused keeps it on the row. |
| 2.4.4 Link Purpose (In Context) | A | pass | A queue line is a button named by its entry and place, "Build charged-tube, up to the charge stage: go to charged-tube"; *Retry* is "Retry " and its entry (`src/frame/BottomPanel.tsx:277-280`). |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | The head names the item and its tool, "charged-tube , Prepare structure"; the dialogs say what they do, "Rename the continuum model charged-tube", "Delete the continuum model tube-two?"; the tree's buttons their act and object, "New physics model", "Clone, rename or delete charged-tube"; the panel's "Find in the log", "Copy the lines shown", "Cancel all…". |
| 2.4.7 Focus Visible | AA | pass | K3: each action's focus ringed, none unringed over the regions' walk in any file, the suite bar's and the drawer's buttons among them. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: after each action the focus is topmost at its centre in every file. At `840d84f` a field reached by Tab stood under the sticky footer in Continuum, Molecular and Meso; the pane keeps the footer's height as its `scroll-padding-bottom` (`src/frame/frame.css:194-197`), 149 px on Mesh (walk). |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture: buttons, menus, a row's click. |
| 2.5.2 Pointer Cancellation | A | pass | The suite bar, the tree's +, a model's menu and the panel's buttons act on the release (react-aria's press). |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes in 208 runs. *Retry*'s name begins "Retry"; a suite's name begins with its tooltip's word; the footer's action its words, *Build mesh*. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | The panes' separators move by their keys and their *Size or hide* menus; the dock's by their keys (K11, 50 to 57). |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px in 416 runs; a suite's button 43 × 40, the tree's + and a model's … 24 × 24 (walk). At `840d84f` Meso's *Map range* box, 18 px wide beside its long unit, keeps 3em (`src/frame/frame.css:615-625`). |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All text is English; nm, mM, SICN and the models' names are symbols and names. |
| 3.2.1 On Focus | A | pass | A suite's focus shows its tooltip, no change of context; a focused tab makes its view the one Ctrl+Alt+W acts on and changes nothing shown (`src/platform/workspace.ts:346-351`). |
| 3.2.2 On Input | A | pass | A number typed writes on Enter or leaving its box, a change of content, the focus kept in the box (walk); a name typed in a dialog writes nothing until its action. |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it a model's menu is "Clone, rename or delete" and its name in every branch. |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | A typed number refused at its box, an `alert` describing it: "furlongz is not a unit that the units library knows. Write another unit.", "abc is not a number. …" (walk, `data-refused="blocks"`); "28 angstrom" and "0.0000000028 m" are taken. A model's name refused in its dialog, an `alert`: "'charged tube!' is not an item name. Use letters, digits, '.', '_' or '-'. Start with a letter or a digit." A model in use is refused in a notice: "charged-tube is used by the study charged-tube. Choose another model there first." |
| 3.3.2 Labels or Instructions | A | pass | Each dialog's box is labelled *Name*, its placeholder "my-continuum", its held action described, "Type a new name.", "Name the model."; a number's box keeps its label and unit, "Membrane thickness", "nm". |
| 3.3.3 Error Suggestion | AA | pass | Each refusal says what to write: a number "as 1e-6 or 100 mM", a name's letters, the model in use where to choose another. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | A deletion always asks first, whatever the setting, *Cancel* focused: "Delete the continuum model tube-two? Its file is removed from the project. Nothing in the project uses tube-two." (walk; `src/frame/Rail.tsx:60-85`); *Cancel all…* asks first. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation in 208 runs. K11: every file's tabs wired and separators whole. The current suite is `aria-current="page"` and each suite button carries `aria-keyshortcuts`, "Control+Alt+3" (`src/frame/ActivityBar.tsx:27-57`); the drawer's button and the panel's fold `aria-expanded`; a model's … `aria-haspopup`; the bars' values said. |
| 4.1.3 Status Messages | AA | pass | The lost stream's notice, "The connection to the workbench's server is lost. …", and a refused deletion stand in the notices' `status` (`src/frame/Notices.tsx:66`); the queue's count in the panel's `status`, "Queue empty, 0 problems" after *Clear finished*. Fixed at `5cfee43`: the log's search said nothing of what it found; a `status` counts the lines (`src/frame/BottomPanel.tsx:380-385`). |
