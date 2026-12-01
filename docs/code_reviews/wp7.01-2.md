# Code review wp7.01-2: the stage-5 region's grid

2026-12-01 · PR #684, head `1241356c` on base `aa3b13cd` · scope: the ship's item-10 diff, `git diff
aa3b13cd...1241356c` (10 files: `6c86db00`, `fcc3f683`, `97736811`, `0e066ec8`, `1241356c`), against the plan
[`docs/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md`](../plans/phase-7/wp7.01-python-312-ci-and-dependencies.md),
the hand-off note, RUL-7.01-5, FR-09, FR-10, VER-59, VER-62 and §5.2.2 · reviewer: `np-reviewer`, Opus 5.5, a diff
review at medium effort (§8.2.56 BF8), no hunt · status: completed.

Tests run: `tests/tier1/test_region.py`, `tests/tier1/test_exclusion_shell.py`, `tests/tier1/test_mesh_gmsh.py`,
`tests/tier1/test_mesh_profile.py`, `tests/tier1/test_knowledge_arithmetic.py` and
`tests/tier2/test_exclusion_keys.py`, all passing after the fixes. No `gate.sh run`, `--nightly`, walk, benchmark or
sweep. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Minor | `src/nanopnp/geometry/region.py:1034` | Axis 3 (§5.2.2; "assert, don't hope"). The profile is validated as a simple loop with no repeated vertex when it is built, before `on_grid`; the rounded points reach `build_region` unchecked. Two vertices within half a grid step of each other, which `PoreProfile` accepts, round onto one point and hand OpenCASCADE a zero-length edge; a crossing can appear the same way. Confirmed on a six-vertex profile with vertices 3 × 10⁻¹⁰ nm apart | Fixed (`a9f7792f`): `profile.check_loop` (the constructor's two checks, now public) runs on the rounded points, and a failure raises `RegionGateError` at the gate `profile on the grid`; `test_ver62_a_profile_whose_rounding_repeats_a_vertex_is_refused`. A move across the axis cannot happen: `r ≥ 0` rounds to `r ≥ 0` |
| 2 | Nit | `tests/tier1/test_region.py:397` | Axis 1 (§8.2.13 N1: a test catches the failure its name says). The test derives no exclusion shell, so removing the loop's `on_grid` (`region.py:1065`) left it green | Fixed (`a9f7792f`): it derives a shelled parallelogram and asserts its loop lies on the grid |
| 3 | Nit | `specification/05-software-design/02-pipeline-stages.md:495`; concept `:49` | Axis 2 (§5.2.2 NOTE). "A vertex moves by at most 5 × 10⁻¹⁰ nm" is the bound per coordinate; a vertex moves by up to 7.1 × 10⁻¹⁰ nm | Fixed (`a9f7792f`): both say a coordinate, the concept gives the vertex's bound too |
| 4 | Nit | `specification/05-software-design/02-pipeline-stages.md:495`; concept `:62` | Axis 2 (point 3: the 0.5 % limit stated honestly). The sum of the moves over the step is the expected count of midpoints inside the moves, an upper bound on the chance, for a grid offset uniform over the step; the text gave it as the chance | Fixed (`a9f7792f`): "at most 0.5 %, up to one derivation in about 200" |
| 5 | Nit | `knowledge/06-numerics-fem/netgen-meshes-a-round-off-move-of-a-region-apart.md:31` ff. | Axis 1 (CLAUDE.md, *Durable learnings*). The measured claims carried footnotes but no `[verified]` mark, and the midpoint paragraph no source | Fixed (`a9f7792f`): each measured claim is marked `[verified]` with its footnote; the new test is listed `[tested:]` |

## Checked and found true

- **Every coordinate reaching the mesher is on the grid.** The model-frame profile, the chord's ends and the
  exclusion loop are rounded; `axis_split_nm` is the profile's own extreme `z`, so on the grid; `junction_nm`,
  `clearance_nm` and the shell's `distance_nm` are measurements read by gates and the record, not by
  `build_region` or `apply_sizes`; the thickness, centre and reservoir radius are the case's values, computed by no
  vector instruction. The recorded `clearance_nm` and shell distances describe the unrounded chord and loop, within
  7.1 × 10⁻¹⁰ nm, far inside every gate's margin.
- **The key (point 2).** `grid_nm` enters `KEY_CONSTANTS`, so the region key moves and the mesh, charge and solve
  keys follow it; `NETGEN_KEY` is re-recorded for that reason alone. Only `KEYS_V05` was re-recorded; the bbca737
  rebuild drops `grid_nm` from the constants as it drops the lattice record and the solve's later keys, and `KEYS`,
  `RECORD_SHA256_WITHOUT_AREAS` and the other record hashes are unchanged and still match.
- **The pins (point 4).** The fixture's chord, `1.981845238`, is `1.98184523809…` on the 10⁻⁹ grid, held at the
  same `abs=1e-12`; no tolerance moved. The VER-62 test's midpoint guard (every coordinate more than 10⁻¹² nm from a
  midpoint, noise of 10⁻¹³ nm) makes it deterministic, and with `centre_z_nm` 0 the model frame changes no
  coordinate.
- **Out of scope here.** The three nightly walks' unseen meshes, to be re-pinned from the full run; `number_stability.json`
  is untouched.
