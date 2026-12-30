# Code review wp0.1201: the screen items with no owning phase, the plan's review

2026-12-30 · PR #1201 (`plan/screen-items`), head `238b2b0d3` · scope: the plan
[`records/plans/standalone/wp0.1201-screen-items.md`](../plans/standalone/wp0.1201-screen-items.md) and its amendments
(VER-142 in §7.2, Appendix A's rows, the ruling record, REV-8.19-6 and REV-0.1201-1), against `SPECIFICATION.md`,
RUL-0.1201-1 to RUL-0.1201-3, RUL-0.1151-10, RUL-8.09-4, the design document's WB rows and `np-plan/wp.md` · reviewer:
the main session of `/np-carry`, `code-review` at medium on the landed head with minor and older findings kept,
reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.6 at `xhigh`, chosen for this follow-up ·
status: completed.

Checks run by the fixer: each finding read against the code at `238b2b0d3` (`V/map/draw.ts`, `words.ts` and
`furniture.ts`; `docs/design/tokens.css`; `web/src/platform/workspace.ts`, `dock.ts` and `commands.ts`;
`F/layouts.ts`, `selecting.ts`, `commands.ts`, `ViewArea.tsx`, `Rail.tsx`, `Properties.tsx` and `RowStates.tsx`;
`web/plugins/analysis/index.ts` and `web/plugins/study/map.ts`; `W/plane/{view,layers,region,drawing}.py`,
`W/molview/drawing.py`, `W/meso/{map,atoms}.py`, `W/layers.py`, `W/builds.py`, `W/fields.py`, `W/glossary.py`,
`W/map.py` and `W/study/runs.py`; `src/nanopnp/gui/workbench/scenes/{models,plane,maps,tables}.py`;
`S/molecular/{form,scenes}.py`, `S/meso/{form,shown}.py`, `S/{continuum,physics,study}/form.py`, `S/served.py` and
`S/analysis/{words,tree,forms,marks,writes,side}.py`; `io/store.py`; `tests/gui/gui_record.py` and the component tests
that the plan names). `F`, `S`, `V` and `W` are the plan's own short names for folders. The contrast of each line that
Meso draws was computed from the tokens and the two colour tables, in both themes. The source of `@lumino/widgets`
2.11.0 was read, and a dock of two areas was driven in Chromium outside the repository: eight drags of a tab, and one
view moved back. No test, no gate and no solve. "P" is the plan, its lines those of the reviewed head.

## Findings

All twelve hold; none was refuted. Findings 1, 3, 7 and 10 are fixed otherwise than proposed.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | P:101; D9; VER-142 (n) | A casing in the ground's colour does not bring every line to 3:1. Confirmed: in the light theme, 8 to 19 % of viridis' colours and 10 to 24 % of the diverging map's stay under 3, by the line's role, the lowest at 2.43. In the dark theme up to 10 % do | Fixed otherwise. The proposed casing in the ink is worse, since it leaves 14 to 47 % under 3 and falls to 1.20. The contours hold because their two colours stand at least 9:1 apart. A line over a picture now follows that rule: the casing stays the ground's, and the role's colour is moved towards the ink until it stands 9:1 from it, in the drawing and in the key (D9, item 10). By computation every line then has 3.0 or more on every colour of both maps. VER-142 (n) asks for the 9:1. The plan had also not said how Meso's lines are told from Analysis', which the server now marks |
| 2 | Important | P:204; D3 | `widened` gave an area of the column to the wide area that holds its shown view, so a view moved to an earlier area took the source's place. Confirmed: `moveToNext` wraps to the first area, and the moved view is the one shown | Fixed: an area is known by its tab bar and not by its views. Lumino keeps the bar through every change but a new laying, which the drive in Chromium also showed, so the moved view changes no area's place (*The stacked arrangement*). VER-142 (h) and its row test the move back, on the finding's own case |
| 3 | Important | P:95; D3 | *Lay out as tiles* runs the command that D3 holds, and would stop at its second view. Confirmed: `commands.execute` throws and `layOutBy` logs it | Fixed otherwise, in the host and not in the plugin. The plugin interface and the guide let any plugin's layout run *Split right*, so each layout runs as in a wide window and then stands one area under another (D3, item 4). The author's hold on *Split right* stands for the user. VER-142 (h) tests the tiles at 700 px |
| 4 | Important | P:95; D3 | A tab dragged to an area's side would still stand two areas side by side. Confirmed in Chromium: each of four drops near a side did, on a dock like the workbench's | Fixed: while narrow a drag is placed by its height alone, and the overlay shows the same (D3, item 4). In the same drive, none of the four drops did. VER-142 (h) and its row test both sides |
| 5 | Important | P:103; D11 | The new distance would also move Molecular's *Orientation* and cut views. Confirmed: one line places both, and Molecular hands it a `Membrane` | Fixed: the new factor is for a `SideView`, which Meso alone gives, and Molecular keeps 2.5 (D11, item 10). A camera test on each side holds its distance |
| 6 | Important | P:355; VER-142 (a) | *Built* comes from the store's `created_at` and not from a file's time. Confirmed in `stage_records` | Fixed: the row compares *Built* with the stored stage's own `created_at`, through the helper `recorded` that the three side tests already call. The clause was right as it stood: it asks *Built* for the form of a run's time, not for its value |
| 7 | Important | P:97; D4 | The map from case path to term reaches neither *Registration residues* nor *Layer*. Confirmed | Fixed for the first: its field hands its own term over, and VER-142 (c) covers it, with every term that a recorded form holds. *Layer* takes no term, for the reason of finding 10: its entry was *Deployed charge*, which is one of the three pictures that the box offers. Its help names all three and marks that one. The plan had also not named the four forms that set the term |
| 8 | Important | P:120; D2 | A hidden layer would still drive the colour bar. Confirmed in both suites | Fixed: each of the two scenes reads the shown layers alone, so that neither the bar nor the colourings meet a hidden one (item 6). VER-142 (b) asks for it in both |
| 9 | Nit | P:360; D14 | No row checked the three places that show a tool's mark. Confirmed | Fixed: VER-142 (o), new, with its row over the tree, the map and the footer |
| 10 | Nit | P:227; D4 | *pH* would have shown the meaning of *pKa*. Confirmed | Fixed otherwise: neither a new entry nor that one. A label takes a term only where the entry explains what the label names (D4), and the help of *pH* goes on marking *pKa* |
| 11 | Nit | P:99; D7 | The plan did not say how a comparison opens *Numbers*. Confirmed | Fixed: *The numbers of two runs* gives the node's mark, the noun, the subject, the read, the columns and the notes, and what becomes of the form's table. VER-142 (k) asks that a comparison selected opens it |
| 12 | Nit | P:188; D15 | `03-1-case-file.md` quotes none of the renamed labels. Confirmed: of the labels that D15 renames, `specification/` quotes one, in VER-121, outside its history | Fixed: the file is gone from D15's facts and from item 12, which now say which file quotes which label |

Fix commit: the commit that adds this report. No ruling changed, and RUL-0.1201-1 to RUL-0.1201-3 stand as written. Four
choices that a finding opened are decided by the plan and recorded in its *Decisions*: the line's colour over a picture
(D9), a layout in a narrow window (D3), a drag in one (D3), and which labels take a term (D4). No finding is in older
text or code that the plan neither touched nor broke, so no review item is opened.

**What the fixes found besides.** The component test `test_ver125_l_at_320_px…` splits two views at 320 px, which D3
holds, so item 4 changes its order. The area's menu holds *Split right* by a rule of its own, so item 4 names
`ViewArea.tsx`. The *Scope*'s row on WP0.1202 said that a later switch of the dock keeps D3's rule; it now says which
part rests on Lumino.

## The specification

VER-142: (b) a hidden layer brings no colour bar, in either suite; (c) a form's own field; (h) a move to an earlier
area, the hold, a drag and the tiles; (k) the table *Numbers*; (n) 9:1 between a line and its casing, and the key's
colour; (o) new, a tool's mark in its three places.

## The word targets

With the fixes the plan holds about 7,920 words against a target of 3,500: 1,600 in the grounding, 1,810 in the
implementation details against 1,000, and 4,510 elsewhere against 1,500, of which the decisions hold 1,710 and the
verification 800. Before the review it held 6,190. Each addition is a grounding fact, a required check or a choice that
affects correctness, so the plan is kept whole (RUL-p988-3). The In brief is unchanged, at 274 words.

## Not verified

- How the lines look in their deeper colours. The contrast is computed and no picture was drawn; item 10's test reads
  the pixels, and the digest's card on the casing shows them to the author.
- The pore's share of the view at 1.2, as before the review: item 10 checks it on a render.
- What the eye sees while a layout runs in a narrow window. Its areas stand side by side until it ends, which should
  take a frame or two.
