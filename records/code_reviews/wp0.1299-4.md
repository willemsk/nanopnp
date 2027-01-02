# Code review wp0.1299-4: Warm colours and an accent setting, part 2, the screen review's fixes

2027-01-02 · PR #1302, base `5239b5f5`, head `3e43d772` · scope: `git diff 5239b5f5...3e43d772`, the fixes to the screen
review's findings, the nine guide pictures taken again and a log of the measures, of the plan
[`records/plans/standalone/wp0.1299-warm-colours-accent-setting.md`](../plans/standalone/wp0.1299-warm-colours-accent-setting.md)
(items 2, 5 and 13), against VER-102 (x), WB-21, WB-24, WB-28, WB-171, WB-172 and RUL-0.1299-1 to RUL-0.1299-4 · reviewer:
`np-reviewer`, Opus 5.6, with no hunt · status: completed. The package's review is [`wp0.1299-3.md`](wp0.1299-3.md).

Checks run: the diff read whole, and the nine pictures looked at, two of them beside the base's. The number test was run over every table of the recorded answers, and the
default line's labels over every recorded field with choices. The glyphs' outlines were measured in the font files. With
the fixes, `web/tests/views/table.test.ts`, `web/tests/frame/settings.test.ts` and `web/tests/frame/form.test.ts` passed
(70 tests), as did the accent tests of `tests/tier1/gui/test_gui_frame_side.py` (4), Biome and the type check of `web/`.
No gate, no browser suite, no measure of K1, K2 or `cut`.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `docs/guide/img/workbench-continuum.png`; specification axis (the plan's item 13). Confirmed | The picture was taken at the map's first zoom again, so the pore was a dark block of edges without the protein's colour that its three alternative texts name. This undid the fix of finding 9 of `wp0.1299-3.md` | Fixed: taken again from a copy of the same project on this build, zoomed to the wall of the pore in the membrane, with *Edges* on. The plan's Outcome of item 13 now says so, because the script kept for the pictures does not zoom |
| 2 | Minor | `web/plugins/views/table/view.ts:430`; standards axis (WB-120). Confirmed by reading | To find a long column's widest texts, the table measures them in the face of the first row drawn. With the new face for each cell, a number in that row made the table rank words by the monospace, in which equally long texts are equally wide, so a column set to its longest text could still cut it. *Manifest*'s *Value* mixes both over 628 rows | Fixed: such a column is measured in the table's own face |
| 3 | Nit | `knowledge/07-software-stack/the-characters-that-the-shipped-fonts-lack.md:38`; standards axis. Confirmed | The footnote of the claim on the minus named the character map alone, which holds no outline | Fixed: it names how the outlines were measured. The claim's numbers hold |
| 4 | Doubt | `src/nanopnp/gui/workbench/frame/views.py:95`; standards axis (`np-voice`) | *themes without an accent* can be read to leave out the built-in themes, which show violet and do take the choice | **Left to the author.** *Recommendation:* ask `gui-reader`, which reads this text next, about *This choice applies to themes that do not set an accent.* A change also touches the component test, WB-171 and the plan |

## Checked and found true

- **The focus ring.** It lies inside the area and over the views: Lumino's parts take z-index 0 to 3, the ring 4 and the
  separators 5, and a view's own layers stay inside its widget. It takes no pointer. The builder's two pictures show it
  whole on its four sides in both themes. The thinner line inside is the mark of the active view, which was there before.
- **The number test.** `isNumber` in `web/plugins/views/words.ts` is the host's, character for character, and the file's
  first line says that it is a copy. In the recorded tables it takes numbers with at most a unit and no version, range,
  list or name.
- **The default line.** Each recorded default of a choice field is one of its choices, and one that is not would be shown
  as stored, as before. An unset default is dropped before the form and has no line.
- **The accent text.** `views.py`, the component test and the plan hold the same words. VER-102 (x) and WB-171 say the same
  in theirs. The claim is the code's: a theme that sets no accent takes the setting.
- **The heads.** Both head classes and a table's title are 14 px, as WB-21 and the plan's item 5 say.
- **The other eight pictures** show what their alternative texts say.
- **The test scope (§8.2.13 N1).** The diff adds no test, and changes two to the new text. None is dropped.
