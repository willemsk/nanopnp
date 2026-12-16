# Code review wp8.12-2: the tree of results, the package's review

2026-12-16 · PR #876, head `ca2253d2` on base `1b7160f4` · scope: `git diff 1b7160f4...ca2253d2` against the plan
[`docs/plans/phase-8/wp8.12-the-tree-of-results.md`](../plans/phase-8/wp8.12-the-tree-of-results.md), FR-32,
§5.3.3, §5.3.5, QR-13, QR-16, VER-112 (a) to (m), VER-103 (m), ADR-004's interface paragraph, WB-54 to WB-63,
WB-103, WB-107, WB-113 to WB-118, RUL-8.12-1 to RUL-8.12-11 and REV-267, REV-268, REV-273, REV-275, REV-7.18-1,
REV-8.09-1, REV-8.12-1 to REV-8.12-4 · reviewer: `np-reviewer`, Opus 5.5, with the `/code-review` hunt at high on
`ca2253d2` as leads · status: completed.

Checks run: `uv run just web`; `uv run pytest tests/tier1/test_project_results.py tests/tier1/test_gui_analysis_side.py
tests/tier1/test_analysis.py tests/tier1/test_gui_scenes.py tests/tier1/test_project.py tests/tier1/test_figures.py`
(131 passed after the fixes), and `tests/tier1/test_gui_analysis_side.py` after the dropped test (52 passed). The
browser tests (`test_gui_analysis.py`, `test_gui_frame.py -k "ver102_v or ver112"`) error here, as no Chromium is
installed; CI's `ci` legs run them. A scratch test outside the commits checked each fix on `boot("solved")`: a map
chosen to draw the comparison takes `mirrored` and back to the shown run `null`, and draws; a line and a global group
with two quantities each read two panels, the global's picks keyed to its series; a file holding a comparison `shown`
leaves `defaults()` False and the tree read; with `declaration` refusing, the defaults hold `potential` and `axial`.
No benchmark, sweep, `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

1 to 10 are the hunt's leads, in its order; 11 and 12 are the reviewer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/suites/analysis.py:2689` | Axis 2 (WB-114, WB-117; §5.3.5: "a view is set on a group that draws two runs compared ... and on no other"). `_set_group` set a map's `data` and left `view`, so choosing a comparison in a run map's strip (or a run in a comparison map's) was refused by `_check_group`. Confirmed | Fixed in `eca5571`: a map's data chosen sets its view, its own or `mirrored` over a comparison and `null` over any other entry |
| 2 | Important | `src/nanopnp/gui/workbench/suites/analysis.py:943`, `:994` | Axis 2 (§5.3.5: a `line` and a `global` group hold `quantities`; the line's own docstring, "each quantity along its cut"). `line` and `global_` drew `quantities[0]` alone, while the form ticks several and the label names them all. Confirmed | Fixed in `eca5571`: `gui/web/analysis.py:stacked`, new, sets one chart per quantity one above the other, each its own panel; a global group's picks follow its series' ids. One quantity reads as before |
| 3 | Important | `src/nanopnp/api/project/results.py:345` | Axis 2 (WB-62; VER-112 (b)). An entry `shown` that is no run, such as a legacy `comparisons/shown.yaml` read in, made `_extended` refuse the defaults on every read, with `defaults_written` never set, so the tree stayed refused. Confirmed | Fixed in `eca5571`: a refused build of the defaults is logged and leaves them unwritten; the tree reads. `show` still refuses in words over such an entry, the file holding a comparison by the shown run's id; reserving the id would move §5.3.5's rule that a comparison takes its file's stem, so it is left as it is |
| 4 | Important | `src/nanopnp/api/project/results.py:639` | Axis 2 (WB-62). `_default_groups` called `declaration(fields.model)`, which refuses a model no longer registered, and the refusal escaped `defaults()` on every read. Confirmed | Fixed in `eca5571`: a refusal of the registry offers no output, so the defaults hold the potential's map, the axis line and the global group |
| 5 | Important | `src/nanopnp/pipeline/run.py:537` | Axis 2 (RUL-8.12-8; §5.3.5: "under the folder its record names, less the run's place there"). `_moved_case` stripped the longest shared suffix, which takes in the project folder's own name where it is kept, so any input beside the old project was redirected to a same-named file beside the new one. Confirmed | Fixed in `eca5571`: the project's folder is the run's nearest parent holding `nanopnp-project.yaml`, and only inputs under the recorded project folder move; a run outside any project, or one whose recorded place differs, reads its case as written. The hash check against the manifest's Inputs is not added: the ruling reads an input "where the file is there", and the rewrite is now confined to the project's own folder |
| 6 | Important | `src/nanopnp/gui/workbench/suites/analysis.py:377`; `src/nanopnp/api/project/results.py:367` | Axis 2 (RUL-8.12-3: each write of the tree is a step). `defaults()` read the file, restored fields and read sweeps, then wrote its first read back, with no lock against the recorded writes, which the history serialises among themselves alone. Confirmed | Fixed in `eca5571`: the slow reads come first; the file is then read again, built and written under `ProjectResults._file`, a lock every `write` takes too, so no write lands between the two. A recorded write built from a read before the defaults' write may still drop the defaults, which the next read writes again; no user write is lost |
| 7 | Important | `src/nanopnp/api/project/transfer.py:272` | Axis 2 (§5.3.5; WB-61). A sweep's member records keep the absolute `directory` they were written with, and an export copies them unchanged, so in a copy a sweep reads the original's runs and a point picked is refused as a folder outside the project. Confirmed; the records' absolute paths and their export predate this package (WP8.11's `runs_of`) | Left to the author: §5.3.5 states that an export copies each sweep's records, so the fix moves a ruling. *Recommendation:* a chore rewrites member directories to the copy at export, as `_moved_case` does for a run's case, and reads an absolute member directory under the recorded project folder from the sweep's own project, with §5.3.5 amended |
| 8 | Important | `src/nanopnp/gui/web/analysis.py:819` | Axis 3 (a plausible wrong plot; VER-112 (g)). The axis title came from the first sweep, while a later sweep over another axis and every run (at its `bias_V`) were drawn on it in their own units. Confirmed | Fixed in `eca5571`: the first sweep drawn sets the axis; a sweep over another axis, and a run where that axis is not the bias, is left out and named in the chart's note |
| 9 | Important | `web/src/frame/SuiteTree.tsx:110` | Axis 2 (WB-54: a node a read no longer lists closes its views). A refused read counted as one listing no node, so `treebox.know` dropped every node and each view of Analysis closed. Confirmed | Fixed in `eca5571`: the nodes known and the views stay until every read of the suite's trees answers. Built with `uv run just web`; the browser tests could not run here |
| 10 | Important | `src/nanopnp/api/results.py:152` | Axis 2 (WB-118; the docstring's "None where unheld"). `RunData.mesh` caught `UnknownNameError` alone, so a mesh file gone or refused failed the revolution and its form. Confirmed | Fixed in `eca5571`: any refusal (`NanopnpError`) of opening the run or ingesting its mesh returns None, and the revolution draws its one uncoloured part |
| 11 | Nit | `src/nanopnp/gui/workbench/suites/analysis.py:460`, `:2053`, `:2079`; `src/nanopnp/gui/workbench/suites/study.py:1567` | Axis 1 (§8.4.2; `.claude/rules/python.md`: identifiers in test names and commits, not in prose). Four new comments cited WB-115, WB-118, WB-117 and WB-61. Confirmed | Fixed in `eca5571`: the identifiers dropped, the words kept |
| 12 | Nit | `tests/tier1/test_gui_analysis_side.py:275` | Axis 1 (§8.2.13 N1). `test_ver112_f_a_map_groups_form_offers_the_quantity_it_draws` checks a form's choices, which VER-112 (f) does not name (it names each scene's numbers) and which is no physics, numerics or core mechanism. Confirmed | Fixed in `4ac9832`: the test dropped |

The fix commits are `eca5571` and `4ac9832`; this report is its own commit. Open: 7, the author's, filed as REV-8.12-5;
3's `show` over a comparison named `shown`, filed as REV-8.12-6.

## Checked and found true

- **The library's numbers (QR-13; VER-112 (c), (d), (f)).** `field_arrows` reads each component by
  `locate(...).read(vector, 0)` and `1` at square cells' centres, dropping a point where either is NaN; `revolved`
  places `(r cos θ, r sin θ, z)` at 0° and `sweep_deg`, its shell two triangles per band; `cell_materials` takes the
  element whose centroid is nearest each cell's, which is exact where the field's cells are the mesh's elements, the
  vertices converted from m to nm. A map's and a cut's values go through `display_of`'s factor, and a sweep's scale,
  in SI, is multiplied by the same factor into `BarColours`.
- **The bias (VER-112 (g)).** Sweep points stand at `cis_referenced_bias_V`, which is the recorded `bias_V` where a
  point records it, and runs at their recorded `bias_V`, so a point and a run of one physical bias share their place
  under `ground: trans`.
- **The file (§5.3.5; VER-112 (a)).** `ResultsFile._checked` refuses a group naming an entry, a cut or a probe the
  file lacks, a `point` group over no sweep and a `global` one over an entry neither a run nor a sweep; a map's view
  is checked against its entry; `_move_comparisons` validates the whole file with the two lists extended.
- **The moved project (RUL-8.12-8; §5.3.3).** The export rewrites the copy's `case.yaml` and the case its manifest
  embeds from one text through `Manifest.write`, the hash unchanged; `read_run` checks the text against the
  manifest before the rewrite, so the reader's check is unchanged.
- **The layering and the backends.** `pipeline/run.py`'s new imports (`io.case_paths`, `io.models`, `io.project`)
  point down the order; no `gmsh`, Triangle, MeshPy or TetGen, and no fitted parameter, in the diff.
- **Prose and messages.** Each new public function and class holds a docstring; the user-facing refusals name no
  identifier.
