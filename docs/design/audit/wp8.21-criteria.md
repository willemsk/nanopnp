# The criteria's walk: WCAG 2.2 A and AA over the shared views' second pass

This walks WCAG 2.2's 31 A and 24 AA criteria over what WP8.21 changes in the shared views (K4; QR-16; the Phase 8
plan's criterion 4; the plan's D11, item 12): the map's readout of the value under the pointer, its *Ruler* (R), *Move*
(M) and *Clear marks*, the middle button's pan, and each colour bar's section of the properties pane with its ends as
buttons; the plot's zoom box, *Pan*, wheel, *Zoom in*, *Zoom out* and *Fit*, its kept ranges typed in the properties,
and its key's entries hiding a series; the table's sort by a column's head and its groups folded; the molecule's one
strip, *Front*, *Top (cis)*, *Bottom (trans)*, *Orthographic*, *Focus picked*, and its empty sentence; *Link* on a map
and a molecule; and the copies (CSV, LaTeX) and pictures (PNG, SVG). 39 pass, none fails and 16 are not applicable, so
K4 is met: A 22 pass and 9 not applicable, no fail; AA 17 pass and 7 not applicable, no fail. The shared views were
walked first by WP8.05 ([its walk](wp8.05-criteria.md)) and the frame last by WP8.20 ([its walk](wp8.20-criteria.md));
a row here judges what WP8.21 changes, and says where it rests on theirs.

The measures and the walk found two faults a small edit fixes, each fixed at `2cedc60c` and measured again after.
2.4.11: a column's head is a button in a sticky cell, and Chromium left one taking the focus partly outside the
scrolled table, its middle under the area's edge, in Molecular's *Titratable groups* ("Kind", under the dock's
handle) and Study's *Rungs* ("Steps", under the pane's separator) on Shift+Tab, K3's regions' walk failing in both
files in both themes; the table now scrolls a focused head's or group's button into view along the row, its ring kept
inside (`web/plugins/views/table/view.ts:466-476`). 4.1.3: *Copy CSV* and *Copy LaTeX* of a plot, a table and the
equations said *Copied*, or the browser's refusal, only in the tooltip, which is hidden from assistive technology; a
polite `status` in the view now says "Copied." or the refusal (`web/plugins/views/chrome.ts:215-235`).

The measures also corrected one of their own: K11 counted a strip's separator, a static rule between groups of tools
(WAI-ARIA 1.2's `separator` inside a `toolbar`, no value, no tab stop), as a splitter of the dock, and so read six of
seven files unmet; it now counts the dock's separators alone (`.claude/scripts/gui/kit.cjs`'s `dockAria`), and every
file meets it.

One look fails no criterion and goes to the digest: *Colours from* above *Colours to*, "100" over "49.97" mV, is taken
as typed, the bar's ends reversed and the map drawn in one colour, with no refusal. No criterion applies, since no
error is detected (3.3.1, 3.3.3), and WB-111 does not say what an inverted range draws.

The walk read the measures of the `RUN` at `07a1eedc` ([`wp8.21.json`](wp8.21.json)): K1, axe-core, 0 of 222 runs
failing over the 111 states of the seven states files in both themes; K2, 0 of 444; K3, 154 of 154 key actions in
each theme; K11 and the regions' walk as above, met in every file once fixed (`--only k3,k11` over Molecular and Study,
`--only k11` over the others); C3 met, the hover's 20 values equal to `field_at`'s; C1, C2, K7, P1 to P3 met. K1 and K2
were not measured again after `2cedc60c`, which add a scroll and a hidden status and draw nothing new.
The walk drove the workbench with Playwright 1.65.2 (Python) and Chromium 158.0.8127.88 on SwiftShader, on a server of
the state `solved` with the gallery, at 1440 × 900, 900 × 800, 720 × 450 (1440 × 900 at 200 %) and 320 × 256 (1280 ×
1024 at 400 %), in the light theme, the dark one read from K1 to K3 and the shots, and under the criterion's text
spacing, with every `status`, `alert` and `aria-live` region read after each action. The file:line evidence is this
step's, under `web/plugins/views/` unless it names another root. No person with a screen reader has tried the views.

| Criterion | Level | Result | Evidence |
|---|---|---|---|
| 1.1.1 Non-text Content | A | pass | K1: no `image-alt`, `svg-img-alt`, `role-img-alt` or `button-name` violation in 222 runs. Every new tool is an icon hidden from assistive technology and named by its label (`chrome.ts:84-93`): the map's "Ruler", "Move", "Clear marks", "Link", "Save PNG"; the plot's "Zoom box", "Pan", "Copy CSV", "Save SVG"; the molecule's "Front", "Top (cis)", "Bottom (trans)", "Orthographic", "Focus picked". A sort's ▲ or ▼ is drawn by CSS, the state in `aria-sort`; a fold's ▸ likewise, the state in `aria-expanded`. |
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | not applicable | No audio or video. |
| 1.2.2 Captions (Prerecorded) | A | not applicable | No audio. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | not applicable | No video. |
| 1.2.4 Captions (Live) | AA | not applicable | No live audio. |
| 1.2.5 Audio Description (Prerecorded) | AA | not applicable | No video. |
| 1.3.1 Info and Relationships | A | pass | K1, 0 of 222 runs failing. Each strip is a `toolbar` named for its view, "Map tools", its groups split by a `separator` of vertical orientation (`chrome.ts:111-125`). A column's head is a `th scope="col"` holding its button, the sort in `aria-sort` (`table/view.ts:403-404`); a group's header a `th scope="rowgroup"` whose button is `aria-expanded` (`table/view.ts:230-238`). A bar's section in the properties is headed "Colours of potential φ", its boxes labelled and described, "Values beyond the range take its end's colour." The empty molecule's sentence is a paragraph in the view, the canvas hidden (`molecule/view.ts:280-284`). |
| 1.3.2 Meaningful Sequence | A | pass | Each view reads strip, body, readout, as before (`chrome.ts:401-412`); a bar's ends follow the plot they colour; the properties' bar sections follow the layers. |
| 1.3.3 Sensory Characteristics | A | pass | The words name what to do, not where: "The ruler's first end at the centre: arrows move it, Enter sets it, Escape leaves.", "Move (M): the next click moves the chosen mark there", "Top (cis): along the axis from the cis side". |
| 1.3.4 Orientation | AA | pass | Nothing locks an orientation; the strips wrap with the view's width (walk). |
| 1.3.5 Identify Input Purpose | AA | not applicable | No field asks about the user: colour ranges, axis ranges and the filter. |
| 1.4.1 Use of Color | A | pass | A pressed tool is `aria-pressed` and drawn with an accent edge and fill (K2's selected markers); a sort says its way by ▲ or ▼; a log bar's end marked ≤ or ≥ in its text (WB-111). The ruler's result is text in the readout, "Ruler: Δr = 0.5 nm, Δz = 0 nm, distance 0.5 nm.", not only its line. |
| 1.4.2 Audio Control | A | not applicable | No audio. |
| 1.4.3 Contrast (Minimum) | AA | pass | K2: no text under 4.5:1 in 444 runs over the 111 states, both themes and densities, the hover, ruler, log bar, zoomed plot, sorted table and molecule states among them. A mark's text on the map, the ruler's "0.5 nm", is the plot's ink over a 3 px halo of the plot's ground (`map/map.css:320-327`), K2's plot ink. |
| 1.4.4 Resize Text | AA | pass | Walk at 720 × 450 with the map, the cut's plot, the table and the molecule: the page 720 px wide, no text past its edges; the plot's and the molecule's strips wrap to two lines. |
| 1.4.5 Images of Text | AA | pass | The icons stand for no text but their names; the bars' numbers, ticks and the readout are text. A saved PNG is the user's picture, its SVG twin text. |
| 1.4.10 Reflow | AA | pass | Walk at 320 × 256: the page 320 px wide; the map's strip on two lines, the plot's on three, the molecule's on five, none past the page; the table scrolls within its region, two-dimensional content the criterion excepts. |
| 1.4.11 Non-text Contrast | AA | pass | K2: no control edge, focus ring, selected marker or colour bar under 3:1 in 444 runs; at `5b7dcf2d` a bar's ends became buttons 24 px tall. |
| 1.4.12 Text Spacing | AA | pass | Walk at 1440 × 900 and 900 × 800 with the criterion's spacing over the map, the plot, the table and the molecule, and the properties' bar and axis sections: no text past its box or the page, no strip past its view. |
| 1.4.13 Content on Hover or Focus | AA | pass | A tool's tooltip shows on hover after 300 ms and at once on the keyboard's focus, stays while the pointer is over it, and Escape hides it with the focus kept (walk: "Ruler (R): two clicks measure between them", hidden on Escape; `chrome.ts:26-29,151-157`). The readout is a line of the view, not over content (WP8.05's row). |
| 2.1.1 Keyboard | A | pass | K3: 154 of 154 key actions in each theme over the seven files, the views' 29 among them. Walk: R starts the ruler at the centre, the arrows move an end, Shift by 0.1 nm, Enter sets it; *Clear marks* by the strip's arrows and Enter; a bar's end button by Enter moves the focus to its box; the plot's +, − and 0 zoom and fit, its ranges typed, a series hidden by its toggle under *Series*; a head sorts and a group folds by Enter; the molecule's presets by the strip. |
| 2.1.2 No Keyboard Trap | A | pass | K3: Tab and Shift+Tab reach the six regions in every file. The ruler's keys and Escape leave the map's application with Tab. |
| 2.1.4 Character Key Shortcuts | A | pass | R, M, P, C, +, − and 0 act only while the map or the plot, an `application`, holds the focus (`map/view.ts`, `plot/view.ts:768-774`); elsewhere a letter is typed. |
| 2.2.1 Timing Adjustable | A | not applicable | No time limit; *Copied* stays two seconds in the tooltip and stands in the status. |
| 2.2.2 Pause, Stop, Hide | A | pass | The molecule's preset moves for under a second and stops; nothing else moves on its own. |
| 2.3.1 Three Flashes or Below Threshold | A | pass | *Save PNG* of a dark map shows its light drawing for about one frame (item 6's outcome): one change, not three in a second. |
| 2.4.1 Bypass Blocks | A | pass | Each strip is one Tab stop (item 3); the frame's landmarks stand (WP8.20's row). |
| 2.4.2 Page Titled | A | pass | The frame's title stands (WP8.04's row). |
| 2.4.3 Focus Order | A | pass | K3: the regions reached in order both ways. A bar's end button gives the focus to its box, "Colours to" (`map/view.ts:1683`); the table keeps a sort's and a fold's focus on its button; *Clear marks* keeps it. |
| 2.4.4 Link Purpose (In Context) | A | not applicable | No new link: *Link* is a toggle button, `aria-pressed`. |
| 2.4.5 Multiple Ways | AA | not applicable | One page. |
| 2.4.6 Headings and Labels | AA | pass | The bars' sections say what they colour, "Colours of potential φ", "Colours of cells' value"; the plot's ranges "bias (mV), from"; a head's title "Sort by Order: ascending, descending, then as read" (`table/view.ts:172`). |
| 2.4.7 Focus Visible | AA | pass | K3: each action's focus ringed, none unringed over the regions' walk in any file once fixed; a head's button and a fold's draw a 2 px ring 1 px off them. |
| 2.4.11 Focus Not Obscured (Minimum) | AA | pass | K3: after each action and over the regions' walk the focus is topmost at its middle in every file. Fixed at `2cedc60c`: a head's button taking the focus stood half outside the scrolled table (above); walked again, Study's "Steps" stands at the table's edge, 4 px in, topmost. |
| 2.5.1 Pointer Gestures | A | pass | No path or multipoint gesture: the ruler is two clicks, *Move* a click, the zoom box a drag with buttons beside it. |
| 2.5.2 Pointer Cancellation | A | pass | The strip's buttons act on the click; a map's click places or moves on the release, a middle press alone is never a click (item 5's outcome). |
| 2.5.3 Label in Name | A | pass | K1's `label-content-name-mismatch` passes in 222 runs. A bar's end, shown "≥ 49.97 mV", is named "≥ 49.97 mV: Colours to" (`map/furniture.ts:567`); a head's name is its text. |
| 2.5.4 Motion Actuation | A | not applicable | Nothing answers device motion. |
| 2.5.7 Dragging Movements | AA | pass | The plot's zoom box has *Zoom in*, *Zoom out* and the ranges typed; its pan the ranges typed; the map's pan a click with *Pan* (its tooltip "a click centres it there"); the ruler is two clicks and *Move* one, no drag. |
| 2.5.8 Target Size (Minimum) | AA | pass | K2: no target under 24 × 24 px in 444 runs; each tool 24 × 24, a bar's end 291 × 24 (walk), a head's button 24 px tall. |
| 3.1.1 Language of Page | A | pass | The frame's `lang="en"` stands (WP8.04's row). |
| 3.1.2 Language of Parts | AA | pass | All text is English; CSV, LaTeX, PNG, SVG, cis and trans are names. |
| 3.2.1 On Focus | A | pass | A tool's focus shows its tooltip, no change of context. |
| 3.2.2 On Input | A | pass | A colour map or a scale chosen redraws the map, a change of content; a range typed writes on Enter or leaving its box (walk). |
| 3.2.3 Consistent Navigation | AA | not applicable | One page. |
| 3.2.4 Consistent Identification | AA | not applicable | One page. Within it the tools keep one name and icon in every view: "Zoom in", "Fit", "Link", "Save PNG". |
| 3.2.6 Consistent Help | A | not applicable | One page. |
| 3.3.1 Error Identification | A | pass | A range typed as "abc" is refused at its box, an `alert`: "Write a number, as 2.5 or 1e-3." (walk). A log scale's low end at or below zero is the least value above zero (WB-111), shown in the box. |
| 3.3.2 Labels or Instructions | A | pass | Each box is labelled with its unit, "Colours from", "mV", and described; the ruler's keys are said as it starts. |
| 3.3.3 Error Suggestion | AA | pass | The refusal says what to write, "as 2.5 or 1e-3". |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | pass | *Clear marks* removes the probes and cuts placed on the view, held by the server in memory, not the project's files (`src/nanopnp/gui/workbench/suites/continuum.py:396-404`); a reset restores a bar's own range. |
| 3.3.7 Redundant Entry | A | not applicable | No process of steps. |
| 3.3.8 Accessible Authentication (Minimum) | AA | not applicable | No authentication. |
| 4.1.2 Name, Role, Value | A | pass | K1: no violation in 222 runs. K11: every file's tabs wired and separators whole. The toggles carry `aria-pressed` ("Ruler", "Zoom box", "Orthographic", "Link"), the tools their `aria-keyshortcuts` ("R", "ArrowLeft"), a disabled *Move* and *Focus picked* `disabled`; `aria-sort` and `aria-expanded` as above. |
| 4.1.3 Status Messages | AA | pass | The readout, a polite `status`, says the value under the pointer, "r = 8.54 nm, z = 0.00 nm, 24.83 mV", the ruler's steps and result, "The marks are cleared.", "Linked: linked maps share the view last moved.", "Unlinked." (`map/view.ts:811,872,889,1025`). Fixed at `2cedc60c`: a copy's *Copied* was in the hidden tooltip alone; a `status` in the view now says it (above). |
