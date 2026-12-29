# Code review wp0.1151-7: the workbench's layers, part 6 of the stack

2026-12-29 · PR #1159, head `4cffa94` on base `c77a003` · scope: `git diff c77a003...4cffa94` against D2, D3, D4, D8, D10 and items
28 to 31 of the plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md),
RUL-0.1151-1, VER-134 (a) and (b), and VER-126 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's four findings as
leads · status: completed. Part 5's review is [`wp0.1151-6.md`](wp0.1151-6.md).

Checks run: with the fixes, `tests/tier1/architecture/`, `test_error_base.py`, `test_meso_charge.py` and
`test_gui_{history,selftest,detach,solver_process,assess,continuum_side,molecular_side,meso_side,follow,frame_side,route}.py`, and the
`records` tests; the browser file `test_gui_plugins.py`; mypy over `src/`; `same_tree.py --moved` on the scenes; and the recorded
answers of the two trees, compared by value as described below. Not run: Tiers 2 and 3, the other browser files, the component tests
(no file under `web/` changes), the strict documentation build, which item 28 ran, and any gate, benchmark, sweep or `--nightly`. Line
numbers are the reviewed head's.

## Findings

All four are the hunt's leads. The reviewer found nothing else.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/gui/web/__init__.py:1` | Axis 1 (§8.4.2). Confirmed. The package's docstring still named the fixture states and the server, which this part moved to `gui/workbench/` | Fixed: it names the view-models, with the forms, jobs and texts they share, and says that no server is there |
| 2 | Nit | `tests/tier1/architecture/test_layering.py:327` | Axis 2 (VER-134 (b)). Confirmed. The check kept only the sources under `nanopnp.gui.web.`, so an import of the workbench in `gui/web/__init__.py` passed, though the clause covers every module of `gui/web/` | Fixed: the package itself counts too, and each of the three kinds of import is also written into a copy of `__init__.py`, which fails without the fix |
| 3 | Nit | `tests/gui/gui_named.py:162` | Axis 1 (VER-126 (h)). Confirmed. `held_by_parts` read `__dict__` alone, so it missed a dictionary in a part with slots and one in a part kept in a list or a tuple. No side has such a part today, but parts 7 and 8 add parts | Fixed: slots are read as attributes are, and the members of a list or a tuple are followed. The test's case gains a slotted part in a tuple. A dictionary of parts needs no walk: a part may not hold one, and one on the side must be on the lists of `gui_named.py` |
| 4 | Nit | `src/nanopnp/gui/workbench/server.py:698` | Axis 1 (`.claude/rules/python.md`, *Restructuring*). Confirmed in part. The desktop wrapper's entry has a new address, and the note is deferred to item 44, whose text did not name it; only item 28's Outcome and the hand-off did, and the next part rewrites the hand-off | Fixed: item 44 names the entry's move and the end of `nanopnp.gui.workbench.jobs`. The note itself stays with part 8 (D9) |

The fixes are one commit, `fix: close the review gaps in the workbench's layer checks`. No test was dropped: those that the diff adds
are VER-134 (b)'s own two checks, an architecture guard, and the case that keeps VER-126 (h)'s walk true once a side has parts.

## Checked and found true

- **The answers are the same by value.** VER-122 (c) compares outlines, so every folder of `web/tests/answers/` and `writes.json` was
  recorded from a copy of each tree and compared byte by byte, the maps' binary arrays included. Of 1,107 files, 1,102 are equal once
  clock times and temporary folders are set aside. The other five differ in a temporary folder's name, in seconds measured, and in
  hashes. With both trees run in one folder, the case's, the quantities' and the report's hashes are equal, and the manifest's own
  differs only with its time of creation.
- **No scene or form changed.** `same_tree.py --moved` finds the scenes' 112 statements the same. Compared as text, every definition of
  `scenes.py` and `forms.py` is unchanged with its comments, but for the docstring that item 29's Outcome names and `__all__`. `Look` is unchanged.
- **The merged blocks.** Each was read against every original. `start_build` and `end_build` raise and name topics in the same order;
  Molecular still refuses a model with no structure first. `item_states` gives an item of another kind no states, as each side did.
  Study's *Sweep* keeps its two further topics in their order. `OneShotProcess` calls a child answered on any event but a step:
  for `RenderProcess` those are the two events it named before, and `AssessProcess` has no steps, so any event counts, as before.
- **Names and imports.** Each of the 78 modules of `gui/` imports alone in a fresh process, and none that keeps its address loads a
  heavy package that it did not load before. `gui/workbench/{forms,interface}.py` export what the guides and the example plugin import.
- **Strings and entry points.** `nanopnp gui`, `--detach`, `--selftest`, the server's `--dev` factory and `python -m
  nanopnp.gui.workbench.server` name the new addresses. The paths that `server.py` takes from its own file still lead to the same
  folders, because the file moved at one depth. The old addresses that remain are the two loggers' names, which D2 keeps, and dated records.
- **The patches in tests.** `_LARGEST` is replaced in `scenes/maps.py`, the one part that reads it. No test patches a name that a merged
  block took away, and `bench.molecular._build` is still the method that a build calls.
- **The deleted function.** Nothing names `function_literals` but dated records, and its row in `errors.py` is gone with it.
- **The size list (D3).** `scenes.py` has left it, its largest part having 770 lines, and each other count fell with its file.
