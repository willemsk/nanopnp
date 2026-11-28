# Code review 106: WP6.13, VER-13 on a 3D mesh

2026-11-28 · PR #232, branch `claude/sweet-shannon-8vdgaf`, head `a33ebe0` on base `52d69fc` · scope: five commits,
19 files, +594 and −61, read from `git diff 52d69fc...a33ebe0`, against
[the plan](../plans/phase-6/wp6.13-ver-13-on-a-3d-mesh.md), CON-01 and its NOTE, VER-83 (new), QR-13 (§5.4.1's
NOTE), VER-07, VER-12, VER-13 and §8.2.62 BL4 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with five hunt
findings · status: completed.

Probes: at the head, `solve_pb_recorded` on the unit cube under `PLANAR_3D` with `nonlinear=True` raises
`ValueError: the gates sample a two-dimensional mesh; the planar3d measure's is 3D`, before any Newton iterate;
`Measures(symmetry="planar_3d").integrate(ngs.CF(1.0), cube)` raises `KeyError: 'planar_3d'`. Every caller of
`coordinate_names` in `src/` builds a `FieldSampler`. `uv run pytest` of `tests/tier1/test_measures.py`,
`test_charge_quadrature.py`, `test_kernel.py`, `test_stabilisation.py`, `test_nernst_planck.py`, `test_flow.py`,
`tests/tier2/test_axis_quadrature.py` and `test_axis_weight_order.py` after the fixes: 91 passed. No benchmark,
sweep, `gate.sh run` or `--nightly`; VER-83's own test was not run, its numbers read from item 2's Outcome. Line
numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Low | `src/nanopnp/numerics/measures.py:50-62` | Axis 3, QR-12 (no plausible wrong answer). `Measures.symmetry` was never checked: a misspelled symmetry integrated as planar at the base, dropping the `r` weight without a word, and at the head raises a bare `KeyError` from `dimension` in `integrate`, `geometry_of` and `coordinate_names`, which a caller catching `ValueError` misses. Hunt finding 4. Confirmed | Fixed in `d3b6ad2`: `__post_init__` raises a `ValueError` naming the three symmetries; `CHANGELOG.md` says so |
| 2 | Low | `tests/tier1/test_charge_quadrature.py:190-199` | Axis 1, §7.1 (no kept test is weakened). The 1D-mesh test lost its `PLANAR.integrate` assertion, the route CON-01's amended NOTE now refuses, and nothing took its place. Hunt finding 1. Confirmed | Fixed in `d3b6ad2`: the test asserts that `PLANAR.integrate` refuses the 1D mesh where the removed assertion stood. The `SEGM` rule's form on the 1D mesh stays asserted: `volume` takes no mesh (finding 3) |
| 3 | Low | `specification/03-requirements.md:321-327`, `CHANGELOG.md:40-42` | Axis 2, CON-01's NOTE. The NOTE says a measure SHALL refuse a mesh of another dimension, and `CHANGELOG.md` that "every solve" raises; but `Measures.volume` and `surface` take no mesh, so a form built from them outside the kernel's context, as the wall-distance forms of `physics/distance.py:43,96` are, assembles on any mesh. D2 places the refusal at each point where a measure takes a mesh, and the plan leaves `distance.py`'s 2D forms out of scope, so the code is the plan's and the text overstated it. Hunt finding 2. Confirmed | Fixed in `d3b6ad2`: the NOTE reads "wherever it is given one"; `CHANGELOG.md` says every model's solve through the kernel's context raises, and that a form from `volume` or `surface` is not checked. A refusal in `distance.py` would widen the package and is not made |
| 4 | Low | `docs/plans/current.md:32-41` | Axis 1, the *Not to be re-decided* list. To meet the 700-word cap the update dropped BL5 (the wind reads every drift) and BL7 with BM1 to BM3 (the log branch is a case key), which `docs/project/decisions.md` still holds in force and which WP6.15's ions in 3D may meet; the dropped BL2 re-pin rule (WP6.10 to WP6.12) and BC4 with BL3 are spent. Hunt finding 5. Confirmed | Fixed in `d3b6ad2`: the two bullets restored, the In brief trimmed to 697 words, `decisions.md` regenerated |

The hunt's findings:

| Hunt | Outcome |
|---|---|
| 1. The 1D-mesh test kept `volume` and lost `integrate` | Fixed in `d3b6ad2` (finding 2) |
| 2. `volume` and `surface` check no dimension; `CHANGELOG.md`'s "every solve" | Fixed in `d3b6ad2` by narrowing the text to the code (finding 3); the check in `physics/distance.py` is outside the plan's scope (*Out of scope*: its 2D forms) and no case's mesh reaches it in 3D, the adapters refusing one |
| 3. A nonlinear PB solve under `PLANAR_3D` sets up before it raises | Refuted: D4 rules that `coordinate_names` refuses `planar3d` wherever `src/` builds a sampler, so a Newton solve in 3D is refused at the gate it lacks. The probe raises a `ValueError` naming the gates' sampler and the dimension before any iterate; no number is returned. A second, earlier refusal would duplicate D4's, and WP6.15 lifts both together |
| 4. `Measures.symmetry` unchecked | Fixed in `d3b6ad2` (finding 1) |
| 5. `current.md` dropped BL5 and BL7 | Fixed in `d3b6ad2` (finding 4); BL2's re-pin rule, BC4 and BL3 are spent and stay dropped |

## Checked and found true

- **The closed form (VER-83).** Horner from `k = 20` down, `total = 1 + s/k² · total`, is `Σ s^k/(k!)²`, and with
  `s = r²/(4λ_D²)` it is `I₀(r/λ_D)`; at `s ≤ 4` the twentieth term is 2 × 10⁻²⁵. `I₀(r/λ_D)/I₀(a/λ_D)` solves
  `−∇²φ + φ/λ_D² = 0`, is `ζ̃` on the lateral face and has `∂_z φ = 0`, so the natural ends are the closed form's.
  Faces are named by `center[2]`, the lateral face's 0.5; `Curve(2)` precedes the space, built inside
  `solve_pb_recorded`.
- **The norm and the order.** The error and its scale are both `PLANAR_3D.integrate` at the extra order 3, order 8,
  over the curved mesh; `h = (V/N)^(1/3)` with `V` the meshed volume. A NaN error fails `min(orders) > 2.5`. Each
  silent failure the NOTE names (a straight mesh, order 1, a wrong weight or boundary value) is an error at order
  2 or flat, under the floor; the floor was fixed in the plan before the run (D6).
- **The measure (D1 to D3).** `PLANAR_3D` takes the planar branch of `radial_weight` and `_form_bonus`; the weight is
  1. `geometry_of` refuses before it reads `mesh.dim`. The `TET` rule enters the `intrules` dictionary by element
  type, so a 2D vector is untouched; `_check_rule_order` holds NUM-07's minimum of 3 on it. No form of this diff
  carries `1/r` (VER-07).
- **The tests.** The three new tests are in scope (§8.2.13 N1): a refusal that stops a plausible wrong answer
  (`AXISYMMETRIC` on the cube gave `∫x dV` and a potential), a stated rule's exactness, and an analytic benchmark.
  None is dropped.
- **The records.** VER-83's row and NOTE, CON-01's NOTE and Appendix A's row with 67 of 87 covered, BL4's
  `holds-now.yaml` entry, the knowledge entry with its two `[tested:]` marks and its footnote, and the log line
  say what the code does.

## Not assessed

- VER-83's three solves, their errors, time and memory: read from item 2's Outcome, not repeated.
- The memory of VER-83's 1.5 GiB beside other tests under `pytest -n auto` on CI's runner.
