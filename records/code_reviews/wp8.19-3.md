# Code review wp8.19-3: the close of Phase 8, part 2, the page's fixes

2026-12-27 · PR #1105, base `6f3b94ec`, head `4f080105` · scope: `git diff 6f3b94ec...4f080105`, against items 29 to 40 of the
plan [`docs/plans/phase-8/wp8.19-the-close.md`](../plans/phase-8/wp8.19-the-close.md), VER-60, VER-102 (o), (q), (t) and (w),
VER-103 (p), (t) and (ab), VER-112 (i), VER-118 (l), VER-120 (i) and (m), VER-121 (j), VER-123 (m), VER-126 (q), WB-120,
WB-127, WB-133, WB-159, WB-160, ADR-004 and RUL-8.19-1 to RUL-8.19-8 · reviewer: `np-reviewer`, Opus 5.6, with the
`/code-review` hunt's leads · status: completed. Part 1's review is [`wp8.19-2.md`](wp8.19-2.md).

Checks run: the TypeScript, Python, style sheet and test diffs, the patch file, the guide and the amended clauses read; the
recorded answers, the log of measures and `package-lock.json` not read. The new tests of findings 1, 4, 6 and 9 were run on
the reviewed head's `web/` and failed there. Finding 3 was probed in the page and does not show. Findings 2, 5, 7 and 8
have no test of their own. Tests run, all passing with the fixes: the component tests `map`, `form`, `undo`, `project`,
`route`, `layout` and `analysis`; the browser files `test_gui_tree`, `test_gui_frame_undo`, `test_gui_frame`,
`test_gui_analysis` and `test_gui_views_map`; and `tests/tier1/gui/test_meso_charge.py`. `just web` built. No benchmark,
no sweep, no gate, no `--nightly`. macOS was imitated by the platform's name alone, and Firefox and Safari were not tried.

## Findings

Line numbers are the reviewed head's. Findings 1 to 9 are the hunt's leads, in its order; 10 is the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important, confirmed | `web/plugins/views/map/view.ts:507`; specification axis (WB-159; VER-103 (ab)) | A map whose only coloured layer was hidden and shown again kept no colour bar, because the measure of an empty column was stored and gave no column to measure in | Fixed: a toggled layer, a scene read and a theme measure anew, from the first guess where nothing stood beside the plot |
| 2 | Important, confirmed by reading | `web/plugins/views/map/view.ts:506`; specification axis (WB-159) | After a layout that swung between two sizes, the column fitted no later content until a resize | Fixed with finding 1: the same three events start the count again |
| 3 | Important | `web/src/frame/commands.ts:198`, `Properties.tsx:121`, `Route.tsx:254`; specification axis (WB-120) | A link to a list's field, and the focus after its *Reset*, miss its text area | **Refuted:** React Aria gives the text area `tabindex="0"`, which all three selectors name. In the page, `app:show-property` for `axis:0` put the focus in the box |
| 4 | Important, confirmed | `web/src/platform/commands.ts:173`; specification axis (ADR-004; VER-102 (t)) | On macOS, Option and Left in a box whose value was committed ran *Back* and left the form, where the chord moves the caret by a word | Fixed: on macOS a text box always keeps Option alone with an arrow. That covers a box not yet typed in, where the fault is older. ADR-004, VER-102 (t) and the guide for plugins say so |
| 5 | Minor, confirmed by reading | `web/src/platform/tab.ts:19`; specification axis (VER-118 (l)) | A tab duplicated while it shows another site shares its id with the copy, once both go back to the workbench | The limit is now stated in the file's comment. **The rest is left to the author:** D9 decided on a mark with no message between tabs, and the base had the fault. *Recommendation:* accept it; a Web Lock named by the id would close it, at the cost of an asynchronous step before the first read |
| 6 | Minor, confirmed | `web/src/frame/Properties.tsx:215`; specification axis (VER-102 (o)) | A note that came back after a refused read of its form was not said again | Fixed: what the status said is forgotten on a refusal, and notes never said stay unsaid. VER-102 (o) says so |
| 7 | Minor, doubt | `web/src/frame/frame.css:3311`; specification axis (WB-120) | In a browser without `field-sizing`, a long list shows its first line alone, with no scrollbar | Fixed: the box scrolls there. Not tried in such a browser |
| 8 | Minor, confirmed by reading | `.claude/scripts/gui/kit.cjs:942`; standards axis | The kit's snapshot of a form gave null for a list's value | Fixed: it reads a text area too. The kit itself was not run |
| 9 | Minor, confirmed | `web/src/frame/places.ts:90`; specification axis (WB-133; VER-120 (i)) | Each press between the *Quantities* tile and another tile of Analysis put a place on *Back*'s trail | Fixed: two views in sight side by side are one place where the suite, the study, the item and the tool are the same. The map behind an item's tab stays a place. WB-133 and VER-120 (i) say so |
| 10 | Minor | `docs/guide/workbench/analysis.md:55`; standards axis (`user-docs.md`) | The entry on the colour bar had lines longer than the page's others | Fixed: wrapped |

## Checked and found true

- **Test scope (§8.2.13 N1).** No test was dropped. Each new test holds a sentence that its clause states, and the one
  new browser test needs a real copy of a tab and the server that keeps each tab's choice.
- **The heights on the charge map (VER-60).** A plane's height is the recorded `z_nm`, in nanometres, to the four figures
  it had in the key; only its place moved. A bar's end keeps its unit in its accessible name, and a text in another unit
  than the title's keeps its own.
- **Lumino's patch.** It takes the content's scroll once from `tabPos` and from each `tabLayout[i].pos`, in both
  orientations, as `dock.ts` did for one. Both the install and the build fail where it does not apply, and
  `node_modules/.lock` now holds the patches with the lock.
- **What a plugin keeps.** The frame's own values and Comment Mode's session moved to `state.shared`, so a project made in
  another's folder still drops that project's values and no other's. The two copies of `workbench-api.d.ts` are the same.
- **A pasted column.** The text area keeps line breaks, which a one-line box drops. The library's `typed_number`, run on
  `0.1` over `0.2`, refuses it, so no wrong number is stored from one.
- **Layering and guards (QR-13, CON-07, CON-09).** No weak form is touched, `patch-package` is a development dependency
  under the MIT licence and is not bundled, and no user builds the front end.
