# Code review wp7.11: the tolerances argued and the exports

2026-12-04 · PR #724, head `d1216365` on base `2476fe27` · scope: the package's diff, `git diff 2476fe27...d1216365`
(43 files), against the plan
[`docs/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md`](../plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md),
FR-28, IF-07 and its NOTE, VER-33, VER-96, VER-97, NUM-08, NUM-16, VER-03, VER-49, §3.1's and §5.3.3's NOTEs,
RUL-7.11-1 to RUL-7.11-3, REV-41, REV-45, REV-182, REV-225, REV-232, REV-285, REV-7.04-1, REV-7.05-1 and §8.2.13 N1 ·
reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (8 findings) as input ·
status: completed.

Tests run after the fixes: `test_field_export`, `test_field_read`, `test_run_export`, `test_cli` and `test_results`
in `tests/tier1`: 55 passed. Probed outside the suite, in scratch, with no test added: NGSolve's element-boundary
quadrature on a unit square (exact to degree 5 at the default, to degree 7 with `bonus_intorder=1`), and example 01
exported into a folder holding a stale `.vtu`/`.json` pair, into its own run folder and onto a file. The commit
hook ran Tier 1 at each commit. No `gate.sh run`, `--nightly`, `--slow`, benchmark or sweep. Line numbers are from
the reviewed head.

## Findings

1 to 8 are the hunt's findings, in its order. This review found nothing of its own beyond them.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/results.py:52`; `post/export.py:326` | Axis 2 (FR-28; VER-96 (b); RUL-7.11-2). `_exported_wall_currents` read `fields_omega.h5` before `fields_omega.json`, and a third-order export left an earlier `.xdmf`/`.h5` pair in its folder. `nanopnp export runB --out X` after a second-order export of runA into `X` printed runA's wall currents over runB's currents: a plausible wrong share. Confirmed | Fixed (`5180985`). `_write_pair` removes the other format's pair under each stem before it writes, so a folder holds one export, and a viewer opening the folder sees no stale file either. The outputs guide says so. Probed on example 01; no test (a file-handling path, N1) |
| 2 | Important | `src/nanopnp/pipeline/run.py:1607` | Axis 2 (FR-28). `nanopnp export RUN --out RUN` wrote the field files, then `shutil.copyfile` of `case.yaml` onto itself raised `SameFileError`, reported as unexpected. An `--out` that is a file failed in `mkdir` as unexpected too. Confirmed | Fixed (`5180985`). `export_run` refuses a target that is a file before writing anything, as `InvalidValueError`, and skips the copy where the target's `case.yaml` is the run's own. Probed: exit 0 into the run folder, exit 3 with the file named onto a file |
| 3 | Nit | `src/nanopnp/api/results.py:42` | Axis 2. A transport run's existing `fields.npz` without `wall_current_A` reads as not written, so with the store pruned it cannot be rebuilt | Refuted. It is the specified behaviour: §5.3.3's NOTE ("a transport model's file without `wall_current_A`, is written again") and RUL-7.11-2 ("A transport run's fields file written before it is written again"). The file is no stage's input and keys nothing; a file of another schema is in the same case, and WP7.05 ruled the same for the densities |
| 4 | Nit | `src/nanopnp/post/fields.py:753` | Axis 2. The header gained `wall_current_A` under the unchanged `nanopnp/solved-fields/v0.8` | Refuted. §5.3.3's NOTE defines that id with `wall_current_A` in it. v0.8 is unreleased: its tags are `v0.8.0-alpha.N`, and the layout is the release's, as `trans_bulk_mol_m3` entered in WP7.10. An earlier alpha does not misread a new file: `FieldsHeader`'s `extra="forbid"` refuses the header, and `RunData._written` reads a refused file as not written, the NOTE's "written again". No plausible wrong answer |
| 5 | Nit | `tests/tier1/test_cli.py:396` | Axis 1 (§8.2.13 N1; `CLAUDE.md`, *Testing*). The stage-export test ended on a usage refusal (`--field solid_fraction` on `region`), and neither its name nor a first line said which silent failure it catches. Confirmed | Fixed. The refusal check is dropped (`106161a`, `test: drop tests outside the test scope`). The test is renamed `test_stage_export_writes_the_stored_region_and_the_solid_fraction_the_solve_read`, and its first line names the failure: an export rebuilt in place of the stored artefact, or a derived χ's document without its solids held at 1 (`5180985`) |
| 6 | Nit | `src/nanopnp/post/export.py:97`, `:374` | Axis 1 (`.claude/rules/python.md`: no docstring on private code). `_ELEMENT_BOUNDARY_ORDER` and `_JSON_ATTRIBUTES` had docstrings. Confirmed | Fixed (`5180985`): comments |
| 7 | Nit | `src/nanopnp/post/export.py:346` | Axis 1 (`.claude/rules/python.md`: Pydantic models at every serialisation boundary). The `.json` sidecar was written from a raw dict and read back as one, as were the `.h5` attributes. Confirmed | Fixed (`5180985`). `ExportMetadata` and `ExportedField` model both: `export_fields` builds them, `_write_pair` dumps them, and `read_export_metadata` returns an `ExportMetadata`. It refuses a file of another schema or metadata the model refuses, as `InvalidValueError`. The files' bytes and attributes are unchanged. `RunData.wall_current_shares` reads `wall_current_A` from the model, and two tests read its attributes |
| 8 | Nit | `src/nanopnp/cli/export.py:47` | Axis 1. The refusal read "stage 'charge''s artefact". Confirmed | Fixed (`5180985`): "the 'charge' stage's artefact" |

The fix commit is `5180985` (`fix: close the review gaps in the run's export`). The drop commit is `106161a`. This
report is its own commit.

## Checked and found true

- **The wall current's form, sign and unit (RUL-7.11-2; VER-96 (e)).** `wall_currents` integrates
  `|j_i · n| r` over the fluid cells' element boundaries, with an order-0 `FacetFESpace` marker set on `wall`. Each
  wall edge is read once, from its fluid cell; the solid's side holds no concentration. `density * normal` is the
  inner product of two 2-vectors, the absolute value makes the normal's orientation irrelevant, and
  `2π · 10⁻¹⁸` turns A m⁻² · nm² into A. VER-96 (e)'s closed form `2πRL · z_i² F D_i⁰ c₀ α / L₀` fails a lost
  `r`, a lost `2π`, a density read from the solid's side, and the reservoir's outer wall. Its integrand is
  constant on the wall, so it cannot see the quadrature order. Measured here: NGSolve's element-boundary default
  is exact to degree 5 and `bonus_intorder=1` to degree 7, so `WALL_CURRENT_ORDER` 6 is reached as the comment
  says. The measurement gates nothing.
- **One sampling path (IF-07's NOTE; VER-96 (a), (b)).** `fields_of` and `export_fields` both call
  `_sampled_with_densities`, with `own_nodes=True`, so a third-order run exports its ten nodes. `fields` describes
  each sampled field of its own set, and `wall_current_A` is the fields file's. `export_solution` is the body
  `ReportStage._export` had. `ReportArtefact` adds `export_schema` to its parameters only where it exports, so a
  run that asks no `fields` keeps its key.
- **The cubic's node order (RUL-7.11-1; VER-96 (d)).** The test checks each third-point and the centroid against
  the corners in VTK's order, and each nodal value against the known cubic. A permutation of the edge nodes fails
  it.
- **VER-96 (a)'s refusal.** `test_run_export.py` checks the `StoreError` of a store without the solve. It is not a
  numerical gate, but VER-96 (a) names it, so it stays.
- **χ's export (REV-45).** `export_solid_fraction` copies the stored `eps_r.npz` and writes a `solid_fraction`
  document whose `sha256` is the copy's. A derived χ's notes name `transition_nm` and `held_at_one` from the key's
  `parameters["fields"]["eps_r"]`. A supplied χ names its document.
- **NUM-16's floor (D6).** `test_num16_a_ladder_without_the_residual_floor_converges_unforced_to_the_same_state`
  replaces each rung's settings with `NewtonSettings(absolute_tolerance=0.0)`. `default_ladder` sets no
  `settings` of its own, so nothing else moves. It applies NUM-16's per-field measure, with the floor at
  `field_floor_ratio · max(‖u‖, 1)`.
- **VER-03 (D7).** Each changed tolerance is tighter than the one it replaces: 5 × 10⁻⁵ against 1.9 × 10⁻⁴ to
  5.0 × 10⁻⁴ on the three wall values, and half a unit of the last digit against 10⁻³ relative on the five bulk
  values. `pytest.approx` with `abs` alone applies no relative tolerance. `ε_r(5.3 M)`, computed 42.6695, is
  within 5 × 10⁻³ of 42.67.
- **The specification.** IF-07, its NOTE, NUM-08's tolerance and NOTE, NUM-16's two NOTEs, §6.4.1's sentence,
  VER-03's row, VER-96, VER-97 and its NOTE, §3.1's and §5.3.3's NOTEs agree with the code. `{}` for a mesh with no
  `wall` is the NOTEs' "none". The changelog fragment, the guides and the two knowledge concepts state the
  measured numbers the plan's Outcome records.
