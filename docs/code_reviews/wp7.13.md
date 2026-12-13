# Code review wp7.13: the mesh-error estimate

2026-12-04 · PR #730, head `6d455b2` on base `84719588` · scope: the package's diff, `git diff 84719588...6d455b2`
(32 files), against the plan
[`docs/plans/phase-7/wp7.13-the-mesh-error-estimate.md`](../plans/phase-7/wp7.13-the-mesh-error-estimate.md),
FR-46, VER-100 and its NOTE, NUM-32 and its two NOTEs, FR-25, VER-14, VER-17, VER-18, §5.3.1's NOTE on `outputs`,
§5.3.4, IF-02's NOTEs, RUL-7.13-1, RUL-7.13-2, REV-286 and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high
effort, with the session's `/code-review` hunt (8 findings) as input · status: completed.

Tests run after the fixes: `tests/tier1/test_sweep_plan.py`, `test_sweep_cli.py`, `test_mesh_error_estimate.py`,
`test_model_interface.py`, `test_layering.py` and `test_backend_guard.py`: 120 passed; after the drops, the first
three: 45 passed. Probed outside the suite: `solved_element_order` on the quick-start case (`epnp-ns` with flow: 2)
and on it with `pnp` and with `pb` at `phi`, `c` P1 and `u` P2 (1 each; 2 before the fix). The commit hook ran Tier 1
at each commit. No `gate.sh run`, `--nightly`, `--slow`, benchmark or sweep. Line numbers are from the reviewed head.

## Findings

1 to 8 are the hunt's findings, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/sweep/collect.py:207` | Axis 3 (NUM-32's NOTE: `p` capped at twice the element order; the asymptotic band to twice it plus 0.5). The element order was `max(phi, c, u)` of `numerics.elements`, counting `u`, P2 by default, where the model solves no flow (`pnp`, `pb`, `pb-linear`, `poisson`, or `physics.flow: false`). A P1 electrostatic or no-flow case got the cap 4 and the band to 4.5 in place of 2 and 2.5: an order of 3 read `asymptotic`, Richardson extrapolated at 3 and the bar took 1.25, a plausible wrong bar. `c` cannot differ from `phi` (`element_orders` refuses it), so `u` alone did it; the plan's item 4 wrote the `max`. Confirmed | Fixed (`70e97bb`): `pipeline/case.py:solved_element_order` takes the field order, and the velocity's only where the model reads `numerics.elements.u` and `physics.flow` is on, as `element_orders`' inf-sup check reads it. NUM-32's NOTE says "the highest of the fields the model solves". The helper sits in `pipeline/case.py` because `pipeline/checks.py` is at MOD-13's bound and `sweep` may not import `physics` |
| 2 | Important | `src/nanopnp/sweep/collect.py:175` | Axis 2 (§5.3.4). `_mesh_errors` called `plan.base_case()` to read each ladder's `rtol` and element order, so `nanopnp sweep collect` on a plan whose base case was edited, removed or left behind raised `SweepPlanError` and wrote no `dataset.json`; before this package collection read the plan and the member records alone. Loud, not a wrong answer. Confirmed | Fixed (`70e97bb`): `build_plan` records `ladder_rtols` and `ladder_element_orders` beside `ladders`, from each ladder's coarsest resolved member, written by `document_record` only where `mesh_error` is asked and outside the hash; `_mesh_errors` reads them. §5.3.4 says so |
| 3 | Nit | `src/nanopnp/sweep/collect.py:212` | Axis 2 (FR-46). A ladder whose members write no number (`outputs: [fields]` on `pb`, or `[mesh_error]` alone) produced an empty table and no note, after four solves. Confirmed | Fixed (`70e97bb`): such a ladder gets a note, "its members record no number to estimate; the case's outputs ask for none". A plan-time refusal would need each output's keys before a run: not a small edit, and the note is what NUM-32 gives every ladder without an estimate |
| 4 | Nit | `src/nanopnp/api/sweep.py:183` | Axis 2. The ratio floor 1.1 assumes counts grow as `ratio²`; a wall-graded mesh grows by less, so a ratio near 1.1 solves every mesh and then yields notes. A case with `inputs.mesh` would be accepted | Refuted. A supplied mesh is refused before any solve: `CaseDocument` refuses `numerics.mesh.size_scale` away from 1 beside `inputs.mesh` (`io/case.py:946`), and each member is validated when the plan is built. The small ratio costs solves and gives a note naming the count's growth; it never gives an estimate, so no wrong answer. The floor is the plan's item 5, matched to D2's 1.21 on an ungraded mesh; the default is 1.5 |
| 5 | Nit | `docs/guide/sweeps.md:135` | Axis 2. The guide gave a `floor` verdict's bar as ten times `rtol` of the value; the code sets `max(3 × spread, floor)`, as the plan's item 1 (3) and (6) say, which can be several floors. Confirmed | Fixed (`70e97bb`): the guide's row reads "3 times the largest change from the case's value, and never under that noise" |
| 6 | Nit | `src/nanopnp/cli/reading.py:246` | Axis 2 (IF-02's NOTE on reading). The mesh-error table's held columns dropped the literal `numerics.mesh.size_scale` alone; an axis written as the leaf `size_scale`, or a variable that drives it, stayed as a column showing the coarsest rung's value. Confirmed | Fixed (`70e97bb`): every assignment that varies along any ladder is dropped, and the literal path always |
| 7 | Nit | `src/nanopnp/sweep/collect.py:258` | Axis 2. `_why_uncounted` said "recorded no element count" of an `ok` member with a count and no `quantities`. Confirmed | Fixed (`70e97bb`): "recorded no quantities" there |
| 8 | Nit | `tests/tier1/test_sweep_cli.py:235`, `:296` | Axis 1 (§8.2.13 N1: CLI wiring). The dataset reading's column layout and a walk of `parser._subparsers` for the command's flags. Confirmed | Dropped (`00f4d0c`), with three more outside the scope found here: `test_sweep_plan.py`'s refusal of a sweep with no ladder (an input-validation refusal) and its check that a plan without `mesh_error` writes no ladder keys, and `test_mesh_error_estimate.py`'s `record()` key set (schema field lists). The command keeps its smoke test, `tests/tier2/test_mesh_error.py:test_fr46_the_mesh_error_command_prints_the_table`. The plan's Verification row named the reading's test; N1 governs |

The fix commit is `70e97bb` (`fix: close the review gaps in the mesh-error estimate's collection`); the drop commit
is `00f4d0c` (`test: drop tests outside the test scope`). This report is its own commit. No open item: each finding
is fixed, dropped or refuted. The plan's item 4 still reads `max(phi, c, u)` and `plan.case(ladder[0])`: a record
of what was planned; NUM-32's NOTE and §5.3.4 govern.

## Checked and found true

- **The estimate (NUM-32's NOTE; `post/mesh_error.py`).** `h_k = N_k^(−1/2)` for a 2D mesh. The residual
  `p ln r₃₂ + ln(r₂₁^p − 1) − ln(r₃₂^p − 1) − ln(d₁/d₂)` is the log of the NOTE's relation, solved only where the
  two differences are read and share a sign, so the logarithm is defined; the growth check makes both ratios above
  1. `F = f₃ + (f₃ − f₂)/(r₃₂^p − 1)` at the capped order. `δ = max(|f₁ − F|, max_k |f₁ − f_k|)`, the spread
  alone for `no-order` and `floor`; `asymptotic` needs two triples or more, every one with an order, each in
  [0.5, 2·order + 0.5], spread ≤ 0.5; `bar = max(factor·δ, floor)`. Each branch matches the plan's item 1 and the
  NOTE. A difference exactly zero is never read, so no `log 0`.
- **The ladders.** `_lines_by_rest` keys each point by its resolved document less `name`, `variables` and the
  dotted path, so a scale set through a variable lines up and a bias splits ladders (Tier 1 keeps that test).
  Each ladder runs by falling scale, coarse to fine. `numerics.mesh` is a warm-start barrier, so every member is a
  cold root and the first is solved as a lone run: VER-100 (d) asserts the reported value equals a lone run's in
  a fresh store within 10⁻¹².
- **The quantities (D5).** Each number in every member outside `ALWAYS_KEYS`, never a `bool`, `None` or nested
  record but `currents_A`' species; `route_agreement` and `bias_V` are among `ALWAYS_KEYS`.
- **VER-100's marks (`tests/tier2/test_mesh_error.py`).** (a) `∫u_z r dr dz` by `ngs.Integrate(u[1]·x, order=8)`,
  no `1/r`, against `E ζ L (a λ I₁/I₀ − a²/2)`, the same measure without `2π`. (c) The Gouy–Chapman profile
  `ψ = 4 artanh(tanh(ζ̃/4) e^(−z/λ_D))` written as `2 log((1+t)/(1−t))`; `φ̃ = ψ + V ln(r/b)/ln(a/b)` is `ψ + V` on
  `r = a` and `ψ` on `r = b`; `∫₀^H e^(−z_i ψ) dz = H + 2λ_D(e^(−z_i ζ̃/2) − e^(−z_i ψ(H)/2))` follows from
  `ψ′ = −(2/λ_D) sinh(ψ/2)` (checked for `z_i = 1`). A flipped sign would put the true error at twice the current
  and fail the bar. The bands, factors and floors are VER-100's row; each `ledger` call precedes its assertion with
  the row's limit; `ESTIMATE_CASES` joins FR-45's guard.
- **The annulus (`mesh/primitives.py`).** Edges named by their centres, `cis` at `r = a`, `trans` at `r = b`,
  `wall` at `z = 0`, `bulk` above; quality-gated as the other primitives.
- **The command (RUL-7.13-1; IF-02's NOTE on configuration).** `nanopnp mesh-error` takes the case, `--store`,
  `--workers` and `--json`: none changes what is solved. `Session.mesh_error` refuses `workers > 1` with stages of
  its own, as `Session.sweep` does.
- **Records.** REV-286 `fixed` with its trial in the concept; VER-100's NOTE and Appendix A name
  `test_mesh_error_estimate.py`; the concept's `[tested: …]` tags name the four Tier 2 tests, all kept. Layering:
  `sweep → pipeline` and `sweep → post` are listed; no backend import outside `mesh/` and the tests.
- **Test scope (§8.2.13 N1).** Kept: the estimate's arithmetic, verdicts and numerical refusals (Tier 1), the
  ladders per bias, the collection and the note for a failed member or a short step (`test_sweep_plan.py`), the
  four marks and the command's smoke test (Tier 2), and VER-56's updated list of provided outputs.
