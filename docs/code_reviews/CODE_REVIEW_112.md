# Code review 112: WP6.16, VER-17 on a 3D mesh

2026-11-29 · PR #640, branch `ccr-c673cc9f-c36jx2`, head `69a0fa8` on base `0cd601d` · scope: the package's 15
commits, 31 files, +885 −123, read from `git diff 0cd601d...69a0fa8`, against [the plan](../plans/phase-6/wp6.16-ver-17-on-a-3d-mesh.md),
VER-84 (new), VER-17, NUM-17, NUM-24, NUM-27 and its NOTEs, QR-12, CON-01's NOTE, VER-08, §8.2.62 BL4 and §8.2.66
BP1 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the `/code-review` hunt's seven findings ·
status: completed.

Probes: every `GateViolationError` raise site and the sampler's dimension check, read; every caller of
`reaction_flux_currents` and every `2π` in `src/`; `post/forces.py`'s measure handling; NUM-27's NOTEs and the
`two_pi_included` field's readers. Tests run: `tests/tier1/test_indicator.py`, `test_forces.py`, `test_measures.py`,
`test_qoi.py` and `test_gates.py`, all passing after the fixes. No benchmark, sweep, `gate.sh run` or `--nightly`;
VER-84 was not re-run. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Low | `src/nanopnp/numerics/measures.py:107`; `src/nanopnp/post/qoi.py:44`; `tests/tier1/test_forces.py:157` | Axis 1 and 3 (NUM-27's NOTE: the `2π` restored once; hunt H4). `Measures.azimuthal_factor` returned its own `2.0 * math.pi` while the forces read `qoi.TWO_PI`, a second copy; `test_num27_the_azimuthal_factor_is_defined_in_one_place` checked the forces against `qoi` alone, so the currents' factor had left the invariant it states. Confirmed | Fixed: one constant, `numerics.measures.TWO_PI`, returned by `azimuthal_factor` and re-exported by `post.qoi`; the test holds `forces.TWO_PI is qoi.TWO_PI is AXISYMMETRIC.azimuthal_factor`. The quantities-of-interest concept names the constant |
| 2 | Low | `tests/tier1/test_indicator.py:132-141`; `knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md:131` | Axis 2 and 3 (D2; VER-84's NOTE: "an indicator along another coordinate fails its own check"; hunt H6). The concept's claim that a step along `y` on the 3D mesh fails `check_indicator` was tagged with a test that built the `z` step alone, and its comment claimed the same. The silent failure D2 removes, the 2D code's `ngs.y` on a 3D mesh, was untested. Confirmed | Fixed: the test sets a step along `ngs.y` on the fluid and asserts `IndicatorError` from `check_indicator`, a numerical gate (NUM-24); the comment now says what the step is |
| 3 | Nit | `tests/tier1/test_gates.py:510-512` | Axis 1 (§8.2.13 N1: a refusal is tested only where it is a numerical or physical gate; hunt H7). The sampler's refusal of two names on a 3D mesh validates an argument: the points take the mesh's own dimension either way, so only the diagnostic's labels are at stake. Confirmed | Dropped in its own commit, `test: drop tests outside the test scope`; the plan's Verification row says so |
| 4 | Medium | `src/nanopnp/post/qoi.py:381` | Axis 2 (NUM-27's new NOTE: "a planar 2D integral … has no SI current, so the extraction refuses that measure"; hunt H2). `reaction_flux_currents` defaults `measures` to `AXISYMMETRIC`, and a `ModelSolution` carries no measure, so a planar 2D solution passes `require_dimension` and gets `2π` restored without an error. No caller in the tree reaches it (the planar 2D tests take `boundary_reaction_flux`), and the default was the behaviour before the package. Confirmed, unreachable today | Left to the author: the default is D3's. Recommendation: make `measures` a required keyword, as `indicator_currents`, `indicator_eof` and `extract` take it, so a planar caller meets `azimuthal_factor`'s refusal; eleven test call sites pass `AXISYMMETRIC`. A small edit, but it reverses a plan decision |
| 5 | Medium | `src/nanopnp/post/forces.py:246`, `:283`, `:511`, `:564`, `:589`, `:782` | Axis 3 ("never return a plausible wrong answer"; hunt H3). The forces restore `TWO_PI` under any measure: under the planar 2D measure they report a per-unit-depth force times `2π` with no error. Under `PLANAR_3D` the stress tensors' `ngs.Id(2)` and the normal's `(ngs.x, ngs.y)` meet 3D fields, which NGSolve is likely to refuse, not shown. Before this package; every forces test runs `AXISYMMETRIC`. Doubt | Left to the author: D3 and *Out of scope* keep the forces out of this package. Recommendation: refuse a non-axisymmetric measure in `post/forces.py:_integrands` until the forces are built in 3D, in the package open decision 23 opens or a chore before it |
| 6 | — | `src/nanopnp/post/qoi.py:393` | Hunt H1: `summary()` records `two_pi_included: True` under `PLANAR_3D`, where nothing is restored | Refuted. NUM-27's first NOTE asks a reported quantity to state whether the full `2πr` Jacobian is in it, and under the planar 3D measure the integral is the volume's, so it is; D3 rules the field stays true. No stage extracts under `PLANAR_3D` (every stage builds `AXISYMMETRIC`, and no case can ask for 3D), so no manifest carries a 3D current |
| 7 | — | `src/nanopnp/numerics/gates.py:35` | Hunt H5: the strict `zip` in `_where` raises `ValueError` inside `GateViolationError.__init__` on a length mismatch | Refuted. Each of the four raise sites passes its sampler's own `coordinates` and a location from that sampler, and `_build_points` refuses names whose count is not the mesh's dimension, so the two lengths are equal on every gate's path. The strict `zip` is item 1's choice: a loud error over a silently dropped coordinate, the fault D1 removes |

The fix commit is `fix: close the review gaps in the restored factor and the 3D indicator`; the drop is
`test: drop tests outside the test scope`; this report is `docs: code review 112`.

## Checked and found true

- **D1, the sampler.** A tetrahedron gives its four vertices, `C(4, 2) = 6` edge midpoints and its centroid; the
  owners tile the centroids once an edge, so each midpoint is pulled into its own element; a triangle's points are
  unchanged: its three edges are the same pairs in another order, and the rounded points pass through
  `np.unique`, which sorts them, so the array and every tie-break of `argmin` are as before. Every `location` is the sampler's whole row; no `[0]`, `[1]` indexing remains.
- **D2, the indicator.** `axial_indicator` steps along the mesh's last coordinate, the one `geometry_of` calls
  axial; `cis` at `+z` in 3D as at `+y` in 2D, so the sign convention holds.
- **D3, the factor.** `2π`, 1, and a refusal under `planar`; every current, flow and reaction-flux scale in
  `post/qoi.py` reads it; both routes take the same factor, so NUM-26 is blind to it and VER-84's absolute
  comparison is what catches a wrong one (a factor of 6.3 against 2 %).
- **VER-84.** The row, its NOTE and the test agree: `a` 2 nm, `L` 13 nm, `R` 50 nm, wall 0.5 nm, `R/6` with no
  marker and `R/12` under `slow` (BP1), `pnp` classical at 1 M and 25 mV, `SplitGmres`, the gates on through
  `CoupledModel.solve`, `G > 0` and within VER-17's `TOLERANCE` of 0.02, the conductivity the model's own. A
  current referenced to `trans` fails the sign check; the closed form is VER-17's radius form with Hall's `1/(2a)`.
- **The test scope.** The other added tests are numerics: the sampler's nodal set and its location in 3D, the
  restored factor, the 3D indicator, the 3D flow rate with the dimension refusal of the reaction-flux route (a
  measure's CON-01 refusal, a physical gate), and VER-84.
- **The records.** NUM-27's NOTE, CON-01's NOTE, Appendix A's CON-01 row, `holds-now.yaml`'s BL4 and BP1, the
  two concepts and `CHANGELOG.md` state what the code does.

## Not assessed

- VER-84's numbers on either mesh and the trial's measure: not re-run; read from the plan's Outcomes.
- The prototype branch `prototype/wp6.16-flow-3d`: never merged, gates nothing (D6).
