# Code review wp7.06: the shell's numbers into the library

2026-12-03 · PR #705, head `f6e5898` on base `981801b` · scope: the package's diff, `git diff 981801b...f6e5898`
(31 files), against the plan
[`docs/plans/phase-7/wp7.06-the-shells-numbers-into-the-library.md`](../plans/phase-7/wp7.06-the-shells-numbers-into-the-library.md),
QR-13, VER-44, VER-60, VER-61, VER-65, CON-10, CON-12, RUL-7.06-1, RUL-7.06-2 and §8.2.13 N1 · reviewer:
`np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (5 findings) as input · status:
completed.

Tests run after the fixes: `test_figures`, `test_mesh_quality`, `test_scenes`, `test_deployed`, `test_layering` and
`test_backend_guard`, all in `tests/tier1`: 82 passed. The commit hook ran Tier 1 at each commit. No `gate.sh run`,
`--nightly`, benchmark or sweep. Line numbers are from the reviewed head.

## Findings

1 to 5 are the hunt's findings, in its order; 6 is this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/post/deployed.py:61` | Axis 1 (§8.4.2: a docstring says what the function does). `deployed_coefficient` names only "no such coefficient" as its `UnknownNameError`. Given `None` for a mesh or stage-7 artefact the case needs, it also raises `UnknownNameError`, through `mesh.ingest.deployed_mesh` or `charge.stage._missing_stage` and `_missing_derived`. Those messages say "run the pipeline through 'charge' first", so the error is not silent, but a caller that tells the two cases apart by type cannot. The shell keeps its `MissingFileError` for an artefact the store lost (`gui/render.py:_deployed`), as D3 asks. Confirmed | Fixed (`d4a115c`): the docstring names the second cause. Raising `MissingFileError` in the library instead would add a refusal that D3 leaves to the shell |
| 2 | Nit | `src/nanopnp/post/scenes.py:76`, `:90` | Axis 1 (`.claude/rules/python.md`: requirement identifiers are not written in prose). The two comments moved from `gui/render.py` name NUM-09 and IF-07. Confirmed | Fixed (`d4a115c`): the identifiers are gone and the reasons are kept. The `§5.4.3` section reference stays |
| 3 | Nit | `src/nanopnp/gui/web/meso.py:159` | Axis 1. The claim is that `MesoModel.charge_scale` now reads the whole `charge.elements.npz` for two keys. | Refuted: measured on a synthetic file of 121,000 elements and 61,000 vertices, `ElementMeans.read` takes 6.3 ms and a read of `values` and `units` alone 0.8 ms. The 99th percentile takes 1.4 ms. `kept` caches the result per file and mtime, so the cost is paid once per file written. A second reader of the layout would undo D3's one reader and writer for less than a frame |
| 4 | Nit | `tests/tier1/test_figures.py:325`, `tests/tier1/test_mesh_quality.py:346` | Axis 1 (§8.2.13 N1; §7.1's NOTE on the test scope). `test_a_charge_scale_reaches_the_typed_span_else_the_clip_else_the_largest` and `test_quality_bar_counts_exactly_the_elements_its_click_fills` test display rules. So do two more of the package's tests: `test_a_field_map_scale_is_signed_only_where_the_values_and_the_nodes_cross_zero` and `test_axial_cuts_share_the_z_every_run_and_the_window_cover` (`test_figures.py:302`, `:335`). The second only adds the span of a comparison chart, and `field_at` has its own tests for the values it reads. None of these is physics, numerics, a core mechanism or a guard. D7, "each number has a Tier 1 test", is a decision of the plan, and the plan cannot widen the specification's scope. Confirmed | Fixed (`a38954e`, `test: drop tests outside the test scope`): all four are dropped. Review verifies RUL-7.06-2 (below). The plan's *Verification* rows for `test_figures.py` and `test_mesh_quality.py` still list them, as delivered |
| 5 | Nit | `docs/plans/phase-7/current.md:22` | Axis 1. There are two blank lines under `## Position`. The base already had them. Confirmed | Fixed (`d4a115c`) |
| 6 | Nit | `tests/tier1/test_structure_axis.py:773` | Axis 1 (§7.1's NOTE: a refusal is tested only where it is a numerical or physical gate). `test_the_membrane_offset_warns_only_beyond_its_tolerance` tests a warning. The warning is the survey's "membrane-offset gate". It catches a pore registered off its membrane, which would otherwise give a wrong geometry silently. Doubt | Kept: it is a physical gate that warns and does not refuse. The two angle tests are kept too, because `axis_of_angles` writes the axis that a walk orients by into the case, and the shell reads `angles_of_axis` back into it |

The drop commit is `a38954e`. The fix commit is `d4a115c` (`fix: close the review gaps in the library's deployed
coefficient and scenes`). This report is its own commit. The other new tests are in scope:

- `test_deployed.py` and `test_charge_fields.py`'s block means hold the deployed coefficient, its element means and
  the charge map's blocks to the record's `q_mesh_e` and the lattice's `w_z · values · w_r` at 10⁻¹² (VER-60). The
  element means are checked against a straight triangle's volume of revolution, which is a separate route from the
  quadrature that took them.
- `test_scenes.py` is the test that RUL-7.06-1 requires: a scene against the solved field at its nodes, on a
  primitive run and a logarithmic one. A scene of ln c, an unscaled field or the whole mesh for a concentration
  would sample other extremes.

## Checked and found true

- **The moves are verbatim (D2, D3, D9).**
  - The body of `deployed_coefficient` is today's from `deployed_mesh` on, with both refusal texts unchanged.
  - `element_means` is today's two `ngs.Integrate(..., element_wise=True)` lines at `deployed.order`, the
    coefficient times `x` (r) over `x`. No `1/r` form is involved, the measure is unchanged and the file's keys
    are unchanged.
  - `block_means` is `charge_image`'s sums, areas, plain means and centres.
  - `field_scene` and `coefficient_scene` are `render`'s and `render_charge`'s `Draw` calls with their domain,
    `exp`, `field_scale` and order. `_element_count` moved unchanged.
  - `ElementMeans.write` keeps the partial file `charge.elements.partial.npz` and its `replace`.
- **The scales (D4).**
  - `map_scale` is `_scale`'s body, and `MapScale.ends` and `.clipped` are what the shell reads.
  - `charge_image`'s `limit`, `clip` and `(−shown, shown)` equal `colour_scale(means).largest`, `.clip` and
    `.full()`. `colour_scale` drops zeros and non-finite values, and neither moves the largest size or a
    non-zero clip.
  - `render_charge`'s `max(|funcmin|, |funcmax|)` and its `(−1, 1)` fallback equal `colour_scale(sampled)`.
  - `reach(span)` equals `_span` and `pages.py`'s inline rule, whose last fallback `image.scale[1]` was the
    largest size or 1.
  - Both colour-scale rules stay, as §8.1 requires.
- **The cuts.** `axial_cuts` spans `CUTLINE_POINTS` (400, equal to `CUT_POINTS`) over the shared z in nm and reads
  through `sampled`, which is `field_at`, so its samples are the shell's.
- **The quality bars (RUL-7.06-2).**
  - `quality_histogram` counts `in_band` members over the edges `np.arange(11) / 10`. `_mesh_layer` fills with the
    same `in_band`.
  - Each edge survives the shell's band text `f"{low:.1f},{high:.1f}"` and `float()` exactly (checked for all
    eleven), so a bar's count is what its click fills.
  - Values outside [0, 1] and NaN are counted in no bar, as `np.histogram` with `range=(0, 1)` counted them.
- **The angles (D6).** `angles_of_axis` is `_angles_of` without the rounding, and gives azimuth 0 where `x` and `y`
  are both 0. The shell rounds and zeroes the azimuth at a rounded tilt of 0, as before. `off_membrane_nm` is
  `membrane_warning`'s test, signed.
- **Constraints.**
  - `gui/render.py` imports no `ngsolve`, `netgen` or `numerics`, and the `gui → numerics` row is gone (VER-61).
  - `gui` stays in `backend:` through `gui/web/selftest.py` (VER-65).
  - `post → charge`, `post → mesh` and `post → numerics` are rows already, and `post` is in `backend:`.
  - No `gmsh` import is added (CON-10), and no dependency is added (CON-12).
  - `physics/` is unchanged (QR-13).
  - No name joins `PUBLIC`, so `Registrar.API_VERSION` stays.
  - The changelog lists the removed `gui` names and the change of the bars.

## Not assessed

- The workbench in a browser: the Mesh tool's bars, the charge and field maps and the 3D viewers were checked by
  reading only. They should be seen drawn at the land.
- Tier 2 and the rest of Tier 1, which the land runs.
