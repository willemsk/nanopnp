# Code review wp0.1151-5: the formats, the pipeline and the project folder, part 4 of the stack

2026-12-29 · PR #1157, head `e257c43` on base `7210d76` · scope: `git diff 7210d76...e257c43` against D2, D8, D10 and items 15 to
20 of the plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md), RUL-0.1151-1,
VER-134 (a), VER-64 and VER-88 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's one finding as a lead ·
status: completed. Part 3's review is [`wp0.1151-4.md`](wp0.1151-4.md).

Checks run: with the fix, `tests/tier1/{api,sweep,pipeline,cli,plot,validation}/`, `test_case_schema.py`, `test_model_interface.py`,
`test_manifest.py` and the four files `test_gui_{study_side,answers,viewmodels,follow}.py` over a built front end, 1,362 tests, and
`tests/tier1/architecture/`, all passing; mypy over `src/`; and `same_tree.py --moved` on each of the eight modules. Not run: Tiers
2 and 3 and the browser suite, which were only collected, the strict documentation build, which item 19 ran, and any gate,
benchmark, sweep or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 is the hunt's lead; 2 is the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp_dev/errors.py:317` | Axis 1 (VER-88). Confirmed. `_Index.function` now follows an export with no bound. `api/project/__init__.py:8` imports two of its own parts by name, which the index holds as names that lead to themselves. Asked for `first` or `transfer` in that package, it ended with a `RecursionError`, so a raise through such a name would stop the scan and not be reported. No raise does so today | Fixed: the search stops at the depth where `_follow` stops, and the file keeps its 1,006 lines. VER-88's synthetic package gains a raise through an import that names itself, which fails without the fix |
| 2 | Nit | `src/nanopnp_dev/modularity.py:854` | Axis 1 (D4's dead code). Confirmed, in older code. Nothing calls `function_literals`: no test, no script and no page. It was so at the base, and this part edited it only to read the folder | Left to the author. Recommendation: delete it with its row of `BUILTIN_RAISES` in `errors.py:139`, and lower both files' counts in the size test, in a part that edits those counts anyway. Done in part 6 |

The fix is one commit, `fix: close the review gaps in the error scan of split modules`. No test was dropped: the diff adds none, and
the case added here is in VER-88's own words, "on a synthetic package each violation is found".

## Checked and found true

- **No statement changed.** `same_tree.py --moved` against the base finds 606 statements the same, none missing, different or held
  twice, and 39 new, all in `api/project/models/`. Every comment is kept, and each stands at the line it stood at.
- **What Python sees is the same.** Both trees were imported, and each of the 506 definitions compared: its signature, docstring,
  bases, resolved type hints, dataclass fields and options, Pydantic schema and completeness, exit code and cache setting. They
  differ only in the private methods of `ProjectModels` that moved to its parts.
- **`ProjectModels` hands each call on.** Every public method keeps its signature and docstring and passes each argument by its
  name or place. A method that changes the project is still decorated with `_changing`, now on the part, which holds the same
  folder, so the project file is read and saved as often as before.
- **The old addresses.** Every import and attribute read of the eight modules in the library, the tests, the scripts, the notebooks
  and the documentation's Python blocks resolves. `core/public.py` and the site's reference name packages that still export what
  they list. No code reads a definition's `__module__` in a way that the longer path changes.
- **The patches in tests.** Each reaches the part that reads the name: `_check_unread` in `checks/blocks.py`; `resolve` in
  `plan/plan.py`, `run/reopen.py` and `run/walk.py`, its only readers there; `write_results` in `results/results.py`; and the
  caches and `check_run` in `runs/read.py`. No other patch names a split module, also not one that a list builds.
- **The loggers.** The four modules that log do so under `__package__`, which is their old name.
- **The parts.** Each imports only the parts before it in the plan's table and never its own package, and each imports alone, first,
  in a new interpreter. The largest is 913 lines. The list of the size test loses the eight files and gains none.
- **VER-64's guard.** `stage_sets` reads all five files of `pipeline/run/` and raises where a folder holds no module.
- **The records.** No live page, clause, note or script names an old file. The mentions that remain are dated records or measure an
  earlier commit.
