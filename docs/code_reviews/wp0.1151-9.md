# Code review wp0.1151-9: the other screens, the frame and the closing records, part 8 of the stack

2026-12-29 · PR #1161, head `1e37677` on base `ae62480` · scope: `git diff ae62480...1e37677` against D1, D2, D8, D10 and items 38 to
44 of the plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md), RUL-0.1151-1,
VER-134 (a), (b) and (c), VER-124, VER-125 and VER-126 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's three
findings as leads · status: completed. Part 7's review is [`wp0.1151-8.md`](wp0.1151-8.md).

Checks run: with the fixes, `tests/tier1/architecture/`, `test_{error_base,source_conventions}.py`, `test_meso.py`,
`test_physics_model.py`, `test_meso_charge.py` and `test_gui_{molecular_side,meso_side,continuum_side,physics_side,library_side,
frame_side,history,follow,route,expanded,answers}.py`; mypy over `src/`; the check of user-facing prose; `same_tree.py --moved` on the
ten splits; and the recorded answers of the two trees, compared by value as described below. Not run: Tiers 2 and 3, the browser
files, which the join of item 42 ran, the component tests (no file under `web/` changes), the strict documentation build, and any
gate, benchmark, sweep or `--nightly`. Line numbers are the reviewed head's.

## Findings

Findings 1, 3 and 4 are the hunt's leads.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `tests/tier1/gui/test_gui_molecular_side.py:635` | Axis 3 (VER-124 (d)). Confirmed. The test that a molecule's text is formatted once replaced `_pdb_text` in `molview/tables.py` alone. `pqr_pdb` and `first_frame_pdb` call the name in `molview/structure.py`, so a second formatting there was no longer counted, as it was before the split | Fixed: the counter replaces the name in both parts |
| 2 | Nit | `tests/gui/gui_named.py:139` | Axis 1 (VER-126; `.claude/rules/python.md`, *Splitting a module*). Confirmed; the reviewer's own. The walk for tables keyed by a project's folder read `vars()` of `gui/web/meso` and `gui/web/physics`, which are now packages. It found `_READ`, `_RENDERS` and `_CHOSEN` only because the packages export them. A new table in a part would have escaped it, where one in the old module was found | Fixed: the walk reads each part too. A table put into `meso/atoms.py` by hand, which no package exports, is now found |
| 3 | Nit | `CONTRIBUTING.md:103` | Axis 1 (`.claude/rules/user-docs.md`). Confirmed. "These checks stop any new problem" promised more than the checks can do, and "under 1,000 lines" excluded a file of exactly 1,000, which the test allows | Fixed: "Three more checks run with the tests or the front-end build", and "at most 1,000 lines". A short line that the diff left in the paragraph on tests is wrapped again |
| 4 | None | `changelog.d/wp0.1151.md:33` | The hunt's second lead: names such as `gui.web.meso.Scene` no longer resolve on their package, and the note does not say so | Refuted. IF-01's NOTE makes `nanopnp.__all__` and the modules that the API reference names the public surface, and every other module internal. None of the names is either, and no file of the repository, guide, example or registry takes one from its package, which is what D8 keeps. The note promises only the names in the Python reference |
| 5 | Nit | `changelog.d/wp0.1151.md:3` and `:13` | Axis 2 (item 44). Confirmed; the reviewer's own. "Every long module is split" and "a source file holds at most 1,000 lines" were not true of the ten files that the size test still lists | Fixed: the first says "of the library", and the second names the exception. Both stay true when part 9 shortens the list |

The fixes are one commit, `fix: close the review gaps in the last splits and the records`. No test was dropped. The one that the diff
adds, that the size list names no file of the installed library, is VER-134 (a)'s own.

## Checked and found true

- **The statements are the same.** `same_tree.py --moved` finds 1,094 statements of the ten modules the same. One is missing, the
  deleted `_refused` of `frame.py`. Five differ: the `__init__` of `FrameSide`, `MesoSide` and `MolecularSide`, which make the
  parts, and Molecular's `pane` and `_Form.__init__`, which hand on and take the part **read**. The 68 new ones are the parts,
  their `__init__` and the methods that hand a call on. Comments and docstrings were compared apart: only the headings between
  groups of methods are gone. Every public method of a part has its docstring.
- **No call reaches the wrong part.** mypy finds a call to a method that a part does not have. For FrameSide and the suites'
  sides, the names of the reads and writes, their order, arguments and docstrings, and what each side registers with the open
  project, are equal in the two trees.
- **The state is held once.** No module-level table, lock or cache exists twice. The parts of the frame, Meso and Molecular reach
  the side's dictionaries, its locks and its `events`, `places` and `stop` through the side at each call. `_MolecularRead` holds
  the side's own `exposing`, which is set once.
- **The answers are the same by value.** Every folder of `web/tests/answers/` and `writes.json` was recorded from a copy of each
  tree. Of the folders' 1,048 files, 987 are equal byte for byte and 57 more once clock times and temporary folders are set aside.
  The other four differ in seconds measured and in hashes. With both trees run in one folder, the case's, the quantities' and the
  report's hashes are equal, and the manifest's own differs with its seconds and its time of creation.
- **Names and imports.** Each new module imports alone in a fresh process and loads no heavy package. Every name that a file takes
  from one of the ten packages resolves, `SCENE_TOPICS` through the loop of `test_gui_follow.py` and the names of `index.json`
  among them. No part imports its own package. No old path is left but in dated records.
- **The patches in tests.** Each other patch is at the one part that reads the name. With the parts' names set aside, no test
  changes an expected value, and each of the five files holds as many tests and assertions as before.
- **The deleted names.** At the base, nothing read `frame.py:_refused`, `builds.py:covering`, `deposit.py:NM_TO_M` or
  `paper.py:RELATIVE`. The other uses of the same words are names of other modules, and the method `FrameSide._refused` stays.
- **The records.** The changelog's claims on the refusals, `Staleness.unread`, the key `refused`, the 17 tools, the server's
  address and the 31 packages hold in the code. The reasons that close REV-263, REV-267 and REV-273 were sampled at the places
  they name, and both points of REV-0.1151-7 are in the code. VER-125, VER-134 (a) and the four knowledge notes name the new
  places.
