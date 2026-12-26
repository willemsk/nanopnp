# Spike 5a — v1's closures in the variational structure, and rest at zero bias: report

**Verdict: sound.** S1, S2, S3, G2, G3 and N1 hold on the prototype C, so the fourth of the
[brief](brief.md)'s verdicts applies: Wave 1 plans Phase A's free-energy model on the kernel's present
formulation, and Spikes 5b and 5c build on C. L1 holds too.

Every solve ran on 22 December 2026 on `nanopnp` 0.9.0a24.dev16, commit `35b72a9c6`, with no change to
`src/`. The checks passed and were committed at `1924e83`, before any mark was measured, together with
the scripts that solve and score. C has not changed since that commit. One script has: the reader of a
run's record now accepts a linear rung, which K4's ladder holds and K1 to K3 do not.

## The marks

Each bound is the brief's, and [results/marks.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/marks.csv) holds every comparison. The
table gives the value closest to its bound.

| Mark | What it holds | Closest to its bound | Bound | Outcome |
|---|---|---|---|---|
| S1 | Spread on K1 | 0.0067 (Na⁺, 0.1 M, working mesh) | 0.01 | Holds |
| S1 | Spread over A's | 0.024 (Na⁺, 1 M, working mesh) | 0.1 | Holds |
| S1 | Growth at the finest level | Not reached: every spread there is below 0.005 | 1.1 | Holds |
| S2 | Spread on K2 | 0.0016 (Cl⁻, 1 M, third level) | 0.01 | Holds |
| S2 | Spread over A's | 0.015 (Cl⁻, 1 M, third level) | 0.1 | Holds |
| S3 | Rest norm falls | 0.66 of the level before's (K1, 0.1 M, finest) | Below 1 | Holds |
| S3 | Rest norm over A's | 1.79 (K1, 0.1 M, finest) | 3 | Holds |
| S3 | Rest norm over C_S's on K2 | 0.095 (1 M, third level) | 0.333 | Holds |
| G2 | Rest norm over the norm at +50 mV | 8.2 × 10⁻⁴ (0.1 M) | 10⁻² | Holds |
| G3 | Flow rate over `Q_Π` on K3 | 0.0038 (both meshes) | 0.1 | Holds |
| N1 | Newton iterations over A's | 1.0 (45 against 45 at 0.1 M, 42 against 42 at 1 M) | 1.5 | Holds |
| N1 | Steps that aborted, or restarted cold | None | None beyond A's | Holds |
| L1 | Current, transport number and flow against C's | 7 × 10⁻⁶, 2 × 10⁻⁵ and 2 × 10⁻⁵ | 0.01, 0.005 and 0.03 | Holds |
| L1 | S1 on the log branch's C | 0.0066 and 0.021 of A's (Na⁺) | 0.01 and 0.1 | Holds |

Two of these margins need a caution.

- **C's rest norm falls more slowly than A's on K1.** At 0.1 M its ratio to A's is 1.24, 1.23, 1.45
  and 1.79 over the four levels. S3's factor of three is met on these meshes. The trend does not show
  that it would be met on much finer ones, and a fifth level reaches 2.63 (*After the independent
  check*, point 1). On K2 C's norm is at or near A's: 0.84 to 1.08 of it.
- **S1 on K1 is met at a coarser wall by little.** At the first level, which S1 leaves out, C's
  spread for Na⁺ at 0.1 M is 0.0097.

![The spread of Na⁺ potential against the wall's element size](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/spread.png)

![The velocity norm at zero bias against the wall's element size](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/rest-norm.png)

## The registered expectations

[results/expectations.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/expectations.csv) holds each one at each place.

| Expectation | Outcome |
|---|---|
| A's spread exceeds S1's ceiling at every mesh and does not fall | Held. It is 0.10 to 0.32, and its last level is 0.998 to 1.005 of its first |
| E's spread exceeds S1's ceiling | Held everywhere, at 0.017 to 0.025 |
| C_S's rest norm on K2 is more than three times A's | Held, at 10.8 to 26.2 times |
| B's rest norm on K2 does not fall with the mesh | **Missed at 1 M**, where the finest level is 0.958 of the level before. Held at 0.1 M, at 1.054 |

The scoring script, committed before the marks, read "does not fall" for B as strictly not below the
level before. A's spread was allowed a tenth, and it falls by 0.2 % at most. B's miss does not weaken
the control: at that level its norm is still 29 times A's.

## What the runs show

### C's potentials are constant at rest, and v1's are not

- **The fluxes.** Making the Einstein relation exact removes most of the spread, from 0.32 to 0.022
  for Na⁺ at 0.1 M. Adding the decrement removes the rest, to 0.005 to 0.007 (qualified in *After the
  independent check*, point 4).
- **The force.** Across the blend band the solid part of B's force drives a flow at rest that
  refinement does not remove. C_S and B carry it. C cancels it, and rests as well as A does.
- **What is left of C's spread on K1 is picked up outside the lumen's core.** At the two finest levels
  C's potentials are constant inside the core to 3 × 10⁻⁴ RT, and the spread is almost wholly one
  offset from the reservoir's value. The mouths lie between the two. K2's blend smooths the
  permittivity's jump there, and its offsets are 3 to 48 times smaller. The flow at rest is not
  concentrated at the rims: within 0.5 nm of them lies 7 % of C's squared velocity on K1 at 0.1 M, and
  13 to 19 % at 1 M. This is a diagnosis made after the marks
  ([results/rims.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/rims.csv)) and changes none of them. It is true of the velocity and not
  of its source (*After the independent check*, point 2).
- **The current densities do not tell the models apart.** The table gives the root mean square over
  the lumen's core at zero bias, on K1 at 0.1 M for Na⁺, in 10⁵ A/m². It is not zero in any model, it
  falls with the mesh in all of them, and it is larger in C and E than in A and B. On this pore v1 too
  is therefore nearly without flux and without flow at zero bias. What it lacks is the Boltzmann
  distribution that a constant potential gives. Why C's and E's densities are the larger was not
  investigated.

| Model | 0.2 nm | 0.1 nm | 0.05 nm | 0.025 nm |
|---|---|---|---|---|
| A | 5.17 | 2.45 | 1.27 | 0.91 |
| B | 4.81 | 2.36 | 1.26 | 0.93 |
| C | 7.49 | 3.32 | 1.67 | 1.14 |
| E | 8.00 | 3.47 | 1.72 | 1.16 |

- **The decrement leaves a small net current at rest.** On K1's working mesh at 0.1 M, C's current at
  zero bias is 4 × 10⁻⁴ of its current at +50 mV, and B's is of the same size. A's and E's are 30
  times smaller (*After the independent check*, point 5). It does not fall steadily with the mesh.
  `runs.csv` gives it for every run.

### The shift from v1

K1 on the working mesh, at +50 mV. [results/shift.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/shift.csv) has ±50 and ±150 mV; the
two signs agree to within 0.2 percentage points.

| Salt | Model | Current | Transport number | Flow | Na⁺ at the wall |
|---|---|---|---|---|---|
| 0.1 M | A | 0.0771 nA | 0.869 | 0.460 nm³/ns | 0.885 M |
| 0.1 M | B | −0.2 % | +0.002 | +0.6 % | −2.5 % |
| 0.1 M | **C** | −0.2 % | −0.011 | **−4.1 %** | +13.6 % |
| 0.1 M | E | +0.0 % | −0.013 | −4.7 % | +16.5 % |
| 0.1 M | C_D | +17.0 % | −0.009 | −5.2 % | +13.6 % |
| 1 M | A | 0.514 nA | 0.511 | 0.399 nm³/ns | 1.972 M |
| 1 M | B | −0.1 % | +0.002 | +1.1 % | −2.8 % |
| 1 M | **C** | +0.5 % | −0.012 | **−12.1 %** | +9.8 % |
| 1 M | E | +0.6 % | −0.013 | −13.0 % | +12.8 % |
| 1 M | C_D | +33.2 % | +0.017 | −12.0 % | +9.8 % |

- **The Einstein relation carries nearly all of the shift.** E alone gives C's to within about a
  percentage point on the current and the flow.
- **The relation must be made exact on the mobility.** C keeps v1's current within 0.8 %. C_D, on the
  diffusivity, raises it by 15 to 33 %.
- **The flow is the quantity at stake.** C lowers it by 4 to 6 % at 0.1 M and by 12 % at 1 M. The
  quantities v1 is held to by experiment, the conductance and the transport number (`VAL-07`,
  `VAL-09`), move by less than 1 % and by about 0.01.

### The salt flux between unequal reservoirs

K3 measures the price of a diagonal law. The two ions' currents at zero applied bias are reported
quantities, and both meshes give them to four digits. The salt flux is half the difference of the two
ions' currents, over the Faraday constant. The electrodes' term drives a current here, so this flux
is not the salt's diffusion alone.

| Model | Na⁺ | Cl⁻ | Total | Salt flux against A's |
|---|---|---|---|---|
| A | −0.2778 nA | +0.0910 nA | −0.1868 nA | — |
| B | −0.2777 nA | +0.0910 nA | −0.1868 nA | −0.0 % |
| E | −0.2294 nA | +0.0509 nA | −0.1785 nA | −24 % |
| C | −0.2293 nA | +0.0508 nA | −0.1785 nA | −24 % |

This agrees in sign and size with the review estimate in
[first-principles-electrolyte-models.md](../../first-principles-electrolyte-models.md), *Step 3*: a
diagonal law set from the conductivity gives a salt diffusion coefficient 16 % low at 0.1 M and 29 %
low at 1 M.

### K4: ClyA at 0.5 M and +50 mV

K4 was reached: C converged from A's ladder solution in 6 iterations, with no forced step.
[results/k4.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/k4.csv) holds the four models.

| Model | Current | Transport number | Flow | Iterations |
|---|---|---|---|---|
| A | 0.24149 nA | 0.3747 | 0.00233 nm³/ns | 71, over the ladder |
| B | −0.01 % | +0.0000 | −0.1 % | 5, from A |
| **C** | −0.01 % | −0.0001 | **−18.8 %** | 6, from A |
| E | +0.00 % | −0.0001 | −18.7 % | 6, from A |

**This is not the shift of the flow through ClyA as published.** The example's case supplies no fixed
charge, so the pore has no charged wall to drive a flow. Its flow is about 200 times smaller than
K1's at the same bias, and C moves it by 0.0004 nm³/ns. Per volt it is 0.05 nm³/ns, against the 11.3
of the published model at 0.5 M and −150 mV
(`knowledge/04-clya-geometry-and-charge/06-validation-targets.md`, §6.4). The shift that matters needs
ClyA's fixed charge, and K1's 4 to 12 % is the only evidence of it here.

### The cost of the solve

C takes as many Newton iterations as A at every point. One Newton step costs C 3.2 to 6.3 times A's
wall time, and 3.4 to 3.9 times at K1's finest level. B's costs 2.2 to 4.1 times. On K4 a step took C
56 s, beside two other solves, against 19 s on A's last rung.

The whole run costs more than its steps: a path of C on K1 takes 7 times A's. The rest is spent after
the solve. On K1 at 0.1 M and zero bias, the solve took C 21.5 s, the cell Péclet diagnostic 23 s and
the quantities 7 s, against 7.7 s, 0.8 s and 0.2 s for A. The review's 8 to 12 times is of the same
size as the whole run's ratio, and its measure is not recorded, so the two are not compared further.

## The checks

[results/checks.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/checks.txt), as committed before the marks:

```text
Checks on solves: K1, 0.1 M, +50 mV from zero bias, the working mesh, tolerance 1e-8
  pass  C with its changes switched off, against B: current_A 0.00e+00, transport_number 0.00e+00, eof_m3_s 0.00e+00
  pass  C with its changes and the switch off, against A: current_A 0.00e+00, transport_number 0.00e+00, eof_m3_s 0.00e+00
  pass  C with change 1 alone switched off, against B: current_A 0.00e+00, transport_number 0.00e+00, eof_m3_s 0.00e+00
  pass  The log branch's C in the primitive branch, against C: current_A 5.03e-16, transport_number 2.59e-16, eof_m3_s 4.37e-16
Checks on the operator: K2, a manufactured state, no solve
  pass  C's flux is mu_i c_i grad(mu~_i), the measure's potential differenced: median Na+ 9.85e-11, Cl- 1.35e-09
  pass  C's dielectric force is sum_i mu_i^diel grad(c_i): 2.75e-14; C_S's differs by 2.47e+02
All checks pass.
```

The first three differences are exactly zero because the switched-off terms are C's own multiplied by
zero. The seven models are seven solves with seven manifests.

The last two checks are additions of this session. The brief's four run on K1, where the cancelling
force is absent, so none of them would see an error in it. The two additions evaluate C's operator on
K2 at a manufactured state, and need no solve:

- The assembled flux is compared with `μ_i c_i ∇μ̃_i`, where the gradient is a central difference of
  the potential that the spread measures. The check therefore binds the measure to the operator.
- The assembled force is compared with `Σ_i μ_i^diel ∇c_i`, written out independently.

## How the models were built

The extension is one file, [extension/nanopnp_spike5a.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/extension/nanopnp_spike5a.py), which
registers each model as a `Registrar.variant` of `epnp-ns`.

| Model | `physics.model` | `dielectric_gradient_forces` | Terms added to `epnp-ns` |
|---|---|---|---|
| A | `epnp-ns` | off | None |
| B | `epnp-ns` | on | None |
| C | `spike5a-c` | on | The relation on the mobility; the solid force cancelled |
| E | `spike5a-e` | off | The relation on the mobility |
| C_S | `spike5a-cs` | on | The relation on the mobility |
| C_D | `spike5a-cd` | on | The relation on the diffusivity; the solid force cancelled |
| C_L | `spike5a-cl` | off, with `numerics.log_variables: true` | The relation on the mobility; the decrement and the composition's force, each written for either branch |

- **The relation on the mobility** adds `(μ̃_i − D̃_i)(∇c̃_i + c̃_i β̃_i + c̃_i ∇μ̃_i^diel)` to each
  ion's flux bracket. The decrement's part enters only where the kernel's own decrement is in force,
  so that the same term serves E.
- **The solid force cancelled** adds `+½|∇φ̃|² [(ε_p − ε_r,f) ∇χ + χ ∇ε_p]` to the momentum's
  force, and adds nothing under the sharp split. It raises an error where the permittivity has a wall
  fit, whose gradient it would leave in the force.
- **Under the sharp split C_S is C**, because the blend that the cancelling term reads is absent. One
  run of C_S on K1, at zero bias and +50 mV, repeats C's numbers to every recorded digit, so C_S is
  listed on K2 alone.

### What the extension interface could and could not express

It expressed every model with no change to `src/`. Four of its limits shaped the build:

1. **`Registrar.variant` can add a term and cannot drop one.** C has to assemble B's whole dielectric
   force and then cancel part of it, and assemble `D̃_i` and then correct it. The function behind the
   door, `coupled.variant`, already takes `without`.
2. **A term cannot ask for the solid blend.** The kernel hands it over only under
   `dielectric_gradient_forces`, which also brings B's force in. A term without the switch would drop
   `1 − χ` with no error.
3. **The log branch excludes that switch.** C_L therefore serves the sharp split alone. A
   `FreeEnergyModel` that supplies its own dielectric terms in either variable needs the blend handed
   to it without the switch, and nothing else that L1 found.
4. **A stored state is gated on the model's name.** A variant cannot start warm from the model it
   varies, which K4 needed (see *Patches*).

The cell Péclet diagnostic also divides by `D̃_i`, while C diffuses with `μ̃_i`, so it understates C's
Péclet number by `D̃_i/μ̃_i`. Nothing reads it here. A stabilisation that takes its diffusivity from
the same place would inherit the error, which Spike 5b has to check.

## Patches, departures and choices

### Patches

No file of `src/` changed, so A's and B's numbers come from unpatched source. For K4 alone,
[scripts/k4.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/scripts/k4.py) removes `model.model` from `nanopnp.solve.state.SPACE_KEYS` in its own
process, after A has been solved in another. The door's shortcoming is the fourth limit above.

### Departures from the brief

- The patch for K4 lives in the script's process, not in `src/`, which the brief would have allowed.
- Two checks on the operator and the diagnosis of the mouths were added. Neither replaces a check or a
  mark.
- K4 was also solved with E and B, which attribute C's shift. The brief asks for C against A.
- The checks were run three times. The first run stopped on a wrong key in the script that reads the
  records, and the second took its solves from the first's store. The committed output is the third's,
  from an empty store. C did not change between them.

### Choices the brief leaves open

| Choice | Reason |
|---|---|
| The spread's reservoir value is that of the essential data: `c̃_i` = 1, no potential and no field | It is the value the solve imposes, and the field at the reservoirs' edge is negligible |
| K2's `χ` is `S(s/0.15 nm + ½)`, `S = 3x² − 2x³`, with `s` the signed distance to the membrane, on a 0.01 nm grid over 1.9 ≤ r ≤ 20.1 nm and \|z\| ≤ 3.1 nm | It is `PHY-20`'s own construction of a derived solid fraction |
| Each norm and spread is integrated by `Measures.integrate` at its default order, 5 | It is the order at which the run's record takes the velocity's norm, and no coarser than the forms' |
| E runs with the dielectric switch off | The brief defines it as A with change 1 alone |
| The checks and the shift use the working mesh | The brief names no mesh for the checks, and N1's path supplies the shift |
| The concentration at the wall is the mean over the wall's area with \|z\| ≤ 2.5 nm | It leaves out the rims, as the lumen's core does |
| The current-density norm is the root mean square over the core, in A/m² | It does not depend on the core's volume; `runs.csv` also gives the L² norm of the flux |
| K3 starts cold at zero applied bias, with 1 M everywhere but on *trans* | It converged in 7 and 8 iterations for every model, so no path was needed |

## What the result means

### For step 3 of Phase A

- **The structure needs no new formulation.** Wave 1 can plan the `FreeEnergyModel` on the kernel's
  mechanical pressure and P2/P1 pair. The reduced-pressure form is not needed for rest at the working
  mesh, where the flow at rest is at most 8 × 10⁻⁴ of the flow at +50 mV.
- **The model should build its own terms.** It should assemble the flux with `μ_i` and the force from
  the composition once, instead of correcting v1's, which would also remove part of the cost.
- **The mouths deserve attention.** What remains of K1's spread is picked up outside the core, and K2's
  blend reduces it 3 to 48 times. A blend across the wall and a finer mesh at the rims are the two
  candidates; the spike measured the first alone.
- **The case for the coupled flux is now measured on a pore.** The diagonal law costs K3's pore 24 % of
  v1's salt flux while it leaves the conduction alone. That is the loss that step 3's third
  coefficient is there to restore. Both halves of this are qualified in *After the independent
  check*, point 3.

### For the decision log's row *Phase A re-ordered*

- The row's rationale stands: a diagonal law with the relation exact cannot hold the conductivity and
  the salt diffusion together.
- The row makes the diagonal law the fallback if Spike 5b fails. That fallback is sound as a
  structure. Its price is the salt flux above and a flow 4 to 12 % below v1's, so a Phase A that stops
  at step 2 has to state both.
- Consistency is not accuracy, and Rung 4 as written cannot settle the flow. For ClyA-AS it lists the
  conductance and the transport number, which hardly tell C from v1. The specification compares the
  flow with published simulations alone (`VAL-16`). A measured flow, or a quantity that follows it,
  would have to join the rung.

### What the spike does not show

- It covers one radius, one wall charge, two salts and biases up to 150 mV, with no stabilisation.
- No order of convergence is claimed, because the levels refine the wall alone.
- K4 is one point on a pore without its fixed charge, so the shift of the published ClyA flow is
  unmeasured.

## Reproducing it

`uv run --with-editable` puts the extension beside the project without a change to `pyproject.toml` or
`uv.lock`; `nanopnp env` under it lists the seven models. From the repository's root, with `$WORK` a
folder outside it:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
SPIKE=docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair
spike() { uv run --frozen --with-editable $SPIKE/extension python "$@"; }

spike $SPIKE/scripts/checks.py --work $WORK/checks
spike $SPIKE/scripts/run.py --work $WORK/runs --groups path log cs k3 shift rest k2
spike $SPIKE/scripts/score.py --work $WORK/runs
spike $SPIKE/scripts/rims.py --work $WORK/runs
spike $SPIKE/scripts/figures.py

uv run --frozen nanopnp mesh reference --out $WORK/clya-reference.msh
for model in A C E B; do
    spike $SPIKE/scripts/k4.py --work $WORK/k4 --mesh $WORK/clya-reference.msh --model $model
done
spike $SPIKE/scripts/k4.py --work $WORK/k4 --collect
```

- [results/runs.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/runs.csv) has one row for each solve of K1 to K3, with its measures and
  its manifest's hash, and [results/k4.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/k4.csv) has K4's.
- `run.py` appends to [results/core-hours.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/core-hours.csv) and skips a task that `$WORK`
  already records.

**Core-hours:** 2.8 of the 24 allowed, rounded up. K1 to K3 took 1.8 and K4 took 0.7 of its 6. The
checks took about 0.1 for each of their two full runs, which the file leaves out. The row of `k4-A`
is read from its log, because its record was taken from the store after a fix to the script that
reads it.

## After the independent check

**22 December 2026.** The parent session's independent check upheld the verdict and recomputed every
mark; its record is `check.md` on that session's branch. It asked for the points below, and the fifth is this session's reply to two smaller ones. All of
it was measured after the verdict and lies outside every mark. No mark and no stored result has
changed. The earlier text has changed only by the references that lead here.

The new runs are those of [scripts/after_check.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/scripts/after_check.py), in a store of their own.
`scripts/lab.py` gained the fifth level's mesh for them. They took about 0.8 core-hours, which brings
the spike to about 3.6 of its 24.

### 1. S3's bound of three depends on the mesh

A fifth level of K1 halves the sizes again, to `maxh_nm` 0.25 and `wall_h_nm` 0.0125.
[results/after-check.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/after-check.csv) holds the six solves, and they reproduce every
number that the check gave.

| Salt | Rest norm of A | Of E | Of C | C over A | C's spread, Na⁺ |
|---|---|---|---|---|---|
| 0.1 M | 4.197 × 10⁻⁵ | 3.948 × 10⁻⁵ | 1.1023 × 10⁻⁴ | **2.63** | 0.0031 |
| 1 M | 3.094 × 10⁻⁵ | 2.434 × 10⁻⁵ | 4.152 × 10⁻⁵ | 1.34 | 0.0019 |

- **At 0.1 M the ratio climbs from the second level on:** 1.23, 1.45, 1.79, 2.63. C's norm falls to 0.60
  of the level before's, and A's to 0.41. If both kept those rates, a sixth level would pass three. S3
  therefore holds on the brief's four levels and not for every mesh.
- **At 1 M it does not climb steadily:** 1.21, 1.37, 1.55, 1.34.
- C's rest norm itself still falls at every level, and its spread keeps falling.

### 2. The source of C's flow at rest is at the rims

`rims.csv` holds the velocity alone, so it can neither confirm nor contradict this finding. The stored
solutions can. [results/after-check-source.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5a-consistent-pair/results/after-check-source.csv) splits the body force
into a gradient, which the pressure can balance, and the part out of equilibrium, `−Σ_i c_i ∇μ̃_i`. It
then solves the Stokes flow that this part drives alone, on the solution's own mesh and viscosity. The
same solve with the model's whole force gives the recorded rest norm back to within 0.12 %.

| Case | Model | Wall size | Norm of the part | Share within 0.05 nm of a rim | Flow it drives over the rest norm |
|---|---|---|---|---|---|
| K1, 0.1 M | C | 0.05 nm | 0.64 | 87.9 % | 0.88 |
| K1, 0.1 M | C | 0.025 nm | 0.94 | 98.5 % | 0.81 |
| K1, 0.1 M | C | 0.0125 nm | 1.17 | 99.7 % | 0.82 |
| K1, 0.1 M | E | 0.05, 0.025, 0.0125 nm | 0.056, 0.030, 0.021 | 24, 19, 7 % | 0.09, 0.09, 0.08 |
| K1, 1 M | C | 0.05, 0.025, 0.0125 nm | 2.2, 3.7, 5.4 | 91, 98.9, 99.8 % | 5.5, 6.2, 5.5 |
| K2, 0.1 M | C | 0.05, 0.025 nm | 0.71, 0.27 | 3, 15 % | 0.36, 0.31 |
| K2, 1 M | C | 0.05, 0.025 nm | 2.3, 0.86 | 4, 23 % | 1.0, 1.3 |

- **The check's finding is confirmed.** C's force out of equilibrium gathers at the rims as the mesh is
  refined, and its norm grows. The flow it drives falls by a factor of 0.53 to 0.62 a level.
- **E shows no such trend,** so the dielectric terms cause it. On K2, where the permittivity has no jump
  at the rim, the norm falls instead.
- **At 1 M the two parts of the force nearly cancel.** The part out of equilibrium drives five to six
  times the flow that C has, and the discretisation's error in the gradient opposes it.
- **The cell Péclet number shows the same rims.** C's largest on K1 at 0.1 M rises from 0.61 to 0.82
  and then to 1.19 over the last three levels, at the *trans* rim. Spike 5b's stabilisation will meet
  it there.

**The reduced-pressure form would not cure this.** Its force is this same part, `−Σ_i c_i ∇μ̃_i`, so the
last column estimates its rest norm over C's, with the ions held as C left them and `∇μ̃_i` taken as the
flux takes it. On K1 it would gain 12 to 19 % at 0.1 M and be five to six times worse at 1 M. For sharp
rims the remedy to weigh first is the blend, or a rounded rim, which this spike did not try.

### 3. What K3 shows about the diagonal law

- **The 24 % is a loss against v1, not against experiment.** v1's `D_i` are fitted ion by ion to
  self-diffusion data. No measured salt diffusion coefficient enters the comparison, so it does not
  show which of the two fluxes is nearer to the truth.
- **On K3 the conduction is not left alone.** C's total current there is 4.4 % below A's, −0.1785
  against −0.1868 nA. That C leaves the current alone is K1's result, between equal reservoirs.

### 4. S1 tests the Einstein relation more sharply than the decrement

E lacks only the decrement, and its spread on K1 at 0.1 M is 0.022. The decrement's whole contribution
is therefore about 0.022, and C's 0.005 to 0.0067 is 22 to 30 % of it on S1's meshes. S1's ceiling of
0.01 would pass a decrement that is wrong by almost half. S2 is the stronger evidence: on K2 C's
spread is 2 to 8 % of E's.

### 5. Two smaller corrections

- **N1's second row is not a measurement.** `score.py` writes the constant 0 for "points not converged
  or restarted cold", because it refuses such a point before it reaches the row. The result is right:
  `runs.csv` shows every point of both paths converged, and every point but the first warm.
- **"30 times smaller" is rounded.** C's current at rest is 29.5 times A's and 25 times E's.
