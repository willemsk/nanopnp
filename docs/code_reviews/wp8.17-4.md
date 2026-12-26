# Code review wp8.17-4: the full guide and a folder used again, part 3 of the stack

2026-12-26 · PR #1089, base `5839e883`, head `e35118e6` · scope: `git diff 5839e883...e35118e6`, against items 17 to 26
of the plan
[`docs/plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md`](../plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md),
VER-126 (l), (n), (p) and (q), VER-48, VER-102 (r), VER-45, FR-36, QR-16, §5.2's NOTE on stage 1, §5.3.5 and RUL-8.17-7
to RUL-8.17-9 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's leads · status: completed. Parts 1 and
2 are [`wp8.17-2.md`](wp8.17-2.md) and [`wp8.17-3.md`](wp8.17-3.md).

Checks run: the Python and TypeScript diffs, the specification, the records and the guide's pages read against the plan's
decisions. The sentences of the old workbench page were compared with the new pages by a script, and those that it did
not find again were looked through: they are reworded, not lost. Of the pictures, the route's and Analysis's were looked
at. The round's screens were not looked at, and the kit's numbers were not measured again.

## Findings

Line numbers are the reviewed head's. Findings 1 to 8 are the hunt's leads, all confirmed; 9 to 11 are the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/app.py:325`, `web/src/frame/store.ts:384`; specification axis (§5.3.5; RUL-8.17-9) | A tab that lost its connection could cancel, drop, retry and clear the entries of the new project's queue, since these four writes named no folder | Fixed in the commit that holds this report. The page sends the folder with each, and the handlers refuse another project's. A script's write without a folder is still taken, as the queue also exists with no project open |
| 2 | Important | `src/nanopnp/gui/workbench/opened.py:163`; specification axis (§5.3.5; RUL-8.17-7) | A solve of the earlier project, asked to stop, could write into the new project until it ended, for 5 s of its cancel's grace or a little more. Read, not run with a real solve | Fixed in the same commit. `Opened.vacate` stops the queue and waits for what it runs to end before the project is made, only where the folder is empty or missing. After 15 s it refuses in words and makes nothing |
| 3 | Important | `src/nanopnp/gui/web/builds.py:350` and the four like it; standards axis (a race) | Another tab's read could add a key while a table was walked, so that *New project* answered 500 and left its file behind. Read, not run: the race has no test | Fixed in the same commit: each table is walked over a copy, and a project whose folder cannot be forgotten is taken away again |
| 4 | Important | `src/nanopnp/gui/workbench/held.py:113`; specification axis (§5.3.5) | What a plugin's holder held for the folder stayed | Fixed in the same commit: each holder is asked to remove what it holds, and the plugin guide says so |
| 5 | Important | `web/plugins/views/map/view.ts:358`, `plot/view.ts:612`, `table/view.ts:620`; specification axis (§5.3.5; RUL-8.17-8) | After the reload a plot, map or table took the earlier project's hidden series, ranges and sorts, kept by the view's name alone | Fixed in the same commit: the plugins' values kept in the tab go, before the plugins load, where the mark is another. A plugin's own preference kept there, as the example plugin's switch, goes with them |
| 6 | Important, older code | `src/nanopnp/gui/workbench/frame.py:1011`, `open_project`; specification axis | A project made in the folder by another program, then opened, still shows what the server held for the earlier one. Read, not run | **Left to the author**, as a review item: §5.3.5 covers a project that the workbench makes. *Recommendation:* an identity written into the project file when it is made, compared at each opening |
| 7 | Minor | `src/nanopnp/structure/read.py:159`; specification axis (VER-48) | A PDB file with one bad value was refused without the reader's words, which name the value and which the first study's refusal gave before | Fixed in the same commit: the words of every `ValueError` but a decoding error are passed on |
| 8 | Minor | `web/src/frame/Route.tsx:240`; specification axis (VER-126 (l)) | The route's card could vanish again within the first second after it was placed | Fixed in the same commit: once placed, the card is not hidden again for that control |
| 9 | Minor | `src/nanopnp/structure/read.py:150`; standards axis (`.claude/rules/python.md`) | A private helper had a docstring | Fixed in the same commit: it is a comment |
| 10 | Minor, older code | `src/nanopnp/gui/web/builds.py:334` and `:358`, `move_held` and `dismiss_held`; standards axis | Both walk the live table of finding 3, so a rename, a deletion or a value's change can meet the same race. Read, not run | **Left to the author**, as a review item. *Recommendation:* a chore that walks a copy in both |
| 11 | Minor, older code | `web/src/platform/workbench.ts:92`; specification axis | The cause of finding 5 also holds between two folders: a tab that opens another project with an item of the same name shows the first one's hidden series and ranges. Read, not run | **Left to the author**, as a review item. *Recommendation:* a chore that keeps each plugin's values by the project's folder, with a way for a plugin to keep a preference across projects |

## Checked and found true

- **The mark (RUL-8.17-9).** The question is asked under the lock that orders the writes, so no project is made between
  it and the write. The console's writes ask it without that lock. A server that restarts knows no mark and refuses
  nothing by one.
- **The code box (VER-102 (r)).** `CodeControl` compares what is typed, sent and read through references set together, as
  `TypedControl` does.
- **The damaged structure (VER-48).** The readers' errors listed in the knowledge note become a `StructureInputError` in
  `load_universe`. The refusal of a model of other atoms passes through unchanged, since that class is none of those
  caught.
- **The guide (D10; VER-45).** The strict build passes, and the names of the buttons that the route's page gives were
  found in the code.
- **Physics and numerics.** The diff changes no form, flux, boundary condition, gate or tolerance.
- **The test scope (§8.2.13 N1).** No test is dropped: VER-126, VER-48 and VER-102 (r) name each new one.
- **Layering and guards (QR-13, CON-07, CON-09, CON-10).** No new dependency.

## Tests run

All passed with the fixes. The new assertions of findings 1, 2, 4, 5, 7 and 8 were also run without the fixes and failed
there.

- **Tier 1, the workbench:** the `_side` files of the frame, the Library, the plugins, Molecular, Meso, Study, the QA
  agent, Continuum and Physics; `test_gui_turn.py`, `test_gui_route.py`, `test_gui_history.py`, `test_gui_follow.py`,
  `test_plugin_items.py` and `test_gui_answers.py`. `web/tests/writes.json` was recorded again for finding 1.
- **Tier 1, the library:** `test_project_first.py`, `tests/tier1/structure/` and `tests/tier1/architecture/`.
- **Component:** every file of `web/tests/frame/`.
- **Browser:** `test_gui_first_study.py`, over the page built with the fixes.
- **Documentation:** `uv run just docs`, before this report was written.

No benchmark, no sweep, no gate, no `--nightly`.
