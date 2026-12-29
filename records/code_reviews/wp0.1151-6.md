# Code review wp0.1151-6: the charge, the geometry, the figures and the explainers, part 5 of the stack

2026-12-29 · PR #1158, head `dc779ce` on base `ccf09d0` · scope: `git diff ccf09d0...dc779ce` against D2, D8, D10 and items 45 and
21 to 27 of the plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md),
RUL-0.1151-1, VER-134 (a), VER-64, VER-25 and VER-118 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's three
findings as leads · status: completed. Part 4's review is [`wp0.1151-5.md`](wp0.1151-5.md).

Checks run: with the fix, `tests/tier1/{architecture,charge,geometry,plot,validation}/`, `test_stage_conformance.py`,
`test_extensions.py`, `test_stage_workspace.py`, `test_exclusion_shell.py`, `test_meso.py`, `test_sections.py`, `test_analysis.py`,
`test_forecast.py`, `test_gui_{continuum_side,selftest}.py` and `test_meso_charge.py`, 943 tests, all passing; mypy over `src/`; and
`same_tree.py --moved` on each of the eight modules. Not run: Tiers 2 and 3 and the browser suite, which were only collected, the
strict documentation build, which item 25 ran, and any gate, benchmark, sweep or `--nightly`. Line numbers are the reviewed head's.

## Findings

All three are the hunt's leads. The reviewer found nothing else.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp_dev/modularity.py:778` | Axis 1 (VER-64). Confirmed. `_reads_reaching` read every method in the module of the stage's class, also one that the stage takes from a base class in another part. A helper that only the base's part imports was not followed, so an undeclared read passed. A direct read was reported under the wrong file. No present stage is laid out so | Fixed: `_class_methods` gives each method with the module that defines it. The file keeps its 1,749 lines. VER-64's case of a stage in a package gains both reads, and fails without the fix. The 36 reads of the present stages are found as before |
| 2 | Nit | `src/nanopnp/charge/fields/__init__.py:1` | Axis 1 (D8, IF-01). Names such as `charge.fields.default_planes` and `plot.data.CURVE_POINTS` can no longer be imported from their old module | Refuted. IF-01's NOTE makes `nanopnp.__all__` and the modules of the API reference the public surface, and every other module internal, free to change without notice before v1.0. None of the eight modules is in either. D8 keeps the names that a module, test, guide or registry imports, and each such name resolves. Item 44 of the plan does not name these paths, and it need not |
| 3 | Nit | `tests/tier1/core/test_stage_workspace.py:37` | Axis 1 (VER-25). The test pools the calls of every part, so a call of `scratch_directory` in any part satisfies it | Refuted. The test read the whole file before, and the calls of the parts together are those of the old file, but for one more `getLogger`. The check is as strong as it was. In each of the four split stages, the one call of `scratch_directory` stands in the part that defines the class |

The fix is one commit, `fix: close the review gaps in the walk of a stage's inherited methods`. No test was dropped: the one that the
diff adds is in VER-64's own words, "so is a read in a part that the stage's own part calls".

## Checked and found true

- **No statement changed.** `same_tree.py --moved` against the base finds 683 statements the same, none missing, new or different.
  Its one finding is `logger`, held twice in `charge/stage/`, as the plan says. Every comment is kept but two headings of sections in
  `plot/data.py`, and every docstring but one, whose reference now names the part.
- **What Python sees is the same.** Both trees were imported, and each definition compared: its signature, docstring, bases,
  resolved type hints, dataclass fields, Pydantic schema, cache setting and, for a constant, its value. None differs. Each part
  imports alone, and loads no heavy package that the old module did not load.
- **The old addresses.** Every import and attribute read of the eight modules in the library, the tests, the scripts, the notebooks
  and the documentation's Python blocks resolves, and so does every dotted address in a string or a docstring.
- **The patches in tests.** Each reaches the part that reads the name. The three tolerances are replaced in `protonation/base.py`,
  whose `_gate_parameters` puts them in the key. `AXISYMMETRIC` is bound in `resolved.py` and `stage.py` alone, and the Tier 2 list
  names both.
- **The tests that read source.** VER-25's walk, VER-118's list of criteria and VER-64's replaced signature read the parts. No other
  test or tool reads one of the eight files by its path. `solver_digest` reads the two explainer packages, and its test changes a part.
- **Registrations and loggers.** The three charge forms register when any part of `charge/fields/` is imported, because the package
  imports `forms`. Each part that logs does so under `__package__`, which is the module's old name.
- **Keys and hashes.** The functions that build a key are unchanged and read the same constants. No key holds the name or path of a
  module. The explainers' `solver_digest` covers paths and so changes, as item 22's Outcome says.
- **The parts.** The parts of a module import each other in one direction and never their own package. The largest is
  `explainer_export/index.py`, 775 lines. The size test's list loses the eight files and gains none.
- **The records.** The clauses and notes that name a part name the one that holds the definition. The mentions of an old file that
  remain are dated records.
