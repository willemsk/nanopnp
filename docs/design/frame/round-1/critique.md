⚠️ DEGRADED: single-context (no sub-agent tool exposed; delegated read-only run)

# Critique: nanopnp workbench frame, design round r4 (WP8.04 item 5)

Method: I loaded the `impeccable:impeccable` skill and ran `critique` inline. Assessment A ran in this context, because no sub-agent tool exists. Assessment B was `impeccable detect --json web/src/frame`. I took no snapshot and wrote nothing. The only files I made are a few crop PNGs in the scratchpad, `/tmp/claude-0/s/363926503685/scratchpad/crit/`, outside the repository and the render folder.

Severity words follow your request. P-tags use the skill's scale, which maps blocking to P0, major to P1 and minor to P2 or P3.

Context used: `DESIGN.md`'s map, `docs/design/workbench.md`, `decisions.md` and the earlier review. Where a finding touches a ruling, the ruling is cited and no change to it is proposed. I did not repeat any finding that `decisions.md` fixes or carries. I name where a fix falls short in the new PNGs.

## Design health score (Operate mode, all 10 heuristics apply)

| # | Heuristic | Score | Key issue (finding, next point) |
|---|---|---|---|
| 1 | Visibility of system status | 3 | Active area outlined and named in the properties, and the changed count is in the title bar. No tree row is shown open or selected on any layout (F1). A single fault is counted twice in the status line (F11). F1, F11 take it to 4 |
| 2 | Match with the real world | 3 | Board vocabulary leaks into the product: "Open the boards' map and cut" (F13). "Pqr format" and "Quit … and its page with it" (F12, F10). F13, F12 take it to 4 |
| 3 | User control and freedom | 3 | Escape, Cancel and a quit that focuses Cancel are all present. Nothing found against it |
| 4 | Consistency and standards | 2 | Recent projects are drawn three ways (F5). Dialog primary buttons follow no rule (F7). The log says "to charge" where the queue says "up to the charge stage" (F10). F5, F7, F10 take it to 3 |
| 5 | Error prevention | 3 | Guards are present. A dialog's path field hides its tail (F6) |
| 6 | Recognition rather than recall | 3 | Layout C hides the other pane with no cue (F3). Truncated tool hints at 1440 (F2) |
| 7 | Flexibility and efficiency | 3 | Menus with chords, the palette and rebindable keys are all there. Change and Unbind read as bare text (F13) |
| 8 | Aesthetic and minimalist design | 3 | Spare and quiet. Near-empty side panes (F1) and permanent scaffold captions (F4) cost points |
| 9 | Error recovery | 3 | The problem line has a linked field and a plain remedy. It lacks a hanging indent (F11) |
| 10 | Help and documentation | 3 | Help has four sections, a searchable glossary and a link to the guide. Help dialogs are fixed-height with large dead areas (F14) |
| | **Total** | **29/40** | **Good (72%)** |

## Design specificity verdict

**LLM assessment.** The frame belongs to this product. The Build/Use rail with suite names, the teal changed diamond with a count in the title bar, the "Later phase" banner, the Blocked/Done glyph-word-colour states and the chords-first palette are not interchangeable with a generic admin shell. The restraint is correct for Operate: one accent, light and dark held to the same structure, VS Code-like quiet chrome. The weakness is that the three layouts differ by position alone. All three show the same, mostly empty side panes, so the round gives the author little evidence on the thing they must decide: how tree, properties and views interact (F1).

**Deterministic scan.** `detect --json web/src/frame` found 1 item: `side-tab` at `frame.css:856`, the `.np-Row[data-open]` 2 px inset stripe. It is a false positive in this repo, because decision 7 rules "open item bold with accent edge". Scanned: `web/src/frame/` (tsx and css). The detector does not judge layout or contrast. I ran no URL scan and no live overlay (read-only run). `index.json` has empty `contrast`, `nontext` and `targets` for all 104 shots, which I took to mean none found. I measured nothing myself.

## Overall impression

The frame is calm, legible and consistent, and decisions 1 to 22 landed visibly. The count button, the active-area outline, kind icons, the folded strip, the start page, the keys list and the changed list are all present and mostly right. The biggest opportunity is the layout round itself. The tree and the properties are drawn disconnected: no tree row is selected, the properties follow the active view, and half of each side pane is empty (F1). The author cannot test layout A's case ("pick a node, set it, see it") or C's cost. A few dialog details (F5, F6, F7) still read as unfinished.

## What's working

- **Active view.** The area is outlined, its tab is raised, and the properties are headed "Active view potential φ (r, z)". This fixes the earlier #5 well, in light and dark, at both sizes.
- **Start page and banners.** The start page is a real page in the view area, with New, New from a case, Open, Recent and a "Later phase" banner that has a left edge and a word. The not-moved banner carries a copyable command, which is the right pattern.
- **Status marks.** Changed, blocked and done each have a glyph, a word and a colour. The tree shows a ✕ in red on the refused model beside the diamonds, and the problem line leads with ✕ and a linked field label.

## Priority issues

**[F1 · P1, major] Layouts A, B, C: tree and properties are not connected, so the round's central comparison cannot be judged.**
- Shots: `workbench-layout-{a,b,c}-light/dark`, `-2560-*`, `layout-c-properties-*`.
- Region: tree pane and properties pane.
- What: No tree row is open or selected in any layout. The properties follow the active view, so layout A's argument ("pick a node, set it") and layout C's cost (the item being edited drops out of sight) are not shown. In A and B about 45% of the tree pane and 50% of the properties pane are blank. The tree also lists models while the suite is Analysis, where WB-54 rules a tree of results. Decision 7's "open item bold with accent edge" never appears, because no item is open.
- Rule broken: Nielsen 1 and 6. REV-273 point 3 as the round put it.
- Change: Draw one tree-row selection that drives the form, for example Continuum model selected with its Reservoir radius form. Draw the same state on A, B and C, with the form headed by the row it belongs to. Or put a note on the boards that the tree is a stand-in for the Analysis tree of results (WB-54, WB-55).

**[F5 · P1, major] `open-project-*`: recent projects wrap mid-word and use a third styling.**
- Shots: `workbench-open-project-light/dark`, `-2560-*`.
- Region: "Recent projects", two rows.
- What: The name column is too narrow, so "pore-a" and "pore-b" break to "pore-" / "a" and "pore-" / "b". The paths are centred. The rows have no card or link styling. The same recents on the start page (`start-*`) are bordered cards with a purple link name, a left-aligned path and a break in the middle of a path word ("workbench-/r4"). The same list is drawn three ways. Decision 15 ("recent projects in Open") is met in content and falls short in the render.
- Rule broken: Nielsen 4. WB-52's plain noun phrases. The row is not recognisable as clickable (WB-24).
- Change: Use one recent-project row component. Name on its own line (no wrapping), path below in muted text, left-aligned, truncated in the middle. The whole row is a button.

**[F6 · P1, major] All path fields and recents: the informative tail is hidden.**
- Shots: `workbench-{open-project,new-project,new-from-case,import-case,export}-light/dark`, `start-*`.
- Region: the folder or case path box, and the browse list under it.
- What: The box is cut on the right ("…/workbench-r4/ho|"), so the case file's name and the folder's name are never visible. The browse list below does not mark the chosen row. In `import-case` the list holds `charged-tube.case.yaml` beside a folder, and nothing says which one the box holds. The start-page recents break a path mid-token (`workbench-` / `r4/home/…`).
- Rule broken: Nielsen 1 and 5. WB-25 ("a refusal states … the case path").
- Change: Show the tail of a long path (left-truncate or middle-ellipsis). Mark the chosen list row (selected state, bold). Break recents' paths at separators only.

**[F7 · P2, minor] Dialog actions follow no visible rule.**
- Shots: `new-project`, `new-from-case`, `import-case` (grey) and `open-project`, `export` (filled).
- Region: dialog footers.
- What: Open and Export are accent-filled. Create, Import and the new-from-case "Import" are outlined in a grey that reads as disabled and cannot be told from Cancel at a glance. Whether they are disabled is not shown. The new-from-case dialog's button reads "Import" under the title "New project from a case". Quit is a red outline when nothing is running.
- Rule broken: Nielsen 4. WB-20's one accent for the primary action.
- Change: The primary action is always the accent fill, disabled with a visible reason if so. Name the button for the title ("Create project"). Use the red outline only where something is lost, and say what.

**[F3 · P2, minor] Layout C: Properties tab is cramped and hidden state has no cue.**
- Shots: `layout-c-properties-light/dark`, `-2560-*`, `layout-c-*`.
- Region: side bar head, "Active view" line, Project tab.
- What: In the Properties tab the "Active view …" line sits about 9 px under the tab underline (A and B give it about 14 px). It has no pane head and no "…" menu, and the project name row of A and B is also gone. While the Project tab shows, nothing says the Properties tab holds an invalid or changed value. The ✕ in the tree shows only as a row mark.
- Rule broken: Nielsen 6. The pane's spacing differs from A and B (WB-13, "consistency is key", WB-39).
- Change: Give C's tab body the same padding as A and B, and keep the head row with the "…" menu. Put a count or ✕ badge on the Properties tab when its form holds a blocked or changed value.

**[F2 · P2, minor] A and B at 1440: the view tool hints are cut off.**
- Shots: `layout-a-*`, `layout-b-*` at 1440 (and `changes-*`, `problems-*`, `queue-*`, `log-*` and the others on layout B).
- Region: tools strip.
- What: "Drag pans · wheel zo…" and "Drag pans · wheel zooms · R re…" are cut off in both views, so the key hint (REV-273 point 5) the round adds cannot be read. C and the 2560 shots show it whole. The strip also gives modes (Pan, Zoom, Probe) and an action (Reset view) the same bare-text styling, with only Pan outlined, so "Zoom", "Probe" and "Reset view" read as labels, not buttons.
- Rule broken: Nielsen 6 and 1. WB-24 (full keyboard path, discoverable).
- Change: Let the hint wrap or drop to the readout line below at 1440. Separate the actions from the modes with a thin divider, and give the unselected modes a visible edge or hover fill.

## Persona red flags

**Alex (power user, rebinding keys).** The keys list is complete, but Change and Unbind are bare text (the Unbind slot is empty on None rows), so a row shows nothing clickable (F13). The settings nav entry "Appearance and accessibility" wraps to two lines. Alex has no direct route to the changed list's rows in the 4-row panel (F8).

**Jordan (first-timer from a case file).** The start page's three cards share one weight, with no primary action. Import's grey button reads as dead (F7), the selected case is invisible in a long path (F6), and the "Quit" text ("and its page with it") is cryptic (F12).

**Casey (chemist with a blocked build).** The problem line is clear and linked. The status line says "× 1 blocked × 1 problem" for one fault (F11), and the message wraps under the ✕ with no hanging indent. The tree's ✕ has no word (WB-20), only a tooltip.

## Minor observations (all P2/P3, minor)

- **[F4] Stand-in captions** (every layout shot). Both lines under each view share one style: "Under the pointer: …" and "A picture of the trial's render stands in for the view." The second repeats on both views, in the product's voice, and costs about 55 px of view height at 1440. Mark stand-ins once, as a corner chip or a board legend, and leave the readout line alone. Sentence 1 reads as help text, not a readout.
- **[F8] Changed values panel** (`changes-light/dark`, `changes-table-*`, `-2560-*`). The panel is about 220 px high at 1440 and about 175 px at 2560, so 4 of the 7 changed values show and a row is cut at the screen edge. There is no scroll cue. The table's "Default or model's" header is still a clause (WB-52 rules 1 and 2). The Reset column has no header, and "default not set" next to a set value reads backwards. Fix: raise the panel's default height, add a scroll cue or an "n more" row, and use "Default" with a "From model" value where the model supplies it.
- **[F9] Counts beside group names and diamonds** (tree, `rail-folded-*`). "1" is an item count, drawn the same as the changed marks next to it. In the folded strip "1" and the 8 px diamond or ✕ read as one thing. Fix: label the item count ("1 item") or drop it, and give the folded strip a word-state on hover (WB-20).
- **[F10] Wording.** The log reads "queued charged-tube to charge", where decision 14 fixed only the queue to "Build charged-tube, up to the charge stage" (WB-52, WB-40). The queue shows two identical Done rows with no time or ordinal, and an empty right half. The Quit text "The workbench stops, and its page with it" breaks WB-52 rule 2 ("its"). Help repeats "its values" and "their list" in Getting started. Fix: one wording source for the queue and the log, a time and a result link in each queue row, and a plain Quit sentence naming what stops.
- **[F11] Status line and problems** (`rail-folded-*`, `problems-*`). One refusal shows twice in red: "× 1 blocked" and "× 1 problem". The problem message has no hanging indent, so its second line starts under the ✕. Fix: one count for one fault (blocked entry, with the problem count in the tab badge), and indent wrapped lines under the message.
- **[F12] Quit dialog** (`quit-*`). Quit is red with nothing running, and the sentence does not say what is lost. Decision 15's praise of naming running entries is not exercised here, because the fixture has none.
- **[F13] Keys list and the settings nav** (`settings-keys-*`). Change and Unbind are text without edges and sit 175 px right of the chord, detached from it. "Open the boards' map and cut" is a design-round command label shown to the user (`change.diff` line 224). The settings nav wraps "Appearance and accessibility" to two lines. WB-39 rules the window over the tool and is kept.
- **[F14] Dialogs have a fixed height.** Help's Getting started (`help-light`) uses about 40% of a 720 px dialog, and `not-moved-light` leaves 90% of the view area blank, with a "Meso has no tools yet" one-liner in a 280 px properties pane. Fix: size the dialog to its content, and fold the empty properties pane when a suite has no tools.
- **[F15] Radio selection** (`import-case-*`, `new-from-case-*`). The default radio shows a thick accent ring with no filled dot, and the unselected one is a thin grey ring. I could not tell selected from focused. Fix: a filled dot for the selected state, separate from the focus ring (WCAG 1.4.11).
- **[F16] Icons** (rail, tree, folded strip). Physics and Analysis share a near-identical wave glyph, and the Meso glyph is a house. The strip is icon-only (WB-39). WB-22's "icon with text" covers the rail, not the strip. Fix: give Physics a distinct glyph, and tooltip the strip's icons.
- **[F17] Start page** (`start-*`, `start-c-*`). The three cards have equal weight, with no first action. The guided-route banner is wider-spaced from "Begin" than "Begin" is from "Recent". At 2560 the page fills the top left 40% and the rest is empty. The Properties pane open beside it reads "Molecular has no tools yet" with a 280 px pane. Fix: one accent card (New project) and a tighter group spacing.
- **[F18] Raster edges and blur** (2560 layouts, `layout-c-*`). At 2560 the stand-in pictures are upscaled and visibly soft. The cut-plot picture leaves a lighter 85 px band on the right in C (1440) and in B-dark (2560), and the raster's lighter edge shows in dark. Both are stand-in artefacts, but the author reads the frame, so crop the pictures to the view's inner box.
- **[F19] 2560 × 1440 does not change the layout decision.** The chrome stays at 13.5 px type and fixed pane widths, so the three layouts converge: the views balloon to 750 px and wider, and the side panes drop to 10 to 11% of the width. Say so on the boards. Layout A's 1440 pinch (two views of about 410 px) is the only place the layouts differ much.

## Layout notes for prefer / borrow / reject (observations only)

- **A (tree | properties | views):** the panes sit left to right (WB-39 "Pane to the left"). At 1440 the views get about 410 px each and the hints are cut (F2).
- **B (tree | views | properties):** the same view widths as A. The properties sit beside the right view. It reverses WB-39's pane-left ruling, and the board does not say so.
- **C (one side bar):** the views get about 560 px each at 1440. The cost is F3 and the loss of the tree on every edit.

## Questions to consider

Questions skipped: delegated run (this critique ran read-only inside another agent, which the skill allows).

For the caller to put to the author, three prompts the findings suggest:
- If the tree row selected drove the form (F1), would A still lose to C at 1440?
- Does the author want the stand-in captions in the product's voice (F4), or as a board legend only?
- Should the three layouts differ on the 2560 boards at all (F19), or is 1440 the only size that decides?

## All findings

| ID | P | H | Where | What | Fix |
|---|---|---|---|---|---|
| F1 | P1 | 1, 6 | `layout-{a,b,c}-*`, `-2560-*`, `layout-c-properties-*`: tree, properties | No selected or open tree row; properties follow the active view; half of each side pane is blank | One tree-row selection driving the form, same on A, B, C; or label the tree a stand-in |
| F5 | P1 | 4 | `open-project-*`: recent projects | Names wrap mid-word, centred paths, third styling of recents | One recent-project row component, a whole-row button, middle-ellipsis path |
| F6 | P1 | 1, 5 | `open-project`, `new-project`, `new-from-case`, `import-case`, `export`, `start-*`: path boxes | Tail hidden, no chosen row marked in the list, recents break mid-token | Show the tail, mark the chosen row, break at separators |
| F7 | P2 | 4 | `new-project`, `new-from-case`, `import-case` vs `open-project`, `export`: footers | Primary button styling is inconsistent, "Import" under a "New project from a case" title, red Quit with nothing running | Accent fill for the primary action, name it for the title, red only where something is lost |
| F3 | P2 | 6 | `layout-c-properties-*`, `layout-c-*`: side bar | "Active view" about 9 px under the tab underline, no head or menu, no badge on the hidden tab | A and B's padding and head row, a badge on the Properties tab |
| F2 | P2 | 6, 1 | `layout-a-*`, `layout-b-*`, and the boards on layout B at 1440: tools strip | Hints cut off ("wheel zo…", "R re…"); modes and action share one style | Wrap the hint or move it to the readout line, divide actions from modes |
| F4 | P3 | 8 | all layout and board shots: view footers | Two same-style lines, a repeating scaffold caption in the product's voice | Mark stand-ins once as a chip or legend |
| F8 | P2 | 1, 6 | `changes-*`, `changes-table-*`: bottom panel | 4 of 7 changed values visible, no scroll cue, "Default or model's" header, no Reset header | Taller default, a scroll cue or "n more", a plain header |
| F9 | P3 | 4 | tree group rows, `rail-folded-*` | Item count looks like a changed count; strip marks are 8 px with no word | Label or drop the item count, a word on hover |
| F10 | P2 | 4, 2 | `log-*`, `queue-*`, `quit-*`, `help-*` | Log wording differs from the queue's, identical queue rows, "its"/"their" in Quit and Help | One wording source, a time and result link per row, plain sentences (WB-52) |
| F11 | P3 | 1, 9 | `rail-folded-*`, `problems-*`: status line, message | One fault counted twice in red, no hanging indent | One count per fault, indent wrapped lines |
| F12 | P3 | 2, 3 | `quit-*` | Cryptic sentence, red button with nothing running | Say what stops and what is lost |
| F13 | P3 | 7, 2 | `settings-keys-*`: keys list, nav | Change and Unbind read as text, detached from the chord; "Open the boards' map and cut" shown; nav wraps | Button edges, actions next to the chord, drop the board-only command, widen the nav |
| F14 | P3 | 8 | `help-*`, `not-moved-*`: dialogs, empty panes | Fixed-height dialogs with dead space, an empty properties pane for a suite with no tools | Size to content, fold the empty pane |
| F15 | P3 | 1 | `import-case-*`, `new-from-case-*`: radios | Selected radio is a ring with no dot; selected and focused could not be told apart | Filled dot for selected |
| F16 | P3 | 4 | rail, tree, folded strip | Physics and Analysis glyphs near-identical, Meso is a house, strip is icon-only | Distinct Physics glyph, tooltips on the strip |
| F17 | P3 | 8 | `start-*`, `start-c-*` | Three equal cards, uneven group spacing, 60% empty at 2560, empty properties pane | One accent card, tighter spacing |
| F18 | P3 | 8 | 2560 layouts, `layout-c-*`: stand-in pictures | Upscaled and soft, a lighter 85 px band on the right in C, raster edge visible in dark | Crop the pictures to the inner box |
| F19 | P3 | 8 | all `-2560-*` layouts | Chrome fixed, so the three layouts converge at 2560 | State it on the boards |

Counts: P0 0, P1 3 (F1, F5, F6), P2 5 (F2, F3, F7, F8, F10), P3 11.

Detector: 1 hit (side-tab, `frame.css:856`), a ruled false positive (decision 7).

## Shots not read

I read all 26 light shots at 1440 × 900. I also read these shots.
- Dark, 1440: `layout-{a,b,c,c-properties}`, `settings-keys`, `problems`, `start`, `open-project`, `rail-folded`.
- 2560, light: `layout-a`, `layout-c`, `settings`.
- 2560, dark: `layout-b`, `layout-c-properties`, `changes`, `start-c`.

Not read at all:
- Dark 1440: `changes`, `changes-table`, `export`, `help`, `help-glossary`, `import-case`, `log`, `new-from-case`, `new-project`, `not-moved`, `palette`, `palette-query`, `queue`, `quit`, `settings`, `start-c`, `start-first`.
- 2560, layouts: `layout-a-dark`, `layout-b-light`, `layout-c-dark`, `layout-c-properties-light`.
- 2560, boards (both schemes unless noted): `changes-table`, `export`, `help`, `help-glossary`, `import-case`, `log`, `new-from-case`, `new-project`, `not-moved`, `open-project`, `palette`, `palette-query`, `problems`, `queue`, `quit`, `rail-folded`, `start`, `start-first`, and the remaining schemes of `changes`, `settings`, `settings-keys` and `start-c`.

Findings about dark and 2560 rendering of the unread boards are inferred from the shots I did read. I assumed each light and dark pair is structurally identical, and the shots I compared were.

Not checked: keyboard order and focus, screen-reader names, and any contrast or target value, since `index.json` holds none and I measured none.

Paths: render folder `/tmp/claude-0/s/363926503685/scratchpad/gui-render/workbench-r4/`; design system `/home/user/nanopnp/docs/design/workbench.md` and `/home/user/nanopnp/docs/design/tokens.css`; changed CSS `/home/user/nanopnp/web/src/frame/frame.css`.
