# Code review wp0.1299: Warm colours and an accent setting, the plan's review

2027-01-01 · PR #1299 (`plan/warm-colours-accent-setting`), head `dd4188b01` · scope: the plan
[`records/plans/standalone/wp0.1299-warm-colours-accent-setting.md`](../plans/standalone/wp0.1299-warm-colours-accent-setting.md)
and what was committed with it (CON-09's NOTE on a font, VER-159, Appendix A's rows, the ruling record and the
hand-off), against the code, `SPECIFICATION.md`, RUL-0.1299-1 to RUL-0.1299-4 and `np-plan/wp.md` · reviewer: the main
session of `/np-carry`, `code-review` at high on the landed head, reporting only (RUL-p855-1); the fixes by a fresh
`np-planner`, Fable 5.2 at high · status: completed.

Checks run by the fixer: each finding read against the code at the head (`map/words.ts`, `map/acts.ts`, `map/draw.ts`,
`state.ts`, `main.tsx`, `theme.py`, the frame's `views.py`, `shown.py` and `settings.py`, `frame.css`, `host.css`,
`views.css`, every other rule that fills with `--bg` or `--panel`, `shoot.cjs`, `kit.cjs`, `render_workbench.py`,
`design_md.py`, `test_gui_server.py`, `test_gui_selftest.py`, `page.ts` and `map.test.ts`). Each contrast that a finding
or a fix names was computed again by WCAG 2.2's formula. The computed value of a `color-mix` was read in Chrome. The new
pattern of `isNumber` was tried on the 495 lines of the recorded answers. No test was run and no code was changed. The
land gates the tree.

## Findings

All nineteen hold, and none was refuted. "P" is the plan, its lines those of the reviewed head.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | P:191 | A map saved under a user's own dark theme came out as pale lines on white | Fixed: `inLight` also takes `data-user-theme` off while it reads and paints, and puts it back, so a saved map takes the shipped light colours under any theme, as a saved plot does (D2, item 1). The test's third case is a theme that sets every dark colour, and it also asserts the light ink in the axes' margin. On white the dark colours give 1.20:1 to 2.41:1, as the finding says |
| 2 | Important | P:149 | `checkPage` cannot read the glass, so K2 would measure a dialog on the scrim | Fixed by the first way: item 6 has `parse` read `color(srgb r g b)` and `color(srgb r g b / a)`. Chrome gave `color(srgb 0.980392 0.976471 0.960784 / 0.92)` for the glass, and no alpha for an opaque mix. The scrim is `#b6b5b1`, 3.40:1 and 2.46:1 |
| 3 | Important | P:246 | The mask of a row's menu and the line's mask under a pane's head were not named | Fixed: *Grounding* has the three masks of `frame.css`. The row's takes `--bg` at rest and an opaque mix under the pointer, and the rail's gradient takes `--bg`. The route's keeps `--panel`, because its card stays opaque (finding 14) |
| 4 | Important | P:142 | A borderless button lost its hover, and so did one in an even row | Fixed, and every such rule is now named: the seven of `frame.css` and the sixteen of the other sheets, each with what it takes. A fill under the pointer is `--hover`, 8% of the ink, and the even row's counter-rule goes |
| 5 | Important | P:251 | A pressed tool's only marker was a fill at 1.05:1 to 1.37:1 | Fixed: a pressed tool takes `border-bottom: 2px solid var(--accent)`, 5.50:1 or more in each theme with each accent. A tool whose menu is open takes its edge, as under the pointer |
| 6 | Important | P:73 | Eight states files were measured, and the kit has nine | Fixed in criterion 5, D9, item 8 and the verification row, each naming `gallery/views.states.json` |
| 7 | Important | P:97 | A theme that sets `accent` alone was drawn half in amber, with the setting held | Fixed by the first way, with no question: RUL-0.1299-3 says that such a theme's own accent is drawn, and amber's four other colours are not its own. `ThemeView` gains `accent`; the page leaves `data-accent` off and the server lays the theme over violet (D4, item 2). A Tier 1 case writes such a theme by hand |
| 8 | Important | P:169 | The CON-09 test would not open the fonts' folder | Fixed: item 4 adds `"fonts"` to the test's parameters and names the file; *Grounding* and the row say what the test does |
| 9 | Important | P:306 | The installation's licence notice had no row for the fonts | Fixed: item 4 names `THIRD-PARTY-LICENSES.md`, with a row for each family. Its tests ask for a row of each Python payload alone |
| 10 | Important | P:239 | `isNumber` missed a bare angle and took a range | Fixed: a new pattern, which matches 172 of the 495 recorded lines and none of the ranges, lists or sentences. The old one also took a version, `3.5.1`. `form.test.ts` has fourteen texts from the recorded forms |
| 11 | Important | P:355 | No row checked that a user's theme's own accent is drawn | Fixed, as finding 7 changed it: `settings.test.ts` asserts, under amber and on each base, that a theme with `accent` leaves the root without `data-accent` and draws its own, and that one with `warn` alone keeps amber and draws its own `warn`, which is the case that rests on the rules' order |
| 12 | Nit | P:340 | Item 14's `MARKS` would wait for the author | Fixed by the second way: the item hands back no `MARKS`. It collects only rows that its prompt carries, which the main session has once the author says that the marks are in |
| 13 | Nit | P:316 | `DESIGN.md` could go stale in part 1 | Fixed: items 4, 5 and 6 name `DESIGN.md` and `design_md.py --check` |
| 14 | Nit | P:256 | Three floating surfaces had no decision | Fixed: the info box takes the glass, the route's card the float tokens without it, and the drawer the panes' ground with the float edge and shadow |
| 15 | Nit | P:194 | Two neutral greys were neither changed nor kept | Fixed: the map's receding grey becomes `#cfcbc1` and `#43454c`, which keep its step from the ground. `NEUTRAL` stays, because it is also the default tint of a layer in the project's file (D7) |
| 16 | Nit | P:196 | The *before* render held none of the parts to compare | Fixed: item 1 shoots eight states of six states files with `--kit … --shots` before its first edit, and item 9 names each card's earlier shot |
| 17 | Nit | P:180 | The ratios in the tokens' comments would be wrong | Fixed: items 1 and 2 measure each again and build `DESIGN.md`. The finding's three figures are right: 4.81, 4.49 and 4.21 |
| 18 | Nit | P:352 | The test of VER-159 (e) did not check the order | Fixed: a test file of its own holds the fonts' loading. With the store's first reads answered, it asserts that the page shows no suite, mounts no view and is not ready, then lets the fonts load |
| 19 | Nit | `specification/03-requirements.md`:642 | CON-09's NOTE on a font cited a ruling that names no licence | Fixed by the first way: the NOTE cites the plan's D8, the ruling's row no longer lists it, D8 says that no ruling names the licence, and the In brief puts it to the author as the second choice made for them |

Fix commit: `docs: WP0.1299 implementation plan, review fixes`, which adds this report.

## What the fixes found besides

- **A mark at rest.** The plan gave each mark of `--bg` the colour `--panel`. A switch's track stands in a dialog too,
  which keeps `--panel`, so the mark would vanish there. Marks at rest take `--tint`, 4% of the ink, which stands
  1.08:1 from either ground, as `--bg` does from `--panel` today. The least contrast of text on either fill is 4.61:1.
- **The tab in front.** `checkPage` reads a top border before any other, so a tab keeps no border but the accent's one
  under the tab in front.
- **A colour mix without alpha.** Once `parse` reads `color(srgb …)`, K2 also measures the fills that it passes over
  today, as `.np-First[data-over] > .np-FirstDrop`. Item 8 fixes what that shows.
- **Whole surfaces.** `.np-Assistant`, `.np-sent` and `.np-library-matrix` fill a column or a view with `--panel`, and
  are named with the panes.

## Not asked

Two fixes change what a user sees and went to no question, under the author's instruction to run the package
autonomously, which the plan quotes. A saved map now takes the light colours under a theme of the user's own (finding
1), as WB-26 asks. The licence of the fonts (finding 19) is told in the In brief and in the summary. Neither changes an
answer that the author gave, and both can be undone.

## The words

The plan holds about 6,800 words, against 4,800 at the reviewed head. What was added is a check that a finding asked
for, a rule that it found unnamed, or a fact that a fix rests on. So they stay (RUL-p988-3).
