# Code review wp0.1151-3: the old formats, part 2 of the stack

2026-12-29 · PR #1154, head `cba8a3d` on base `70e7463` · scope: `git diff 70e7463...cba8a3d` against D5 and items 8 to 11 of the
plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md), VER-47, VER-93 (e),
VER-109, VER-112, VER-133 (d) and RUL-0.1151-5 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's six findings
as leads · status: completed. Part 1's review is [`wp0.1151-2.md`](wp0.1151-2.md), the plan's [`wp0.1151.md`](wp0.1151.md).

Checks run, one file at a time, all passing with the fixes: `tests/tier1/api/test_project{,_library,_results,_stale}.py`,
`tests/tier1/cli/test_cli.py`, `tests/tier1/architecture/test_{file_sizes,layering}.py`,
`tests/tier1/pipeline/test_run_corrections.py`, `tests/tier1/gui/test_gui_library_side.py`, and `tests/tier1/post/test_names.py`
three times. The new assertions for findings 1, 2, 3 and 7 failed on the reviewed code. The tags `v0.9.0` and `v0.10.0-alpha.1`
were read for the identifiers that they write. Not run: the strict documentation build, the browser suite, any gate, benchmark,
sweep or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 6 are the hunt's leads, in its order; 7 to 9 are the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/results.py:272`; `src/nanopnp/api/reproduce.py:646` | Axis 2 (§5.3.1; VER-133 (d)). Confirmed. A run solved from an earlier case, read by `RunData` or by `reproduce` and `Project.runs.rebuild`, told the reader to edit its `case.yaml`, which must match the manifest | Fixed: both give the run's own refusal, which says to open it in the version that solved it. VER-133's test reads the run by both |
| 2 | Important | `src/nanopnp/io/earlier.py:72` | Axis 2 (D5; §5.3.5; VER-109). Confirmed. A project that names comparisons was sent to the version that wrote it, which for a `v0.6` file may not move them. The code of `v0.9.0` reads `v0.6` and `v0.9` and moves them | Fixed: the refusal, the guide, §5.3.5 and the plan name 0.9.0 |
| 3 | Important | `src/nanopnp/cli/models.py:71` | Axis 2 (§5.3.5). Confirmed. `nanopnp model list` failed whole where the user's own library is refused, though §5.3.5 says that the other models are still listed | Fixed: each source is read alone, and the refused one is named, under `refused` with `--json`. `--source user` still fails with the refusal. §5.3.5 says so |
| 4 | Nit | `docs/guide/case-files.md:243`; `python.md:364`; `workbench.md:54`; `workbench/library.md:33` | Axis 1 (`user-docs.md`, *Verify against live code*). Confirmed. `v0.10.0-alpha.1` writes `nanopnp/project/v0.9`, so its projects are refused too, while its cases and physics models open | Fixed in the four pages. The refusals in the code say "an earlier release", which is true |
| 5 | Nit | `src/nanopnp/api/project/folder.py:441` | Axis 1 (D1). Confirmed. Nothing calls `_first_error` | Fixed: removed. No other definition of `src/` is left that only the removed code used |
| 6 | Nit | `src/nanopnp/api/project/inputs.py:36` | Axis 2 (§5.3.5). Confirmed. §5.3.5 said that no export takes a leftover copy, and one without a token is now exported | Fixed in the clause, not in the code: D5 removes what looks for a file of an earlier release. The cost is one hidden file more in the copy |
| 7 | Nit | `src/nanopnp/api/project/problems.py:152` | Axis 2 (§5.3.1; VER-133 (d)). Confirmed. `Project.reset` on a physics model of an earlier release wrote the file, where every other edit is refused | Fixed: it is refused, and VER-133's test holds it |
| 8 | Nit | `src/nanopnp/api/project/models.py:531`; `inputs.py:273` | Axis 2 (§5.3.1). Doubt. A rename of a model and an embed of an input still write into a file of an earlier release. Each changes only the name or the path that it was asked to change, and keeps the identifier | Left to the author. Recommended: leave it. A refusal would stop a rename until every file that names the model is edited |
| 9 | Nit | `src/nanopnp/api/project/library.py:481` | Axis 2. Older code. `nanopnp model updates` says "no update is offered" where the user's library is refused, since the listing passes over any refusal of a source. After an upgrade that is the usual state | Left: this part does not change the code. Recommended as a review item: name the refused library, as `model list` now does |

The fixes are one commit, `fix: close the review gaps in the refusals of earlier files`. No test was dropped: each new one is in
the plan's table of verification and holds a clause that it names.

**The crashed worker.** A `pytest` worker died once, with no message, in
`test_ver93_g_a_renamed_case_built_in_memory_keeps_off_its_twins_run_folder`. This part is unlikely to be the cause. The test
solves two cases in memory under today's identifier. Of the changed code it reaches only the check of the identifier and the
reading of a run's case, which are plain Python, and the part moves no dependency. A death with no message comes from native code
or from the system. The file passed three times here. The cause stays unknown, and a second crash should be recorded with the
machine's free memory.

## Checked and found true

- **Nothing is converted.** No code of `src/` reads an earlier identifier but to refuse it, and each refusal comes before the
  structural check. The refused file keeps its bytes.
- **The lines to edit are enough.** A project under `v0.6` with a `layout`, one under `v0.9` and one that names a comparison each
  open once edited as told, and a model's second list, under `origin`, is named.
- **An edited project keeps its earlier runs.** Such a run is out of date and does not stand for its study. The other runs of
  the study still compare. A clean-up of the store still keeps its results, because its record names them.
- **No number moves.** The 14 tracked cases change their identifier alone. No solver, form, tolerance or key is touched.
- **The workbench starts.** A last project that is refused is logged and passed over, and one named on the command line is
  refused.
- **The removed parts leave no reader.** No code, page or live clause names `adopt-runs`, the comparison files' schema or the
  `last-project` file.
