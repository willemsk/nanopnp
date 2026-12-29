# Code review wp0.1151-10: the seven long TypeScript files split, part 9 of the stack

2026-12-29 · PR #1162, head `ef52a76` on base `3a95991` · scope: `git diff 3a95991...ef52a76` against D9 to D11 and items 46 to 52 of
the plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md), RUL-0.1151-7, VER-134
(a), VER-103 and VER-122 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's three findings as leads · status:
completed; findings 3 and 4 stay open. Part 8's review is [`wp0.1151-9.md`](wp0.1151-9.md).

Checks run: `same_tree.mjs` on the seven splits, before and after its fixes, and on every module of `web/src/` and `web/plugins/`
against itself (1,632 units, all the same); a second comparison of the seven files, written for this review; the order in which the
modules load, at the base and at the head; `tests/tier1/architecture/test_file_sizes.py`; and the component tests
`tests/views/{map,linked}.test.ts` and `tests/frame/{undo,route,robust}.test.ts` (117 passed). Not run: the other component tests and
the browser files, which the join of item 51 ran, the strict documentation build, and any gate, benchmark, sweep or `--nightly`. Line
numbers are the reviewed head's.

## Findings

Findings 2 to 4 are the hunt's leads.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Minor | `.claude/scripts/same_tree.mjs:65`, `:272`, `:342`, `:383`, `:439`, `:483` | Axis 2 (D11, item 46). Confirmed; the reviewer's own. The script called six changes of behaviour "the same": a side-effect import dropped; a module's running statements, or a kept class's fields, in another order; a copy of a variable (`const early = count`) taken after the variable changed; a statement of the cut function moved outside every function, so that it runs once; and an arrow function inside a statement that returns `{}` made one that returns nothing. A statement in a part that nothing calls was not named either. None of these happened in this part | Fixed: each is named, and so is a load's statement that another file now holds. That last one is the subscription that item 50 kept in `commands.ts` by hand: moved to `selecting.ts` on trial, it is now named. The findings on the seven splits are the same as before |
| 2 | Nit | `.claude/scripts/same_tree.mjs:512`, `:240` | Axis 2 (item 46). Confirmed. The script stopped with an error on a pair of accessors and on a function's overloads | Fixed: accessors are named `get x` and `set x`, and a signature without a body is a unit of its own |
| 3 | Nit | `web/plugins/views/map/view.ts:180` | Axis 3 (VER-103). Confirmed, and older than the part. The map's `probe()` gives the plot's rectangle on the screen under `box`, not the box that a Shift-drag draws, because a local of that name stands above it. `probe()` is read by tests, and none reads `box` | Left to the author, as an open item: write `box: on.box` and name the local otherwise, with a component test's assertion during a Shift-drag |
| 4 | Minor | `web/plugins/views/map/reading.ts:77` | Axis 3 (VER-103). Confirmed, and older than the part. A read of the marks that fails after a newer one was asked still writes "The marks were refused" in the readout, although the newer read may have succeeded. The success path drops such an answer and the `catch` does not | Left to the author, as an open item, because it changes what a user sees: return from the `catch` too where `asked !== on.marksAsked` |

The fixes are one commit, `fix: close the review gaps in the comparison of split TypeScript`. No test was dropped: the diff changes one,
which is VER-134 (a)'s own.

`same_tree.mjs` still does not compare the order in which the files of a split load, and its header now says so. A variable made with
an effect as its module loads, such as one that holds a subscription, is not named when it moves to another file.

## Checked and found true

- **The map's `mount`.** The script finds 256 units the same and 22 differences, each of which the commits explain. The second
  comparison strips the state's name and compares the statements as a multiset: what is left over is the wiring, the import lines and
  the header comments. Every one of the 36 variables is a field, read through the state at each use. No part copies one into a
  local that the old function read live, and `savePicture`, `measure` and the end of a vertex's drag keep the snapshots that they
  took before.
- **`this` and arguments.** Every function of `MapState` is an arrow in a field, so `on.shown` and `this.render` may be handed on. The
  field `line` is set before the constructor reads it, and the constructor makes the rest in the order of the old body. `hitAt`,
  `clearMarks`, `over` and `properties` are handed on with the same arguments, `shift` left out falling to the same default.
- **Listeners and disposal.** The key, focus, double-click, gesture, pointer-leave, theme and resize listeners are added in the old
  order. Disposal removes the ones it removed before, once each; the focus listener still goes with its element. The double click is now removed with the gestures, before `pointerleave` and the theme's,
  all within one synchronous call, so nothing can run between them.
- **The other splits.** The furniture, the table, the plot, the molecule, `Form.tsx` and `commands.ts` hold the same declarations by
  both comparisons; only import lines and header comments differ. `tables`, `canvasesSeen`, `aimed`, `opening` and `layingOut` stand
  once each, beside every function that sets them.
- **The order of loading.** The store's subscription of `places.ts` still comes before that of `commands.ts`. `Notices.tsx` now loads
  before `pointer.ts`, and `trees.ts` before `server.ts` and `tools.ts`, and none of these can see the other as it loads. Two import
  cycles of the frame are gone and none is new.
- **The records.** VER-134 (a), the size list and its test, §8.4.5's list of scripts, the comment in `frames.cjs`, the knowledge note,
  and the owners in REV-0.1151-1 to REV-0.1151-7 agree with RUL-0.1151-7 to RUL-0.1151-14. The old paths that remain in
  `docs/design/audit/` are dated records.
