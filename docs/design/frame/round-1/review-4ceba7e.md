## WP8.04 design-round boards (render `workbench-4ceba7e`): review

I read all 40 PNGs, `index.json`, `change.diff` (the frame's `web/src/frame/*`, `boards/index.js`, `render_workbench.py`), `docs/design/workbench.md`, the plan, RUL-8.04-1 and RUL-8.04-2, REV-235, REV-236, REV-237, REV-273 and the trial's renders. I edited no file.

**Main result.** The boards can be shown, but they would mislead the author in three ways:
1. The properties pane shows every form twice on all three layouts.
2. The changed-from-default count, which WB-03 says must always be on screen, is missing from every shot.
3. Most secondary boards are shot on Molecular, yet they still show Analysis's views and form.

A large part of REV-235, REV-236 and REV-237 is drawn exactly as today's shell has it, or not drawn at all. So the round's questions cannot be answered from these boards.

---

### Layouts, for prefer / borrow / reject

All widths are at 1440 × 900. The rail is 240 px, the properties 280 px and each separator 4 px (`frame.css` grid).

**Layout A: tree | properties | views** (`workbench-layout-a-*`)
- Does well:
  - It reads left to right like COMSOL: pick a node, set it, see it.
  - It keeps WB-39 ("Pane to the left. Consistency is key.").
  - The tree and the properties are visible together.
- Does badly:
  - About 600 px of chrome comes before the views, so each split view gets about 410 px.
  - The properties stand furthest from the right-hand view, which they may be editing.
  - Two separators sit side by side on the left.
- Same view width as B.

**Layout B: tree | views | properties** (`workbench-layout-b-*`)
- Does well:
  - The views have the same width as in A, but the properties stand beside the right-hand view.
  - Both side panes are visible together, and the layout looks balanced.
- Does badly:
  - It reverses WB-39. Choosing B amends a ruling the author made in their own words, and the board does not say so.
  - Picking a tree node on the left and editing it on the right means moving the eye about 1,100 px across the views.
  - The unit "V" (`Lowest`/`Highest`) sits about 6 px from the viewport edge.

**Layout C: one side bar with Project / Properties tabs** (`workbench-layout-c-*`, `-c-properties-*`)
- Does well:
  - The views get the most width (about 1,120 px), as in VS Code.
- Does badly:
  - The tree and the properties are never on screen together. Every edit costs a tab switch, and the item being edited drops out of sight (Nielsen 6, recognition rather than recall).
  - The "Properties" heading repeats the tab's name.
  - The not-moved notice sits only behind the Properties tab, so `workbench-start-c-*` tells the user nothing.
  - The `Label` box runs past the pane's padding into the separator and is clipped (`-c-properties-*`, y≈310).

**Bottom panel (all layouts).** Folded to one status line in the layout shots, which works. Open, it spans the full width, and its status line repeats its own tabs ("Queue: 2 done", "0 problems" above Queue / Problems).

---

### Confirmed findings

| # | Shot(s), region | Severity | Rule broken | Proposed change |
|---|---|---|---|---|
| 1 | All 40, title bar | **blocking** | WB-03, WB-28 and the design document's *Organisation* (the title bar holds the changed count). `TitleBar.tsx` has no count; the status line has none either | Add the count button to the title bar. It opens the changed list, and the list filters the panes |
| 2 | All layout and b-boards, properties pane | **blocking** (it misrepresents REV-273 points 3 and 5) | `Properties.tsx` draws the active view's form, then "<Suite> tools" with every tool's pane. Its own comment says "else", but the code draws both. So Quantity, Contours, Mesh, Colour range and Cut position z each appear twice, as two controls of one value (WB-32; Nielsen 4) | Draw one of the two. Title the form with the view or tool it belongs to |
| 3 | settings, palette, changes, queue, log, open/import/export, quit, help (all on Molecular) | major | The suite is Molecular, but the views and the "FIELD" form are Analysis's stand-ins. WB-13 says each suite has its own layout; the dock here is global. Nielsen 1 and 4 | Reshoot the boards on Analysis, or give each suite its own dock as WB-13 rules |
| 4 | All, title bar | major | WB-09 (v0.6 builds the menus) and the design document's title bar: there are no menus. REV-235 F14 (chords and F1 in the menus) cannot be judged | Draw the menus with their chords |
| 5 | All layouts, view area | major | REV-273 point 2, "the active one outlined": both areas' current tabs carry the same accent top edge. Nothing shows which view the properties follow (layout-a-light leads with CUT, dark with FIELD) | Outline the active area and name it at the head of the properties |
| 6 | All with a project, rail | major | WB-54 and WB-60: a comparison is a Data node, and `comparisons/` goes. `Rail.tsx` KINDS still lists "Comparisons" as a project kind, and Help's glossary calls it "a saved project item" | Drop the kind from the frame's tree, or mark it as transitional until WP8.12 |
| 7 | All layouts, rail | major | REV-273 point 6 (a type icon on each node) and REV-235 critique 10 (kind glyph) are not drawn. WB-36's "open item" is not marked | Draw the icons so the author can rule point 6 |
| 8 | Code (`App.tsx`: `--np-rail: 0px`, rail not rendered); no shot | major | WB-03 says the rail stays "at least folded", and WB-39 says the folded rail is a strip of icons with their state. Ctrl+B removes it entirely. No board shows the folded rail | Fold to a strip; add a board of it |
| 9 | All, separators (4 px, `rsep`, `psep`, `bsep`) | major | WCAG 2.2 **2.5.7** Dragging Movements: resizing works only by drag or keyboard, with no single-pointer alternative | Add fold/size buttons or a size menu; widen the hit area |
| 10 | `workbench-settings-*` | major | WB-37 asks for "a navigation menu on the left, with search". There is none, and nothing marks the section in view (REV-235 F12). Each control sits under its label, which undoes WP5.16's control-on-the-right (REV-237). *Keyboard shortcuts* is a raw JSON text box showing `{}` (Nielsen 2; REV-236 unbinding) | Section navigation on the left. Control on the right of title and description. A per-command list of chords with *Unbind* and *Reset* |
| 11 | `workbench-changes-*`, bottom panel | major | REV-235 F11 is unchanged: header "Default or model's", groups `molecular/charged-tube`, raw case paths in monospace, no link. REV-237 asked for a shorter list version and a link to the field; WB-03 says "leading to its field"; WB-36 asks for "Mark, filter and dense table" with a toggle. The unit appears twice (`radius_nm` / `30 nm`) | One-line list by default with a table toggle. Field labels as links. Item names, not `kind/name` |
| 12 | `workbench-changes-*` | minor | WB-28 says the diamond has its own colour. Here it is drawn in ink, not `--changed`, which differs from the tree's teal (Nielsen 4). The header "Is" breaks WB-52 rule 1 | Use `np-Mark`; rename the header to "Value set" or "Current" |
| 13 | `workbench-problems-*`, bottom panel | major | REV-235 F10: the line repeats the item, the path and the file, and the path appears twice. It is not a link to its field (WB-12, "jumps to the tool and field"). It has no ✕, and the status line says "1 failed" with no glyph. The words "failed" and "Refused: see Problems" (rail tooltip) go against WB-40's "Blocked" | One line: ✕, field label linked to its field, then the message. "Blocked" throughout |
| 14 | `workbench-queue-*` | major | REV-235 F17: "charged-tube to charge" (the pipeline's word). The states are plain words with no glyph or colour (WB-20, WB-42). `frame.css` has no `data-status` rule | Glyph, word and colour per state; plain action names |
| 15 | `workbench-open-project-*`, `-new-project-*`, `-import-case-*`, `-export-*` | major | REV-235 F13 and the design document's *Import and inputs* / *The export*: four identical boxes prefilled with `/root`; no recent projects in *Open*; no project name in *New*; *Import* accepts a folder in "Case file" and offers no copy-or-link choice (FR-32); *Export* has no option to include the store | Give each dialog its own content: recent projects; a name field; a file list plus *Copy inputs* / *Link inputs*; *Include the store* |
| 16 | `workbench-start-*`, `-start-c-*` | major | The view area shows the Plugins table, a developer listing. The start offers New and Open only: no Import case, no guided route (QR-10 starts from a clean project). C shows no not-moved note | A start page in the view area: New, Open, Import, Recent, and the route's entry |
| 17 | `workbench-not-moved-*` | major | The notice is muted 12-ish px text in the properties pane, and the views of another suite stay up (Nielsen 1). The command is in `<code>`, neither a link nor a copy button (WB-52 rule 4) | A banner in the view area, like S7's later-phase banner, with the command copyable |
| 18 | `workbench-help-*` | major | REV-237 asked for "a proper help page"; this is still the glossary plus a version line. No scroll cue (REV-235 F16). REV-236: Help's terms differ from the design document's glossary: *Comparison* ("a saved project item" vs a Data node), *Continuum model* (drops "and charge"), *Later phase* ("not built yet" vs "in v0.6"), *Library* (adds "comparisons") | One glossary source, checked. A help page with sections (start, keys, glossary, guide link) |
| 19 | `workbench-palette-*` | major | REV-237, "designed more subtly": every row carries its command id (`app:palette`) in monospace (Nielsen 8). It lists "Command palette" inside the palette. Rows are sorted A–Z with no groups or recent. Typed text is not highlighted (`-query`) | Hide the ids, or show them on focus only; group by area with recents first; highlight matches |
| 20 | `layout-a-light` vs `-dark` | minor | The pair is not like for like: the active view differs (CUT form vs FIELD form first), because shots share server state | Reset state per shot |
| 21 | Layout and board fields | minor | WB-21 says Inter with tabular figures, but field values and units ("nm", "V") are drawn in a monospace face | Inter `tnum` |
| 22 | All with views, "Plugins" tab | minor | A developer table is the first tab of the dock in every layout; for P3 it is noise | Move it to Help or the About section |

### REV-273 points 2 to 6 and the other items, as shown

| Point | What the boards show |
|---|---|
| 2 (editor-like view area) | Splits and tabs are present. The active area is not outlined (#5), and the tabs show no close control. |
| 3 (properties pane) | Present in A and B at 280 px, about 19%. In C it alternates with the tree. Doubled (#2). |
| 4 (render size) | Not applied: every shot is 1440 × 900 at scale 1. There is no 2560 × 1440 shot, so the layouts are judged only at the small-window size, where A and B squeeze the views. This is major for the layout choice. |
| 5 (what sits with a view) | Only the properties side is drawn. The views carry no value-under-pointer line, no keys help and no pan/zoom/reset strip, so the split cannot be judged. |
| 6 (type icons) | Not drawn (#7). |
| REV-235 | Partly addressed: the ✕ in the rail, log times, glossary search, and a bordered palette button. The rest stands (#10, #11, #13 to #16). |
| REV-237 | Settings are a window over the tool (good), but #10, #11, #18 and #19 stand. |
| REV-236 | F1 is kept. Unbinding is only by raw JSON. The two glossaries differ (#18). On the chords, see doubt D1. |

**Rules with nothing to report:**
- S6 live links: no link chip, but the views are stand-ins (doubt D4).
- RSK-15 / the design document's "a number no artefact supplies is not shown" rule: no number shown that no artefact supplies; no later-phase control drawn without its banner.
- CON-09: no renderer is shipped by this change; the views are PNGs. The new npm packages are all on `web/licences/index.json`'s allowed list.
- Positive: Quit focuses *Cancel* and names running entries.

### Doubts (not confirmed)

- **D1. Chords.** Ctrl+Alt+1…6 and Accel Alt S are AltGr on Windows with many European layouts (for example, German AltGr+2 types ²), so they may type into a focused field. This is REV-236's concern carried to a new chord; it is not tested here.
- **D2. Target size (WCAG 2.5.8).** Plausibly fails for the 4 px separators, depending on what lies within their 24 px circle. Not measured.
- **D3. Mouse wheel (WB-32).** React Aria's `NumberField` may change a focused value on the mouse wheel; I did not verify the default.
- **D4. Link 4.** There is no *Result* link in the queue (S6 link 4), but the fixture's entries are builds, not runs.
- **D5. No close ×.** The view tabs show no close button, where the trial had one. I could not tell whether the titles are closable.
- **D6. Reset layout.** *Reset the layout* resets the frame's sizes only, not the dock (WB-13).
- **D7. Dialog browse list.** The folder list under `/root` shows only "↑ Up". It may be empty, or dot-folders may be hidden.

### Not checked

- **Contrast and targets.** Every entry in `index.json` has empty `contrast`, `nontext`, `targets` and `unmeasured`, so I could not quote one WCAG value. At-risk items, by eye: the muted unit and help text, the palette ids, the log's "PM", the off-state switch track (1.4.11), and quiet buttons that read as text (*Reset*, *Show the panel*, the problem count).
- Keyboard order and focus.
- Screen-reader names.
- The page to try.
- The settings below the fold (Compute, storage, colours).
- The recent-projects list (the fixture has none).
- The folded rail.
- Behaviour on a 2560-wide screen.

Files:
- `/tmp/claude-0/s/363926503685/scratchpad/gui-render/workbench-4ceba7e/index.json`
- `/tmp/claude-0/s/363926503685/scratchpad/gui-render/workbench-4ceba7e/change.diff` (`web/src/frame/Properties.tsx`, `TitleBar.tsx`, `Rail.tsx`, `BottomPanel.tsx`, `Dialogs.tsx`, `Settings.tsx`, `Help.tsx`, `Palette.tsx`, `App.tsx`, `commands.ts`, `frame.css`)
- `/home/user/nanopnp/docs/design/workbench.md`
- `/home/user/nanopnp/docs/plans/phase-8/wp8.04-the-frame.md`
- `/home/user/nanopnp/docs/project/review/REV-273.md`, `REV-235.md`, `REV-236.md`, `REV-237.md`
