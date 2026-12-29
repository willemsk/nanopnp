# Code review wp0.1151-4: the development tools, part 3 of the stack

2026-12-29 · PR #1156, head `539b6d1` on base `644e895` · scope: `git diff 644e895...539b6d1` against D6 and items 12 to 14 of the
plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md), RUL-0.1151-3, VER-61,
VER-64, VER-65, VER-70, VER-72, VER-88, VER-89, VER-134 (c) and QR-07 · reviewer: `np-reviewer`, Opus 5.6, with the
`/code-review` hunt's three findings as leads · status: completed. Part 2's review is [`wp0.1151-3.md`](wp0.1151-3.md).

Checks run: `tests/tier1/architecture/`, `tests/tier1/density/`, `tests/tier1/validation/`, `test_run_record.py`,
`test_stage_conformance.py`, `test_errors.py`, `test_val05_geometry.py`, `test_knowledge_arithmetic.py`, `test_meso_charge.py` and
the two walks of VER-56 in `test_model_interface.py`, all passing with the fixes; the strict documentation build; and `uv build`
once, into a scratch folder. Not run: Tiers 2 and 3, whose files change an import alone and were only collected, the browser suite, and any gate, benchmark,
sweep or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 3 are the hunt's leads, in its order; 4 and 5 are the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `specification/05-software-design/01-architectural-overview.md:79`; `src/nanopnp_dev/__init__.py:1` | Axis 2 (§5.1; §7.6; RUL-p1132-1). Confirmed. The note said that no wheel or source archive carries `src/nanopnp_dev/`. §7.6 calls GitHub's download a source archive too, and that one carries the folder. VER-134 (c), a test's name and the plan's D6 used the same words | Fixed: each says the source distribution, and §5.1 says that the download carries the folder because the documentation's scripts import it. No `export-ignore` is added, for the same reason |
| 2 | Nit | `src/nanopnp_dev/costs.py:262` | Axis 3 (QR-07). Confirmed. `instrument` no longer swapped a timed function's copy in a module of the tools, so a call from there would have gone untimed. No target in use is imported that way, so no recorded number is wrong | Fixed: modules of both packages are read. Checked by hand on `dx_text`, which `apbs.py` and `gui/web/meso.py` import: both copies are swapped and both put back |
| 3 | Nit | `tests/tier1/physics/test_model_interface.py:206` | Axis 2 (VER-56; D6). Confirmed. The walk for model names no longer read the moved files, against D6's reason that a move must not take them out of the checks they pass | Fixed: the walk reads both folders and fails where it reads too few files of either. VER-56 and §5.1's note say so. No tool names a model |
| 4 | Nit | `specification/07-verification/06-continuous-integration.md:149` | Axis 2 (§7.6). Confirmed. The note on the source archives said that the source distribution holds `src/`, which is now `src/nanopnp/` alone | Fixed in the clause |
| 5 | Nit | `.claude/rules/tests.md:15`; `tests/README.md:11` | Axis 1 (RUL-8.30-5). Confirmed. A test file goes to the folder of the subpackage that its `nanopnp.<sub>` imports name most, and eight of the files placed by that rule now import `nanopnp_dev` alone | Fixed: `nanopnp_dev` counts as `validation`, which keeps every file where it is |

The fixes are one commit, `fix: close the review gaps in what is said and checked of the development tools`. No test was dropped:
each new one is in the plan's table of verification and holds a guard that §8.2.13 N1 names or a clause that the plan cites.

Two findings that part 2's review left open are now review items: its finding 8 is
[REV-0.1151-4](../project/review/REV-0.1151-4.md) and its finding 9 [REV-0.1151-5](../project/review/REV-0.1151-5.md).

## Checked and found true

- **The hunk resolved by hand.** `nan_permissive_gates` keeps both changes. It walks part 1's `_gate_tests`, which also judges
  the filter of a comprehension, and reports the line that `_gate_tests` gives, not that of an `if`. It names a tool's file as
  item 12 asks. The order of the findings, the match of an exemption and the stale rows are as before. VER-70's synthetic
  package still finds each form, and the file's count, 1,752 lines, is the tree's.
- **The move changes no code.** The rest of the diff of the 18 files is imports, module names, paths and the `tools` argument.
  `dx_text` is the same but for the name of its factor, 10 in both modules.
- **The paths.** Each path taken from a file's place is one level shorter and gives the repository, and `PACKAGE` still gives
  `src/nanopnp/`.
- **Nothing installed reaches the tools.** No module of `src/nanopnp/` imports or names them. `uv build` gave a source
  distribution of 473 entries and a wheel of 307, neither with a file of `nanopnp_dev`.
- **The checks read both folders.** For VER-61's cycles, VER-70, VER-72, VER-88 and VER-89 (c), a violation written into a tool is
  found and named at `src/nanopnp_dev/`. The ten rows of `BUILTIN_RAISES` and the one of `RECORD_USE_EXEMPT` follow their files.
  Ruff's docstring rules hold in the new folder and not in `docs/scripts/`.
- **The records.** The layering file loses the seven rows that the plan names. No live page, script, workflow or clause names an
  old path. The few mentions that remain describe an earlier commit.
