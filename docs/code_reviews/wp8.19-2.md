# Code review wp8.19-2: the close of Phase 8, part 1, the library's and the server's fixes

2026-12-27 · PR #1104, base `4e5685e9`, head `e486674d` · scope: `git diff 4e5685e9...e486674d`, against items 1 to 28 of the
plan [`docs/plans/phase-8/wp8.19-the-close.md`](../plans/phase-8/wp8.19-the-close.md), FR-37, QR-08, QR-13, ADR-004, §5.3.1,
§5.3.2, §5.3.5, VER-111, VER-114 to VER-116, VER-119, VER-123 to VER-126 and RUL-8.19-1 to RUL-8.19-8 · reviewer:
`np-reviewer`, Opus 5.6, with the `/code-review` hunt's leads · status: completed. The plan's review is
[`wp8.19.md`](wp8.19.md).

Checks run: the Python and TypeScript diffs, the tests, the clauses, the guide and the bibliography's four entries read
whole; the recorded answers and the log of measures not read. The new tests of findings 1, 3, 4, 9, 10 and
14 were run on the reviewed head's `src/` and failed there. Finding 2 was shown by a probe, in which a refused variant
named no parent; its test and those of 11 and 12 were run with the fixes alone. Tests run, all passing with the fixes:
the Tier 1 files `test_project`, `test_project_copies`, `test_project_exports`, `test_project_forks`,
`test_project_results`, `test_project_scripts`, `test_project_stale`, `test_run`, `test_structure_axis`,
`test_structure_fetch`, `test_speedup`, `test_gui_answers`, `test_gui_expanded`, `test_gui_history`,
`test_gui_molecular_side`, `test_gui_notebooks`, `test_gui_physics_side` and `test_gui_route`; the folder `architecture/`; `-m records`; and
`web/tests/suites/analysis.test.ts`. No browser test, no benchmark, no gate, no `--nightly`. Windows and macOS were not
tried.

## Findings

Line numbers are the reviewed head's. Findings 1 to 13 are the hunt's leads, in its order; 14 to 16 are the review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important, confirmed | `src/nanopnp/pipeline/run.py:784`; physics axis (§5.3.5; REV-8.31-1) | A run whose study names a model of another project was read with this project's file of the same name in place of the one it read, in the project where it was made | Fixed. A run that stands in its project where its record was written is read as its case names each input. Elsewhere a model's folder is read as an earlier place only where the case names no project. An export's copy follows the same rule. §5.3.5 says so |
| 2 | Important, confirmed | `src/nanopnp/gui/workbench/suites/molecular.py:2362`; specification axis (§5.3.5; VER-116 (a)) | A linked variant refused for another value kept its old chain names and later selected other chains | Fixed: `ProjectModels.name_structure` renames the chains of a refused variant too. One whose file is not YAML cannot be renamed, and stays as it is |
| 3 | Important, confirmed | `src/nanopnp/api/project/exports.py:582`; specification axis (VER-114 (j)) | The numbers of one point of a sweep needed the fields of every point | Fixed: the scale is worked out only where the map is drawn |
| 4 | Important, confirmed | `src/nanopnp/structure/fetch.py:157`; specification axis (VER-116 (e)) | A mirror given as a `file://` address ended in a traceback | Fixed: such an answer promises no length, and its file is taken |
| 5 | Minor, confirmed, older code | `src/nanopnp/gui/workbench/suites/molecular.py:1055`; physics axis (FR-37) | Ticking every chain writes `all`, which a build reads as the chains of the prepared file alone, while the form shows all of them kept | **Left to the author.** The rule is older than the package. *Recommendation:* where the prepared file lacks a ticked chain, write the names, which stage 1 then refuses until Prepare is saved again |
| 6 | Minor | `src/nanopnp/structure/orient.py:521`; physics axis (§5.3.5) | The kept height is worked out on the line through the C-alpha centroid, and not on the channel's own line | **Refuted as a fault of the number.** §5.3.5 and the plan define the crossing on that line, and it is the line put on r = 0 where no registration residues are given, so the height is that of the axis solved on. The channel's own distance from it is already warned of over 0.1 nm. The guide did not say which line is meant: fixed there |
| 7 | Minor | `src/nanopnp/cli/sweeping.py:438`; specification axis (VER-123 (h)) | A cluster script written by an earlier version fails at its last step | **Refuted:** the plan decides it (*The leads*, lead 13), and part 4's changelog note tells the user what to take out of the script |
| 8 | Minor | `src/nanopnp/mesh/adapter.py:470`; specification axis (IF-06) | A case that maps `group-3` for an unnamed surface and curve of one number is refused after the upgrade | **Refuted:** the plan decides the names (lead 8) and part 4's changelog note gives them. The refusal already lists the mesh's domains and boundaries, `surface-3` and `curve-3` among them |
| 9 | Minor, confirmed | `src/nanopnp/gui/workbench/notebooks.py:273`; specification axis (ADR-004; VER-115 (k)) | A notebook server ran on where its launcher alone had died | Fixed on macOS and Linux: the group is ended whole at the workbench's stop, and before a second server starts. On Windows a process that has gone names no tree, so the fault stands there |
| 10 | Minor, confirmed | `src/nanopnp/gui/workbench/suites/molecular.py:2370`; specification axis (§5.3.5) | One variant that could not be written left the save half done | Fixed with finding 2: all files are staged first, and those already replaced are put back where one cannot be |
| 11 | Minor, confirmed | `src/nanopnp/gui/workbench/suites/molecular.py:1723`; specification axis (VER-116 (a)) | The chain table named a chain of the prepared file that the file does not hold | Fixed: the line stands only for a chain that the preparation kept |
| 12 | Minor, confirmed | `web/plugins/analysis/index.ts:326`; specification axis (VER-115 (m)) | A tab closed while Marimo starts ended the command with no word | Fixed: a notice names the saved notebook |
| 13 | Minor | `src/nanopnp/validation/speedup.py:407`; physics axis (NUM-21) | A run recorded before the change is never compared with one recorded after it | The refusal stands: a platform's name does not tell two machines apart, and a ratio across them would look like a speed-up. Its message did not give the cause: fixed, it says that an earlier version's run names no processor |
| 14 | Minor, confirmed | `src/nanopnp/gui/web/molecular.py:528`; physics axis (RUL-8.19-8; VER-116 (n)) | A file from OPM that keeps its height puts the membrane's centre at z = 0. Where the study's membrane is centred elsewhere, the pore was solved off OPM's place with no warning, though a height typed by registration residues is warned of | Fixed: Prepare warns, naming the study and its membrane's centre. §5.3.5 and VER-116 (n) say so |
| 15 | Minor, confirmed, older code | `src/nanopnp/api/project/runs.py:1459`; specification axis (VER-119 (b)) | A run whose study names a model inside another project always reads as out of date, because that model is compared with this project's own of its name. Seen while finding 1's test was written | **Left to the author.** The rule is older than the package. *Recommendation:* treat a model as the project's own only where its folder is one that the project stood in |
| 16 | Minor | `tests/tier1/api/test_project_exports.py:378`, `tests/tier1/gui/test_gui_physics_side.py:959`; standards axis (§8.2.13 N1) | Two tests guard a refused colour word and the typography of a hint | Dropped, in a commit of their own |

## Decided by the session, not by the author

Prepare keeps the height of a file from OPM by default. The record, §5.3.5 and VER-116 (n) mark it as the carrying
session's choice, open to the author's change, and the code does what they say. Finding 14's warning goes with it.

## Checked and found true

- **The kept height.** With c the C-alphas' centroid and a the axis, the crossing is c − (c_z/a_z) a, and the height
  is the registration centroid's distance from it along a, in nanometres. The sign follows the flip, and the level axis
  is refused. The tests take the crossing from the ring they build, not from the code.
- **A moved revision counter (QR-08; §5.3.2).** The recorded key is worked out from the counter alone, so a stage whose
  other parameters moved stays a drift; the mesh's content hash and the numbers still decide, and
  `--strict-environment` refuses. Appendix A named no test of it: added.
- **The colours (RUL-8.19-3, RUL-8.19-6).** A saved map, a script and a notebook take the screen's direction, scale and
  range; a difference on a log scale is centred on a symmetric log in both.
- **The outline's check.** The vectorised test gives the earlier one's verdicts, a touch included, and names the same first
  pair of edges.
- **The commit made after the hunt.** `notebook_address` answers the state of a server's start and draws nothing, so it
  belongs in `NOT_SCENES`; every other read is still walked.
- **Layering and guards (QR-13, CON-07, CON-10, CON-12).** No weak form is touched, no dependency is new, and Gmsh stays
  off the default import path.
