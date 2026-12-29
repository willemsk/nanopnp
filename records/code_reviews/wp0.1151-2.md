# Code review wp0.1151-2: the checks and what they find, part 1 of the stack

2026-12-29 · PR #1153, head `7a06d69` on base `2c074a7` · scope: `git diff 2c074a7...7a06d69` against items 1 to 7 of the plan
[`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md) (D1 to D4), VER-134 (a),
VER-70, §7.6 and RUL-0.1151-1 to RUL-0.1151-3 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt on `aa6f7ee`
as leads · status: completed.

Checks run: `uv run just web`, with Biome and Knip. On Python 3.14, after the fixes: `tests/tier1/architecture/`,
`test_nan_gates.py`, `test_source_conventions.py`, `test_error_base.py`, `test_speedup.py` and `test_mesh_gmsh.py` (114 passed),
then `test_structure_stage.py`, `test_file_sizes.py` and `test_forecast.py` (82 passed). In an environment of the lock on Python
3.12: `tests/tier1/structure/` before the fixes (2 failed, 221 passed), then `test_structure_stage.py`, `test_density.py` and
`test_stages.py` (116 passed), and `test_gui_{molecular_side,detach,server}.py`, `test_cli.py` and `test_library_behaviour.py`
(140 passed) after them. No other test was run on 3.12, and none on 3.13. Line numbers are the reviewed head's.

## Findings

1 to 5 are the hunt's leads, in its order; 6 is the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `pyproject.toml:274` | Axis 2 (D4; §7.6; QR-09). The filter for MDAnalysis's deleted reader held the wording of Python 3.14 alone. Confirmed on 3.12: `test_ver48_a_structure_read_or_refused_is_not_held_open` failed for `words.xtc` and `words.nc`, on "Exception ignored in: <function ReaderBase.__del__". The nightly legs on 3.12 and 3.13 and the release's full matrix would have failed | Fixed: the entry takes both wordings, and both tests pass on 3.12 and 3.14 |
| 2 | Nit | `.claude/scripts/same_tree.py:336` | Axis 2 (D2). `--moved` reported a name that the new package's `__init__.py` defines as defined nowhere, and exited 1. Confirmed | Fixed: the segment `__init__` is dropped. A small module split by hand gives no finding and exit 0, and the same split with the name taken from another module is still reported, with exit 1 |
| 3 | Nit | `src/nanopnp/validation/modularity.py:1536` | Axis 3 (VER-70; QR-12). The walk did not read a gate collected by a comprehension with a filter, the form that `PERF401`, new in this part, asks for, so a comparison that passes a NaN could have gone unseen. Confirmed. No gate of the package is written so today | Fixed: the filter of a comprehension that collects a gate is judged as an `if` is. The synthetic package of VER-70's test holds one, and VER-70 names the form. The module is one line shorter, and its count follows |
| 4 | Nit | `src/nanopnp/validation/costs.py:261` | Axis 2 (D2). A blocked import, `None` in `sys.modules`, made `_imports_of` raise `TypeError`. Confirmed | Fixed: `module is not None` is asked again. mypy takes it without a `type: ignore`. Checked by hand with `nanopnp.mesh.adapter` blocked |
| 5 | Nit | `.claude/scripts/gui/kit.cjs:83`; `exact.py` | Axis 1 (D1). Nothing runs `kit.cjs`'s phases `base`, `full` and `failcheck`, which measure a page that the repository no longer holds. Confirmed. Refuted for `exact.py`: `points` and `check` serve the frame phase's `--points` and `--c3` over the shared views (WP8.21), as both scripts' headers say | The header now says that nothing runs the three. Left to the author: their removal takes about 400 lines, some shared with the frame phase, and needs a run of the kit in a browser. The plan keeps the file whole. Recommended as a chore |
| 6 | Nit | Plan, item 2's Outcome | Axis 1. "Eight lines carry a `noqa`" is nine since `39f7128`. Confirmed | Fixed |

The fixes are one commit, `fix: close the review gaps in WP0.1151's checks`. No test was dropped: the three new ones hold
VER-134 (a), an architecture guard. Open: the removal in 5.

## Checked and found true

- **No result changes (D2).** Each loop rewritten as `extend`, a comprehension or `dict.fromkeys` was read against its original:
  the order, the conditions and the values are the same, the rungs of `default_ladder` among them. `transfer.py` and `run.py`
  still move every folder's inputs before they ask whether any moved. `_when` writes the same local time as before.
- **The warnings (D4).** Each entry names a library's own warning by text and category. Every process pool of the library is
  started by `spawn`, so Python 3.12's warning on a fork beside threads cannot arise from one. `HTTPError.close` comes before
  only its code and its reason are read.
- **The size limit (D3).** The list equals the tree's counts, and a file grown, shrunk, back within the limit, gone or unlisted
  each fails by name. `src/nanopnp_dev/` is read once it exists.
- **Knip (D4).** The lock gains 61 packages, all MIT, ISC or BSD-3-Clause and none of them shipped (CON-09), and moves none.
  Its engine range admits the Node that §7.6 asks for. Comment Mode imports types of `workbench-api` alone from `web/`.
- **The dead code (item 4).** No code, test or document names a removed symbol, dated records apart. No definition of `src/`
  is left that only a removed one used.
- **The Colab scripts, by reading alone.** `colab.sh` parses, and `args.json`, the steps and the dry run agree with `colab_t4.py`.
