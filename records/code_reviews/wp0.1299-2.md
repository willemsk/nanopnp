# Code review wp0.1299-2: Warm colours and an accent setting, part 1, the package's review

2027-01-02 · PR #1301, base `b6ad2ff7`, head `8a71763d` · scope: `git diff b6ad2ff7...8a71763d`, items 1 to 10 of the plan
[`records/plans/standalone/wp0.1299-warm-colours-accent-setting.md`](../plans/standalone/wp0.1299-warm-colours-accent-setting.md),
against VER-159, VER-102 (e) and (x), VER-103 (x), VER-126 (l), QR-16, CON-09 and its NOTE on a font, WB-20, WB-21, WB-24,
WB-26, WB-27, WB-171, WB-172, RUL-0.1299-1 to RUL-0.1299-4 and REV-15.03-2 · reviewer: `np-reviewer`, Opus 5.6, with the
`/code-review` hunt's nine leads · status: completed. The plan's review is [`wp0.1299.md`](wp0.1299.md).

Checks run: the Python, TypeScript and style sheets' diffs read against the plan's decisions; the recorded answers and the
round's records by their list alone. With the fixes, these passed: `web/tests/frame/{fonts,layout,undo,assistant,robust}.test.ts`,
`web/tests/views/{plot,map}.test.ts`, `test_gui_theme_colours.py`, `test_gui_settings.py`, `test_gui_frame_side.py`, the
CON-09 tests of `test_gui_server.py`, `test_file_sizes.py` and `test_fixed_waits.py`. The tests of findings 1, 3 and 7 were
also run on the reviewed head's sources and failed there. A throwaway component test, not kept, dragged a tab and pressed a
tool. No browser suite, no gate, no measure of K1, K2 or `cut`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 9 are the hunt's leads, all confirmed; 10 to 13 are the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/src/frame/frame.css:1433`; specification axis (WB-172) | The front tab's marker moved to its bottom edge, but the rule that greys an inactive area's tab still set the top one, so every area's front tab was marked in the accent | Fixed: the rule sets `border-bottom-color`. The test of *Next group* in `layout.test.ts` compares the two markers |
| 2 | Important | `web/src/host.css:48`; standards axis (WB-172) | A tab had no ground while it was dragged, so its name was drawn over what lay beneath | Fixed: `--panel` in the bar and on the floating copy, which also has the float's edge and shadow. It has no test of its own; the throwaway test read the copy's ground as opaque |
| 3 | Important | `web/plugins/views/plot/view.ts:246`; specification axis (WB-21, VER-103 (x)) | A plot's PNG was drawn from an SVG, which reaches no font of the page, so its text fell back to the system's font where Inter is not installed | Fixed for the PNG: the SVG carries Inter as a `data:` address while the PNG is drawn. VER-103 (x) says so. Its test serves another font in Inter's place, so it does not pass because the host has Inter. For the SVG, see finding 13 |
| 4 | Important | `web/src/frame/frame.css:2219`; standards axis | At 8 px the corners of a 16 px check box made it a circle, as a radio button is | Fixed: 4 px of its own |
| 5 | Nit | `web/src/frame/frame.css:861`; specification axis (WB-172) | Two lines stood above the open bottom panel | Fixed: the panel has no top border after its separator. Folded, it keeps it |
| 6 | Nit | `web/plugins/views/views.css:145`; standards axis | A pressed tool was 25 px high and another 24, so a press could move the canvas | Fixed: 2 px of padding at its foot. A tool and the strip kept 24 and 36 px over a press |
| 7 | Nit | `web/src/platform/fonts.ts:8`; specification axis (VER-159 (e)) | JetBrains Mono Medium was loaded at its first use and not before the page draws | Fixed: each of the four faces is loaded. VER-159 (e) and its test ask for each face |
| 8 | Nit | `web/src/frame/BottomPanel.tsx:497`; specification axis (WB-21) | A changed value that is a word or a path, as *pnp-ns*, was set in the monospace | Fixed: a component `Value` sets one in it only where `isNumber` holds |
| 9 | Nit | `web/plugins/views/map/words.ts:314`; specification axis (WB-27, VER-103 (x)) | A map saved under amber keeps amber for what it draws in the accent, which the clauses did not say | Fixed in the words. The plan decides the behaviour in item 1 ("`data-accent` stays as the page has it"), so the code stays, and WB-27 and VER-103 (x) now say it. **For the author to know:** the plan's *In brief* says that no saved file changes, and a contour saved under amber is amber. Taking `data-accent` off in `inLight` is three lines, if that is not wanted |
| 10 | Nit | `web/src/frame/BottomPanel.tsx:159`, `web/src/frame/assistant/Cards.tsx:234`; specification axis (WB-21) | *continuation step 2 of 5* in the queue, and a card's values such as *not set*, were in the monospace too | Fixed, as finding 8 |
| 11 | Nit | `docs/design/workbench.md:602`; specification axis (WB-172) | The row said that every other button without a frame draws an edge under the pointer. A tab's close mark and menu, and an icon in a view's body, take the fill alone | Fixed: the row names the buttons that draw it |
| 12 | Minor | `web/tests/views/map.test.ts:1900`; specification axis (VER-103 (x)) | The plan's *Verification* asks for the saved map's white corner in three cases, and the test had no amber | Fixed: the amber case |
| 13 | Doubt | `web/plugins/views/plot/view.ts:246`; specification axis (WB-21) | A plot's SVG names Inter but does not carry it, so a program on a machine without Inter draws the next font of the list | **Left to the author**, because it is a choice of what the file is. *Recommendation:* keep it. The font would add about 470 kB to each file, and a drawing program that edits the SVG does not read a font from it |

## Checked and found true

- **The length of a dash in `map.test.ts` (VER-142 (n)).** The change is sound. A dash's end that falls
  within a pixel leaves no pixel of whole colour there, so a count of whole pixels came out up to 2 px short, by where the
  dash happened to fall. A count of the pixels covered by half is right to within 1 px wherever it falls. The tolerance, under
  2 px, is the same, and it now lies evenly about the dash's true length: a dash about 1 px too short could fail before and
  passes now, and one 2 to 3 px too long could pass before and fails now. The whole
  colour is still asked for: a solid line in each of 40 rows, and a dashed one in the row in which its casing is measured.
- **The order of the accent's blocks.** Amber's dark blocks have one attribute more than the dark theme's, so they win in
  each of the four cases, a light theme chosen on a dark system included. A theme of the user's own comes later in the head
  and wins for what it sets.
- **The held setting.** A theme that is deleted, or whose `accent` is no colour, holds nothing. The server refuses the write
  as the page shows it.
- **The window's picture (VER-103 (y)).** SnapDOM 3.11.0 embeds the web fonts that the page uses by default, so this picture
  has not finding 3's fault.
- **CON-09.** Each file's sha256 stands in the notice, the licence texts ship, and `THIRD-PARTY-LICENSES.md` has a row for
  each family.
- **The colours (VER-159 (a) to (d)).** The formulas of WCAG 2.2 and OKLab and the three matrices are as published and as the
  plan gives them. The test finds each block by its opener with its brace, so amber's is not read as the dark one's.
- **The test scope (§8.2.13 N1).** No test is dropped: a clause or the plan's table names each new one.
- **The texts (`np-voice`).** *Accent colour*, its line and *Set by your theme.* are in the voice and say what the code does.

## What a shown screen shows otherwise

The round's pictures were taken before the fixes. A screen now differs in the line above the open bottom panel, the corners
of a check box, the front tab of an inactive area, and the typeface of a changed value that is a word. The guide's pictures
of part 2 are to be taken on a build that holds the fixes.
