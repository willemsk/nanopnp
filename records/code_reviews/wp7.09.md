# Code review wp7.09: the model's open terms

2026-12-03 · PR #714, head `52a0fd6` on base `e097912` · scope: the package's diff, `git diff e097912...52a0fd6`
(55 files), against the plan
[`docs/plans/phase-7/wp7.09-the-models-open-terms.md`](../plans/phase-7/wp7.09-the-models-open-terms.md),
FR-25, NUM-02, NUM-04, NUM-16, NUM-18, NUM-28, NUM-29, PHY-07, PHY-08, PHY-16, PHY-20 to PHY-23, QR-13, VAL-16,
VAL-17, VER-12, VER-18, VER-22, VER-31, VER-42, VER-59, VER-62, VER-77, VER-80 to VER-82, RUL-7.09-1 to
RUL-7.09-3 and §8.2.13 N1, with the main session's question on item 7's fold · reviewer: `np-reviewer`, Opus 5.5
at high effort, with the session's `/code-review` hunt (8 findings) as input · status: completed.

Tests run after the fixes: `test_kernel`, `test_switches`, `test_forces`, `test_dielectric_field`,
`test_nernst_planck`, `test_flow`, `test_physics_models`, `test_extensions`, `test_model_interface`,
`test_corrections`, `test_electrolyte`, `test_case_leaves` and `test_stability_golden` in `tests/tier1`, and
`test_mms`, `test_force_routes`, `test_user_testing_sessions` and `test_current_routes` in `tests/tier2`: 316
passed. The commit hook ran Tier 1 at each commit. No `gate.sh run`, `--nightly`, `--slow`, benchmark or sweep:
`test_term_effects.py` (`slow`) and `test_exclusion_2wcd_walk.py` (`nightly`) were edited and not run. Line numbers
are from the reviewed head.

## Findings

1 to 8 are the hunt's findings, in its order; 9 to 11 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/physics/stabilisation.py:517` | Axis 3 (NUM-14's flow stabilisation against PHY-07's NOTE). With `physics.density_continuity` on, the exact solution has `div u = −u·∇ϱ/ϱ`, but grad-div still penalises `τ_c (div v)(div u)`. The penalty is no longer residual-consistent: it pulls the velocity towards zero divergence, against the term. The error scales with `τ_c = Re ϱ‖u‖h/2`. `Re` is about 6 × 10⁻⁴ here, so the error is small and vanishes with `h`, but it is not zero. Phase 12 will run NUM-14's `reference` mode against published currents and will decide the term then. Every measurement of this package ran `stabilisation: none` (the five ClyA cases, example 02 and the guard), so no recorded number carries the error. Not measured: the manufactured solution under `reference` did not converge in Newton's 100 iterations (update 9.5 × 10⁻⁷ against 10⁻⁶), so the review did not separate the error from that. Confirmed in form | Left to the author. Recommendation: before Phase 12, give `FlowState` the continuity residual over `ϱ̃`, summed from the continuity slot's terms in force, and have grad-div penalise it. That record is one the `stabilisation` door takes, so the change goes into `CHANGELOG.md`, and NUM-14's NOTE needs a sentence. Until then, the case check could refuse the switch under a flow stabilisation, which amends PHY-07's NOTE. Either change moves the switch's contract (RUL-7.09-1) or an extension record, so neither is a small edit |
| 2 | Important | `src/nanopnp/physics/flow.py:58` | Axis 3 (QR-12). Build `epnp-ns` through the API with `density_continuity=True` and a density correction of `none`. `Side.density` is then the number 1.0, and `state_gradient` raised `AttributeError: 'float' object has no attribute 'Diff'` at assembly (probed). The case check refuses the case, but `CoupledModel` and `validation.terms.switched` do not. Confirmed | Fixed (`fd9448a`). A density that no fit moves is a number, and its gradient is zero, so the term returns None, as `dielectric_force` does where its density is zero. The probe now solves |
| 3 | Important | `src/nanopnp/physics/nernst_planck.py:183` | Axis 3 (PHY-07; PHY-22's NOTE). `state_gradient` took the wall distance's part only under `permittivity_reads_wall`. But a correction file may give the density a wall fit (`DensityBlock` inherits `fw`), and `mass_density` evaluates it. Under such a file, `u·∇ϱ` lost `∂ϱ/∂d ∇d` near every wall, silently. With no concentration fit the term was zero, though the manifest recorded the deviation. Probed with a density wall fit: the `z` component was 0 against the field's own 0.274. Confirmed | Fixed (`fd9448a`). `state_gradient` takes `reads_wall`, which defaults to the permittivity's flag. `density_continuity` passes the new `density_reads_wall`, and the probe now gives 0.274. The two docstrings that said the density carries no wall correction now say it takes its wall fit where the file gives one |
| 4 | Nit | `src/nanopnp/validation/terms.py:46` | Axis 2. The claim: on `pnp-ns`, `switched(run, density_continuity=True)` solves the same model, while the provenance says the switch is on | Refuted. `dataclasses.replace` runs `CoupledModel.__post_init__`. That refuses a switch off its default whose terms the model does not list. Probed: "physics.density_continuity is true, but 'pnp-ns' lists no term 'Density continuity'". This is the `InvalidValueError` the docstring promises |
| 5 | Nit | `tests/tier2/test_term_effects.py:86` | Axis 1 (§8.2.13 N1: a new test says which silent failure it catches). The test only logged `MOVES`. Its name said what it measures. NUM-04's NOTE and REV-223's closure both rest on "no compared quantity moves by 10⁻³", and nothing would fail if a later change made one move. Confirmed | Fixed (`fd9448a`). The test is now `test_num04_the_density_continuity_moves_no_compared_quantity_by_the_bound`. It writes its record, then asserts that no quantity's relative change reaches RUL-7.09-3's 10⁻³. The plan's *Verification* row says so. The recorded table passes it (largest 2.25 × 10⁻⁴). Not run (`slow`) |
| 6 | Nit | `src/nanopnp/physics/terms.py:148`, `:156`, `:229` | Axis 2 (D7; REV-255). The Equations note wrote `f^w = 1` for `ε_r,f` and `ϱ` from a hard-coded `wall=False`. A correction file may give either a wall fit, and the solve honours it (`permittivity_reads_wall`, finding 3). The note then claimed something the run contradicts. Confirmed | Fixed (`fd9448a`). The claim and `Corrected.wall` are gone. The clamps sentence now reads "with its bulk part off, or no bulk fit, `f^c = 1`, and with its wall part off, or no wall fit, `f^w = 1`", which holds for any file |
| 7 | Nit | `src/nanopnp/physics/flow.py:59`; `terms.py:107`, `:161`; `validation/mms.py:408` | Axis 1 (§8.4.2; `.claude/rules/python.md`). New docstrings and a comment cited PHY-07, PHY-10 and PHY-22. Confirmed for those four | Fixed (`fd9448a`): each describes the behaviour without an identifier. Left as they are: the schema description at `io/case.py:659` and the refusal reason at `io/switches.py:97`. They are user-facing text, not docstrings or comments, and they follow the file's existing descriptions (PHY-16, PHY-18 and PHY-20 at `io/case.py:146`, `:509` and `:555`) and the refusals that cite NUM-03 |
| 8 | Nit | `src/nanopnp/physics/coupled.py:35`, `:63` | Axis 1. `PORE_CHARGE_FORCE` was a `str` in `physics.coupled` and a `Term` in `physics.terms`, both public, joined by an alias on import. Confirmed | Fixed (`fd9448a`). The record is `terms.PORE_CHARGE_FORCE_RECORD`, so the alias is gone. Item 5's outcome names it |
| 9 | Important | `src/nanopnp/physics/nernst_planck.py:172` | Axes 2 and 3 (NUM-02; PHY-07). `state_gradient` multiplied `∂expr/∂(unknown)` by `variables.gradients`. Under NUM-02's log branch those are `∇c̃_i = c̃_i ∇w_i`, while the unknown is `w_i`. So the sum was `Σ c̃_i (∂expr/∂c̃_i) ∇c̃_i`, which is `c̃_i` times too large. The plan's grounding said the function "gives `grad(rho~)` under NUM-02's both branches". The permittivity's callers refuse the log branch, but nothing refuses `density_continuity` with `log_variables`, so `u·∇ϱ` was silently wrong by a factor `c̃_i`. Probed: twice the gradient at `c̃ = 2.1`. On the manufactured solution with the log branch, the velocity stalled at an error floor of 8.5 × 10⁻⁵ (rates 1.71 and 0.05). Confirmed | Fixed (`fd9448a`). Each derivative in the unknown multiplies the unknown's own gradient. That is the same expression on the primitive branch, so no pin moves. Under the log branch the velocity converges at rates 3.52 and 3.04. Test added: `test_ver18_the_density_continuity_differentiates_in_the_log_branchs_unknowns`, which fails on the reviewed head |
| 10 | Nit | `tests/tier2/test_exclusion_2wcd_walk.py:74` | Axis 3 (REV-257; what a measurement can pass for the wrong reason). The walk logged `χ ∇ε_p`'s axial force over `model.fluid`, the electrolyte, where `χ` is zero. So the force was zero by construction. REV-257's *Fixed* line recorded that 0 pN as the measurement, while the force sits in the exclusion layer: +0.022 pN by item 7's probe. Confirmed | Fixed (`fd9448a`). The integral runs over every material, which reads the exclusion layer's force, because `∇ε_p` is zero in each solid and `χ` is zero in the electrolyte. REV-257 records the +0.022 pN, below NUM-29's 0.1 pN. Not run (`nightly`) |
| 11 | Nit | `tests/tier1/test_switches.py:194` | Axis 1 (§8.2.13 N1). `test_ver82_the_density_continuity_without_its_partner_is_refused_by_the_case_check` tests an input-validation refusal. The model's construction refuses the same pair, so no silent failure is left for it to catch. That model test is kept, as VER-82 (a) asks. Confirmed | Fixed (`3d6ad9e`, `test: drop tests outside the test scope`). The plan's item 1 listed it, as delivered |

The fix commit is `fd9448a` (`fix: close the review gaps in the density continuity, the drawn equations and the
measurements`). The drop commit is `3d6ad9e`. This report is its own commit.

## Item 7's fold: `--update`, not `--replace`

The question: is the departure from the plan a finding? It keeps VER-62's and VER-80's intent, and it is not a
finding.

- **`--replace` could not have folded.** `fold` keeps a known walk's other meshes under `--replace`. Those three
  meshes hold the old blend's values, 1.32 × 10⁻⁴ to 1.38 × 10⁻⁴ from the new pin (recomputed from the hex
  values). A spread that size argues a mesh-moved tolerance of about 1.4 × 10⁻³, above the 10⁻³ ceiling, so
  `fold` raises `FoldError`. The plan's step could not be run as written.
- **`--update` is VER-62's own fold for a re-pin under the bound.** It keeps the record of the reference
  environment as the pin, and drops each mesh that would argue a tolerance above the ceiling. VER-62 takes
  WP7.09's advance ruling "in the same shape" as the dependency ruling, which names this fold. The ruling's
  three conditions are met: the old pin held to 5.7 × 10⁻¹⁵ with D5 undone, the largest move is 1.25 × 10⁻⁴, and
  Tier 2 is unchanged.
- **The result is stricter, not looser.** With one mesh, the walk has no mesh-moved tolerance. In the reference
  environment, every mesh but the pinned one fails as unseen, as it did before. Elsewhere, a dropped mesh now
  fails and prints its record to fold, where before it passed within 5.5 × 10⁻⁴. Nothing that should fail now
  passes. CI caps NumPy's dispatch at X86_V3 (`.github/workflows/ci.yml:61`), so the X86_V4 mesh arises only off
  CI. A non-reference leg that deploys a dropped mesh goes red once, and is folded under VER-62's rule.

## Checked and found true

- **VER-18's new solution catches the term.** Run outside the suite on the head: with `u·∇ϱ̃` mis-signed, the
  velocity stalls at 4.0 × 10⁻³ (rates 0.007 and 0.0002); with the term left out, at 2.0 × 10⁻³. Both fail the
  test's 2.8 and 10⁻⁴. The term is 3.9 × 10⁻³ of the continuity row, against the test's floor of 10⁻³. The
  source writes `−(ϱ̃ div ũ + ũ·∇ϱ̃)` in SymPy, independently of the kernel's chain rule. The density is the same
  fit, since the driver is asserted inside the fit's range, where the clip is the identity.
- **The continuity row's sign.** `coupled_slots` closes the slot with `−q · total`, and the term enters the total
  with a plus, so the row is `−∫ q (ϱ div u + u·∇ϱ) r dr dz`, as NUM-04's NOTE says. The `r` weight is the
  slot's measure, and `div` carries `u_r/r` under the slot's singular rule.
- **NUM-28's pore-charge force.** `−ρ̃_pore ∇φ̃` is in the units of `S Σ z_i c̃_i`: Poisson's `fixed_charge`
  subtracts `charge.density` beside `S Σ z_i c̃_i`. So it is subtracted from `F^em` on the scale of the ionic
  density, at the charge's own rule order and over the fluid alone. `F^hd` takes none, since no model's momentum
  lists the term. VER-22's new case is an independent oracle: the surface route reads no density. The test
  asserts that the fluid charge's own work, about 1.6 pN, exceeds NUM-29's 0.1 pN, so omitting the term cannot
  pass.
- **D5's field.** The H1 space on the materials without a permittivity numbers its degrees of freedom as the
  mesh's vertices, and the function asserts that count. The solids keep their own constant and a zero gradient,
  so `χ ∇ε_p` vanishes in them. `test_phy20_…` checks the field's values at three points per element against the
  vertex interpolant, and its gradient against the plane through the vertices, to 10⁻¹².
- **The switch's records (VER-82).** The key is dropped from the case artefact and from `model_options` while it is
  off. `DEFAULT_CASE_HASH` is unchanged and asserted. `OPERATOR_KEYS` and the stored descriptor carry it. Every
  registered declaration states its values: `pnp-ns` and `pnp` state `(False,)`.
- **No pin moves for the fixes.** On the primitive branch, `ops.grad(variables[name])` is the same expression
  that `variables.gradients[name]` held. The shipped file gives the density no wall fit. So the guard walks'
  numbers are untouched.
- **Prose (§8.4.2).** After finding 7, the new public names in `src/` have docstrings without history or
  identifiers. The tests have none. The comments say why.
