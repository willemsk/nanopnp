# Spike 5b — the coupled two-ion flux and its stabilisation: report

**Verdict: stabilised per species.** R1, R2, R3 and N1 hold, and the per-species candidate P passes
T1 and T2, so the last of the [brief](brief.md)'s five verdicts applies: v1's per-species operators
serve the coupled flux when they are fed the model's own diffusivity and wind. T4 holds as well, so
the verdict carries none of the brief's qualifying words. Candidate M was not built, because P did
not fail.

T1 and T2 were measured under one ruling that the brief does not hold. The author chose the exact
distance to the pore wall for every solve on P, because the program's own wall-distance gate refuses
that pore at the wall sizes the two marks need (*Departures*, 1).

An independent check followed. It upholds the verdict and every mark, and it corrects how three
results are to be read: the reach of T2, the ratios of T4 and what a manifest of P records (*After
the independent check*, at the end).

Every solve ran on 22 December 2026 on `nanopnp` 0.9.0a24, on this branch from `2ed3e34`, with no
change to `src/`. The checks were committed at `a962b90` and the pilot at `e072c78`, before any mark
was measured. S has not changed since `a962b90`.

## The marks

Each bound is the brief's, and [results/marks.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/marks.csv) holds every comparison. The
table gives the value closest to its bound.

| Mark | What it holds | Closest to its bound | Bound | Outcome |
|---|---|---|---|---|
| R1 | Spread on K1 | 0.0068 (Na⁺, 0.1 M, working mesh) | 0.01 | Holds |
| R1 | Rest norm over C⁺'s | 1.25 (1 M, finest) | 1.5 | Holds |
| R1 | Rest norm falls to the finest level | 0.67 of the level before's (0.1 M) | Below 1 | Holds |
| R2 | Current on U against A's | 7 × 10⁻⁵ (1 M) | 10⁻³ | Holds |
| R2 | Transport number on U against A's | 9 × 10⁻⁷ (0.1 M) | 10⁻³ | Holds |
| R3 | Salt flux at the reversal bias against A's | 1 × 10⁻⁴ | 0.01 | Holds |
| N1 | Newton iterations over C⁺'s | 1.0 (45 against 45 at 0.1 M, 42 against 42 at 1 M) | 1.5 | Holds |
| N1 | Steps that aborted | None | None beyond C⁺'s | Holds |
| T1 | Bias over A's | 1.355 ± 0.091 (0.8 nm, `sl`) | 1.5 | Holds |
| T1 | Bias over A's at 0.8 nm, at least | 1.347 ± 0.090 (`slcw`) | 0.5 | Holds |
| T1 | Bias falls from each level to the next | 0.327 ± 0.013 (0.8 to 0.4 nm, `slcw`) | Below 1 | Holds |
| T2 | Newton iterations over A's | 1.41 (121 against 86) | 1.5 | Holds |
| T2 | Newton iterations over C⁺'s | 0.99 (121 against 122) | 1.2 | Holds |
| T4 | Median Newton step over C⁺'s, `none` | 1.66 (K1) | 2.5 | Holds |
| T4 | Median Newton step over C⁺'s, `slcw` | 1.92 (K1) | 3 | Holds |
| Containment | Samples with a crosswind viscosity at a cell Péclet number of at most 1 | None | None | Holds |

Three of these margins need a caution.

- **T2 against A is the closest.** S would fail it at 130 iterations and takes 121. The excess over
  A is the diagonal law's: C⁺ takes 122.
- **The rest norm over C⁺'s is largest on the finest mesh at 1 M.** It is 1.15, 1.14 and 1.25 on the
  three meshes. Three meshes do not show whether it would stay below 1.5 on finer ones.
- **T1's ratio to A at 0.8 nm carries an uncertainty of 0.09,** because the two routes to each
  current differ most there. The ratio is 0.145 below its bound, so more than the uncertainty
  decides it.

## The registered expectations

[results/expectations.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/expectations.csv) holds each one. All of them held.

| Expectation | Outcome |
|---|---|
| C⁺'s salt flux at its reversal bias on K3 is more than 10 % below A's | Held, at 21.9 % |
| S's reversal bias on K3 is 0.5 to 1.5 mV below A's | Held, at 0.80 mV |
| S and C⁺ under `none` abort at the pinned configuration, as A does | Held. All three abort at the positivity gate |
| S under `sl` converges at the pinned configuration | Held, in 92 iterations |

## What the runs show

### The coupled law holds rest and the Newton solve

- **S rests as C⁺ does.** S's spread for Na⁺ is 2 to 6 % above C⁺'s, and for Cl⁻ 15 to 23 % below
  it. A's is 38 to 64 times larger for Na⁺.
- **S's flow at rest is a little larger than C⁺'s,** by 4 to 6 % at 0.1 M and by 14 to 25 % at 1 M,
  and it falls to the finest mesh as C⁺'s does. At 0.1 M almost all of the excess lies outside the
  lumen, where the ratio is 1.00 to 1.01 ([results/rest-lumen.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/rest-lumen.csv)). At 1 M
  the lumen's own ratio is 1.08 to 1.14. Why the coupling raises the discretisation's flow at rest
  was not investigated.
- **Newton takes the same path.** S and C⁺ take 45 iterations each at 0.1 M and 42 each at 1 M, as A
  does, with no step forced and no abort.

### The shift from v1

K1 on the working mesh. [results/shift.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/shift.csv) has both signs of the bias, which
agree to 0.1 percentage points.

| Salt | Bias | Model | Current | Transport number | Flow | Na⁺ at the wall | Share of the current within 0.5 nm |
|---|---|---|---|---|---|---|---|
| 0.1 M | +50 mV | A | 0.0771 nA | 0.869 | 0.460 nm³/ns | 0.885 M | 0.408 |
| 0.1 M | +50 mV | C⁺ | −0.2 % | −0.011 | −4.1 % | +13.6 % | 0.421 |
| 0.1 M | +50 mV | **S** | +6.4 % | +0.013 | −6.3 % | +13.6 % | 0.444 |
| 0.1 M | +150 mV | A | 0.2233 nA | 0.855 | 1.282 nm³/ns | 0.872 M | 0.407 |
| 0.1 M | +150 mV | C⁺ | −0.7 % | −0.013 | −5.6 % | +13.5 % | 0.418 |
| 0.1 M | +150 mV | **S** | +4.5 % | +0.014 | −7.6 % | +13.1 % | 0.442 |
| 1 M | +50 mV | A | 0.5135 nA | 0.511 | 0.399 nm³/ns | 1.972 M | 0.346 |
| 1 M | +50 mV | C⁺ | +0.5 % | −0.012 | −12.1 % | +9.8 % | 0.348 |
| 1 M | +50 mV | **S** | +1.1 % | +0.010 | −12.2 % | +9.8 % | 0.355 |
| 1 M | +150 mV | A | 1.5403 nA | 0.510 | 1.191 nm³/ns | 1.972 M | 0.346 |
| 1 M | +150 mV | C⁺ | +0.4 % | −0.012 | −12.2 % | +9.7 % | 0.348 |
| 1 M | +150 mV | **S** | +1.0 % | +0.010 | −12.3 % | +9.8 % | 0.355 |

- **The coupled law raises the current of a charged pore at low salt.** At 0.1 M and 50 mV it is 6.4
  % above v1's, where C⁺'s is within 0.2 %. The rise is surface conduction: over the lumen's core,
  the current within 0.5 nm of the wall grows by 16 %, and in the rest of the lumen it stays within
  0.1 % of v1's. That is the direction the brief gives, because a counter-ion whose co-ions are
  depleted moves with `𝒟_i`, 14 to 34 % above `m_i`. At 1 M the rise is 1.1 %.
- **The transport number moves the other way from C⁺'s,** by +0.013 at 0.1 M and +0.010 at 1 M,
  where C⁺'s falls by 0.011 and 0.012.
- **The flow falls a little further than C⁺'s,** 6.3 % against 4.1 % at 0.1 M. At 1 M the two are
  equal, at 12 %.

Whether the higher surface conduction is right is the note's hypothesis for the double layer, which
Rung 3 tests. Nothing here judges it.

### The salt flux between unequal reservoirs

K3, by the reaction flux ([results/k3.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/k3.csv)).

| Model | Reversal bias | Salt flux there, against A's | Salt flux at zero applied bias, against A's | Current at zero applied bias |
|---|---|---|---|---|
| A | 33.71 mV | — | — | −0.1868 nA |
| C⁺ | 32.87 mV | −21.92 % | −24.04 % | −0.1785 nA |
| **S** | 32.91 mV | +0.01 % | +0.36 % | −0.1824 nA |

S restores the salt flux that the diagonal law loses, to 0.01 % of v1's. This is an identity of the
law in a neutral bulk and shows that the assembly is right. It does not show that v1's salt flux is
the measured one, as the brief explains.

### The stabilised modes

**The bias vanishes (T1).** The bias of the current on P at −0.05 C/m² and +50 mV, with the
disagreement of the two routes as its uncertainty ([results/modes.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/modes.csv)).

| Wall size | Mode | A | C⁺ | S | S over A |
|---|---|---|---|---|---|
| 0.8 nm | `sl` | 10.02 ± 0.32 % | 13.77 ± 0.34 % | 13.58 ± 0.48 % | 1.355 ± 0.09 |
| 0.8 nm | `slcw` | 9.98 ± 0.32 % | 13.48 ± 0.32 % | 13.44 ± 0.47 % | 1.347 ± 0.09 |
| 0.4 nm | `sl` | 3.285 ± 0.014 % | 4.429 ± 0.017 % | 4.401 ± 0.024 % | 1.340 ± 0.013 |
| 0.4 nm | `slcw` | 3.285 ± 0.014 % | 4.429 ± 0.017 % | 4.401 ± 0.024 % | 1.340 ± 0.013 |
| 0.2 nm | `sl` | 0.833 ± 0.0003 % | 1.107 ± 0.0003 % | 1.106 ± 0.0004 % | 1.327 ± 0.001 |
| 0.2 nm | `slcw` | 0.833 ± 0.0003 % | 1.107 ± 0.0003 % | 1.106 ± 0.0004 % | 1.327 ± 0.001 |

- **S's bias is the diagonal law's.** S and C⁺ differ by less than 2 % of either bias everywhere,
  with S's the smaller. What exceeds A's therefore comes with the exact Einstein relation. The brief
  expected the term's added diffusion to be larger still in S, and over S's own larger current no
  excess shows.
- **Every comparison of T1 is decided by more than its uncertainty.** The closest is the ratio to
  A's at 0.8 nm, which is 0.145 below its bound with an uncertainty of 0.091. At 0.4 and 0.2 nm the
  uncertainty of the ratio is 0.013 and 0.001.
- **The observed rates approach 2:** A 1.61 then 1.98; C⁺ 1.64 then 2.00; S 1.63 then 1.99 under
  `sl` on the current, and A 1.41 then 1.94; C⁺ 1.24 then 1.93; S 1.25 then 1.90 on the transport
  number.
- **At 0.4 nm the crosswind is all but off,** with one active sample, in C⁺. At 0.2 nm it is off for
  all three models, so `slcw` and `sl` are one mode there.

**The rescue (T2).** P at 1.0 nm and −0.12 C/m², to +50 mV
([results/rescue.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/rescue.csv)).

| Model | `none` | `sl` | `slcw` | Current under `sl` and `slcw` |
|---|---|---|---|---|
| A | Aborts at −0.1 C/m² | 81 iterations | 86 iterations | 0.1224 and 0.1383 nA |
| C⁺ | Aborts at −0.08 C/m² | 93 iterations | 122 iterations | 0.1122 and 0.1389 nA |
| **S** | Aborts at −0.08 C/m² | 92 iterations | 121 iterations | 0.1193 and 0.1468 nA |

- **All three abort under `none` at the positivity gate,** on Cl⁻ at the wall, C⁺ and S one step of
  the wall charge before A.
- **The streamline term alone rescues every model,** in fewer iterations than with the crosswind.
- **The rescued currents are not accurate.** Under `slcw` the crosswind changes S's current by 23 %
  from `sl`'s on this mesh, whose cell Péclet number reaches 5.4 in S. The mode buys convergence on
  such a mesh, not a result.
- **Containment holds.** On S's converged `slcw` states no sampled point with a cell Péclet number
  of at most 1 has a crosswind viscosity. The crosswind acts at 71 samples at 0.8 nm.

### What a stabilised mode costs the state of rest

K1 at zero bias. `sl` and `slcw` agree to five digits here, because the crosswind is off, so one
column stands for both. [results/rest-modes.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/rest-modes.csv) adds the third level and
Cl⁻.

| Salt | Mesh | Model | Spread of Na⁺, `none` | Under a mode | Rest norm in 10⁻⁴, `none` | Under a mode |
|---|---|---|---|---|---|---|
| 0.1 M | Working | A | 0.3190 | 0.3282 | 1.75 | 2.12 |
| 0.1 M | Working | C⁺ | 0.0067 | 0.0049 | 2.91 | 2.56 |
| 0.1 M | Working | **S** | 0.0068 | 0.0051 | 3.06 | 2.69 |
| 0.1 M | Finest | A | 0.3193 | 0.3249 | 1.02 | 1.33 |
| 0.1 M | Finest | C⁺ | 0.0049 | 0.0031 | 1.82 | 1.72 |
| 0.1 M | Finest | **S** | 0.0050 | 0.0032 | 1.93 | 1.83 |
| 1 M | Working | A | 0.1339 | 0.1346 | 0.99 | 0.98 |
| 1 M | Working | C⁺ | 0.0033 | 0.0028 | 1.45 | 1.36 |
| 1 M | Working | **S** | 0.0035 | 0.0028 | 1.67 | 1.56 |
| 1 M | Finest | A | 0.1341 | 0.1344 | 0.45 | 0.45 |
| 1 M | Finest | C⁺ | 0.0027 | 0.0024 | 0.69 | 0.66 |
| 1 M | Finest | **S** | 0.0028 | 0.0025 | 0.87 | 0.82 |

A mode costs C⁺ and S nothing at rest: their rest norm falls by 4 to 12 %, and their spread of Na⁺
by 2 to 38 %. It raises A's rest norm at 0.1 M by 21 to 31 % and leaves it as it was at 1 M.

### The cost of a Newton step

T4's runs had the machine to themselves ([results/timing.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/timing.csv)). The table gives
the median wall time of one step.

| Case | Mode | A | C⁺ | S | C⁺ and S over A | S over C⁺ |
|---|---|---|---|---|---|---|
| K1 0.1 M working | `none` | 0.83 s | 1.41 s | 2.34 s | 1.7 and 2.8 | **1.66** |
| K1 0.1 M working | `slcw` | 1.57 s | 4.55 s | 8.71 s | 2.9 and 5.6 | **1.92** |
| P 0.2 nm | `none` | 0.39 s | 0.76 s | 0.81 s | 1.9 and 2.1 | **1.06** |
| P 0.2 nm | `slcw` | 0.75 s | 3.34 s | 4.32 s | 4.4 and 5.7 | **1.29** |

- **The times scatter.** Within one run the slowest step takes up to 1.8 times the fastest, and S
  over C⁺ differs between the two cases. T4 does not depend on the scatter: S's slowest step over
  C⁺'s fastest is at most 2.44 under `none` and 2.39 under `slcw`.
- **The diagonal law and the coupling share the cost over v1.** C⁺ holds 39 to 42 % of S's excess over
  A on K1, and 72 to 88 % on P. S takes 2.1 to 2.8 times A's step under `none` and 5.6 to 5.7 times
  under `slcw`. Whether that is acceptable is the author's question.

The next table breaks a step on K1 at 0.1 M into its parts, in seconds
([results/profile.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/profile.csv)). The slots are parts of the linearisation, each
assembled alone, so they do not sum to it exactly.

| Mode | Model | Linearise | Flux slot | Streamline | Crosswind | Body force | Other slots | Factor and solve | One residual | Gates |
|---|---|---|---|---|---|---|---|---|---|---|
| `none` | A | 0.32 | 0.23 | — | — | 0.06 | 0.27 | 0.27 | 0.06 | 0.011 |
| `none` | C⁺ | 1.20 | 1.11 | — | — | 0.19 | 0.28 | 0.28 | 0.11 | 0.010 |
| `none` | **S** | 1.67 | 1.61 | — | — | 0.19 | 0.30 | 0.27 | 0.13 | 0.010 |
| `slcw` | A | 1.17 | 0.22 | 0.62 | 0.16 | 0.06 | 0.28 | 0.23 | 0.17 | 0.006 |
| `slcw` | C⁺ | 6.08 | 1.10 | 4.41 | 0.68 | 0.19 | 0.30 | 0.30 | 0.63 | 0.011 |
| `slcw` | **S** | 8.44 | 1.58 | 6.14 | 0.85 | 0.19 | 0.29 | 0.29 | 0.79 | 0.010 |

- **The time goes into linearising the transport rows.** Under `none` that is the flux slot. Under
  `slcw` the streamline slot takes 73 % of S's linearisation and 72 % of C⁺'s, because its integrand
  carries the row's whole wind twice and is integrated at four orders more.
- **The linear solve is the same for all three models,** near 0.3 s, because the coupling adds no
  unknown and no block that the diagonal law does not fill.

### Against the prototype's numbers

The brief gives the numbers of its reviewer's rough prototype. The table compares the ones that are
comparable. Those for T1 and T2 are not (*Departures*, 1).

| Measure | Prototype | Here |
|---|---|---|
| Spread of Na⁺ on the working mesh, 0.1 and 1 M | 0.0068 and 0.0035 | 0.0068 and 0.0035 |
| Rest norm over C⁺'s, 0.1 M, three meshes | 1.01, 1.00, 1.01 | 1.05, 1.04, 1.06; over the lumen alone 1.01, 1.00, 1.01 |
| Rest norm over C⁺'s, 1 M, three meshes | 1.09, 1.08, 1.14 | 1.15, 1.14, 1.25; over the lumen alone 1.09, 1.08, 1.14 |
| Current on U against A's, 0.1 and 1 M | 2 × 10⁻⁵ and 7 × 10⁻⁵ | 1.3 × 10⁻⁵ and 7.2 × 10⁻⁵ |
| Salt flux on K3 against A's, S and C⁺ | 1 × 10⁻⁴ and −21.9 % | 1 × 10⁻⁴ and −21.9 % |
| Reversal bias of A, C⁺ and S | 33.71, 32.87 and 32.91 mV | 33.71, 32.87 and 32.91 mV |
| Seconds a step on K1 at 0.1 M, `none`: A, C⁺, S | 0.7, 2, 3 | 0.8, 1.4, 2.3 |
| Seconds a step on K1 at 0.1 M, `slcw`: A, C⁺, S | 1.2, 7, 17 | 1.6, 4.5, 8.7 |

**The one disagreement is the rest norm, and it is explained.** The prototype's norm was the
lumen's. The brief defines it over the whole fluid, which R1 uses, and R1 holds on either.

## The pilot and the checks

[results/pilot.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/pilot.txt), as committed before the marks:

```text
The pilot, on A alone: P at 0.5 M and +50 mV

Bias of the current:
  wall 0.8 nm  sl    10.023 %  (1.588780e-10 A under none; routes differ by 1.9e-03)
  wall 0.8 nm  slcw   9.981 %  (1.588780e-10 A under none; routes differ by 1.9e-03)
  wall 0.4 nm  sl     3.285 %  (1.582725e-10 A under none; routes differ by 7.6e-05)
  wall 0.4 nm  slcw   3.285 %  (1.582725e-10 A under none; routes differ by 7.6e-05)
  wall 0.2 nm  sl     0.833 %  (1.579485e-10 A under none; routes differ by 1.3e-06)
  wall 0.2 nm  slcw   0.833 %  (1.579485e-10 A under none; routes differ by 1.3e-06)

The pinned configuration:
  (1 nm, -0.12 C/m2): none aborted at -0.1 C/m2, 0 mV; slcw ok in 86 iterations
Pinned: (1.0, -0.12)
```

[results/checks.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/checks.txt), as committed before the marks:

```text
Checks on the law, no solve
  pass  the friction equations hold by substitution at the eight points: the assembled fluxes 8.41e-16, the coefficients 2.05e-15
  pass  the assembled flux is -sum_j L_ij grad(mu~_j) on a manufactured state: median Na+ 2.04e-10, Cl- 4.39e-10
  pass  the bulk returns v1's m_+ + m_- 3.33e-16, t_+ 2.22e-16 and D_s 2.22e-16
Checks on solves: K1, 0.1 M, +50 mV from zero bias, the working mesh
  pass  C+ under none, against Spike 5a's C: current_A 6.66e-16, transport_number 2.22e-16, eof_m3_s 4.44e-16
  pass  S0 under none, against C+: current_A 2.22e-16, transport_number 2.22e-16, eof_m3_s 2.22e-16
  pass  S0 under sl, against C+: current_A 1.78e-15, transport_number 0.00e+00, eof_m3_s 4.44e-16
  pass  S0 under slcw, against C+: current_A 2.22e-16, transport_number 2.22e-16, eof_m3_s 2.22e-16
  pass  S's L at 357023 integration points: asymmetry 3.62e-16, least eigenvalue 2.794e-03, least friction 5.518e-02; the friction equations hold to 2.02e-11
All checks pass.
```

The least friction and the smaller eigenvalue of `L` were also asserted at every integration point
of each of the 114 states of S that were measured. The least values are 0.047 and 2.4 × 10⁻³, in the
solve's units.

## How the models were built

The extension is one file, [extension/nanopnp_spike5b.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/extension/nanopnp_spike5b.py). It
registers three models through the `model` door and one mode through the `stabilisation` door.

| Model | `physics.model` | Built as |
|---|---|---|
| A | `epnp-ns` | v1, unchanged |
| C⁺ | `spike5b-cplus` | v1's list of terms with its own flux, decrement and composition force; each flux carries `m_i` once |
| S | `spike5b-s` | C⁺'s list with the coupled law's coefficients and one more drift, the other ion's |
| S₀ | `spike5b-s0` | S's list on coefficients whose friction is multiplied by zero, for the checks |

- **One override feeds everything.** The kernel's diffusion term, the stabilisation and the cell
  Péclet diagnostic all read the row's diffusivity from `NondimensionalCoefficients.diffusivity`.
  Each model subclasses `CoupledModel` and, for its physics, overrides `coefficients()` alone, so
  that this method returns `L_ii/c̃_i`. v1's own stabilisation term then takes the model's
  diffusivity, and its wind is the sum of the model's drifts, as for v1. Candidate P is therefore
  v1's operator with no line of its own.
- **S's row** is `𝔻_ii (∇c̃_i + c̃_i g_i) + c̃_i h (∇c̃_j + c̃_j g_j) − Pe ũ c̃_i`, with `g` the
  electric, steric and decrement parts of `∇μ̃` and `h = L_+−/(c̃_+ c̃_−)`. Every factor stays
  finite where an ion is absent.
- **The mode `slcw`** is `StreamlineStabilisation` with the crosswind on and a name of its own.
- **Shared parts are built once.** The kernel compiles each integrand and evaluates a node once only
  if it is the same object, so each side of an assembly keeps its expressions. The permittivity's
  derivatives are taken in the driver, of which it is a function, and not in each ion.

### What the extension interface could and could not express

It expressed every model and mode with no change to `src/`, and no composite slot was needed. The
route differs from the one that the brief's reviewer proposed: neither a stabilisation term of the
model's own nor a different Péclet diagnostic was needed for the right numbers. Six limits remain.

1. **The quantities stage and the Péclet diagnostic evaluate their expressions as trees.** The
   kernel compiles what a solve integrates, and nothing compiles what is evaluated afterwards. A
   tree walks a shared part once for every path to it. One point of C⁺ under `slcw` spent 128 s in
   the quantities stage, beside a solve of 66 s. The extension's models therefore compile their own
   terms when they are handed a finished state, which brings the stage to about 1 s and moves no
   value. Phase A should have the kernel do this.
2. **A class handed as a builder has no stable digest.** The door hashes a class's generated
   `__init__` with its defaults, and the default list of terms holds functions, whose text carries
   their address in memory. The models' digests, and the solve keys and manifests' hashes that
   follow, therefore differ from process to process. The numbers do not. A function as the builder
   avoids it, as v1's own builders do. This was found after the marks, so the extension was left as
   it had been measured.
3. **The door does not key the law.** The digest covers the terms and the builder. The law's
   coefficients are in classes that the builder's methods name, and a change to them alone would not
   move a key. Every run here used a store that no other version of the extension had written to.
4. **The solid blend still comes only under `physics.dielectric_gradient_forces`,** as Spike 5a
   found, so C⁺ and S are declared to require that switch.
5. **`StreamlineStabilisation` returns the name `supg` whatever its options are,** so a variant that
   forgets to override the name records the wrong mode.
6. **The Péclet diagnostic's recorded expression is written for v1.** It says `2 D_i` in the
   denominator, whatever the model's own diffusivity is.

## Patches, departures and choices

### Patches

No file of `src/` changed. For P alone, [scripts/lab.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/scripts/lab.py) replaces
`nanopnp.solve.state.wall_distance` in its own process, under the ruling below. A's numbers on K1, U
and K3 come from the unpatched program.

### Departures from the brief

**1. P takes the exact wall distance, by the author's ruling of 22 December 2026.** The program
refuses P at a wall size of 0.8 nm and coarser. Its wall-distance gate (`NUM-34`) finds a computed
distance below zero there, which would stop T1 at its first level and T2 at all five of its
candidates. The parent session reproduced this and put three options to the author, who chose the
exact distance. Every solve on P, for all models, modes and wall sizes, therefore takes the analytic
distance to the pore wall, capped at 3 nm, in place of the program's computed field. The membrane's
faces are no source. The run still passes through the solve stage, the gate and the manifest, and no
bound moved. The parent session records the ruling in `ruling-1.md` on its own branch.

- **The cost to A.** Against the unpatched program, where its gate accepts the mesh, A's current
  under `none` is 0.71 % higher at 0.4 nm and 0.63 % lower at 0.2 nm
  ([results/own-distance.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/own-distance.csv)). The substituted field's least value lies
  between 5 × 10⁻⁶ and 3 × 10⁻⁵ nm.
- **What had been seen before the pilot.** To find the cause, A was solved on P at library level
  under three wall distances, before the ruling and the pilot. C⁺ and S had not been solved at all.

| Wall distance | A's current, `none`, 0.8 nm | A's bias under `sl`, 0.8 and 0.4 nm | At (1.0, −0.12), `none` and `slcw` |
|---|---|---|---|
| The program's field, its gate skipped | 0.0903 nA | 4.11 and 3.25 % | Aborts; 93 iterations |
| The exact distance, capped at 3 nm | 0.1587 nA | 10.02 and 3.28 % | Aborts; 86 iterations |
| A constant 3 nm | 0.1860 nA | 11.61 and 3.89 % | Aborts; 90 iterations |

The first row is close to the brief's prototype numbers for A, 4.07 and 3.22 % and 92 iterations, so
the prototype very probably ran on the program's field with the gate skipped. At 0.8 nm a fifth of
the lumen's samples of that field are negative. **The brief's prototype numbers for T1 and T2 are
therefore not comparable with those above.**

**2. `NUM-26`'s route check was not in force on P.** The program's quantities stage refuses a
current whose two routes, the indicator form and the reaction flux, differ by more than 0.1 %. At
0.8 nm A's differ by 0.16 to 0.20 %. On P every walk therefore ends at the solve stage, and the
current is the reaction flux on *cis*, as `test_stabilised_mode.py` measures this pore. The parent
session accepted this on two conditions, both met here: each comparison of T1 carries the
disagreement as its uncertainty, and the change is kept to P. **The largest disagreement seen is
0.85 %,** for S under `sl` at T2's configuration and +25 mV. No comparison of T2 reads a current. At
0.8 nm the largest is 0.29 %. At 0.4 nm it is at most 0.013 %, and at 0.2 nm at most 0.0003 %. K1, U
and K3 kept the program's check.

**3. The checks ran more than once.** The full set ran twice, and earlier runs were stopped while
the extension's compiled evaluation was being written. The committed output comes from an empty
store and the committed scripts. The pilot's first half also ran twice, because the first attempt
stopped at `NUM-26`. The extension last changed before the committed run of the checks.

**4. The scripts changed three times after the pilot.** The scorer gained T1's uncertainties before S ran
on P. `run.py` gained one reported solve, A under `sl` at T2's configuration, after the marks. The
diagnosis of the rest norm, [scripts/rest_lumen.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/scripts/rest_lumen.py), was also added after
them. None of the three changes a mark. The marks but T4 were first computed in memory from the
stored records, to decide whether candidate M was needed. `score.py` later wrote the same
comparisons from the same records.

**5. One check was added.** S's assembled fluxes on K1 at +50 mV satisfy the two friction equations
at every integration point, with the driving forces taken from v1's own functions, to 2 × 10⁻¹¹.

### Choices the brief leaves open

| Choice | Reason |
|---|---|
| ⟨c⟩ in the friction `ξ/⟨c⟩` is the clamped driver of the fits | The brief names "the driver ⟨c⟩" of `PHY-10` |
| P's reservoir radius is 25 nm and its membrane's permittivity 2.0 | They are the test's |
| "Every integration point" is every point of the triangle rules of order 3 to 12 | NGSolve picks each slot's order itself, and does not report it |
| A Newton step's time runs from one accepted step to the next, and each solve's first step is left out | The first step carries the building of the form |
| T4 on K1 takes the path from 0 to +50 mV, and on P the whole path | The brief names the case and not the path |
| The share of the current near the wall is that of the axial current over the lumen's core, from the assembled flux | A share needs a density, which the reaction flux does not give; the core leaves out the rims |
| A warm start that fails counts as an abort, though the program then solves the point cold | The brief hands each solve the last one's state |

## What the result means

### For step 3 of Phase A

- **The coupled law can be built on the kernel as it stands.** It keeps C⁺'s state of rest and C⁺'s
  Newton path, returns v1's conduction and salt transport in a neutral bulk, and stays positive
  definite at every integration point of the 114 states of S that were measured. It is symmetric by
  construction.
- **It needs no composite stabilisation slot.** v1's per-species operators serve when they are fed
  the row's own diffusivity `L_ii/c_i` and the rest of the row as its wind. Step 3 can plan on
  `NUM-14`'s operators, and `none` stays the production policy (`NUM-11`).
- **The cost is the author's decision.** A step of S takes 2.1 to 2.8 times v1's under `none` and 5.6 to
  5.7 times under `slcw`, of which the diagonal law alone brings 39 to 88 %. Nearly all of the excess
  on K1 is linearisation, which is where compiled assembly, one of Spike 5c's subjects, would act.
- **The model should say its own coefficients in one place.** A `FreeEnergyModel` that hands the
  kernel one diffusivity a row, as here, feeds the flux, the stabilisation and the diagnostic
  without a second route to keep in step.
- **The size of the friction still needs data.** The third coefficient here is a stand-in from v1's
  fits. Its value sets the rise of surface conduction, which is the visible change on a charged
  pore. Step 3's measured `κ`, `t_+` and salt diffusion, with activity data for the thermodynamic
  factor, replace it, and Rung 3 has to test it inside a double layer.

### For the decision log's row *Phase A re-ordered*

The row makes step 3 conditional on this spike: "if the coupled flux cannot be stabilised, Phase A
stops at step 2 and the diagonal law is the fallback". The coupled flux can be stabilised, per
species, so the condition is met on the spike's cases. The row's other rationale stands: the
diagonal law loses 22 % of v1's salt flux at the reversal bias on K3, and the coupled law returns
it.

### What the spike does not show

- **It tests the form of the law and not its values.** R2 and R3 compare S with v1, never with a
  measurement.
- **It covers one radius for each pore, one 1:1 salt and biases up to 150 mV,** with a friction that
  is positive everywhere. A salt with a negative fitted `𝒟_+−` is untested.
- **It covers the sharp split alone.** The coupled flux across `PHY-20`'s blend band was outside the
  brief.
- **P's results rest on an exact wall distance that the program does not have.** On its own field
  the program refuses these meshes, so the modes' rescue of a coarse pore with every correction on
  is not something a user can reach today.
- **T2 is one configuration,** the first of the brief's five.
- **The flow terms of `reference` were left out,** as the brief says.

## Reproducing it

`uv run --with-editable` puts both extensions beside the project without a change to
`pyproject.toml` or `uv.lock`. From the repository's root, with `$WORK` a folder outside it:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
SPIKES=docs/plans/sessions/future-directions/spikes
SPIKE=$SPIKES/spike-5b-coupled-flux
git archive aa1c4f6 $SPIKES/spike-5a-consistent-pair/extension | tar x -C $WORK
spike() { uv run --frozen --with-editable $SPIKE/extension \
    --with-editable $WORK/$SPIKES/spike-5a-consistent-pair/extension python "$@"; }

spike $SPIKE/scripts/checks.py --work $WORK/checks
spike $SPIKE/scripts/run.py --work $WORK/runs --groups pilot-bias p-own
spike $SPIKE/scripts/pilot.py --work $WORK/runs
spike $SPIKE/scripts/run.py --work $WORK/runs --groups path u k3 rest
spike $SPIKE/scripts/run.py --work $WORK/runs --groups bias rescue rest-modes
spike $SPIKE/scripts/run.py --work $WORK/timed --groups timed --jobs 1
spike $SPIKE/scripts/profile_step.py --work $WORK/timed
spike $SPIKE/scripts/score.py --work $WORK/runs --timed $WORK/timed
spike $SPIKE/scripts/rest_lumen.py --work $WORK/rest-lumen
```

- [results/runs.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/runs.csv) has one row for each point of every path, with its measures
  and its manifest's hash. T4's timed runs repeat some of those points and come last in the file.
  Another process gives another hash for C⁺ and S, for the reason above.
- `run.py` appends to [results/core-hours.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/core-hours.csv) and skips a setup that
  `$WORK` already records.

**Core-hours:** About 3.5 of the 24 allowed. Rows without a wall time are totals or estimates of
runs that wrote no record.

## After the independent check

**Added on 22 December 2026.** The parent session had this report checked by a fresh agent at
`10ef2f4` and recorded the result in `check.md` on its own branch. The verdict *stabilised per
species* stands, and every mark recomputed to the same outcome. This section adds the check's
caveats, all of which this session accepts, and what it confirmed of each. Nothing above has changed
except the paragraph near the top that points here, and no earlier file of `results/` has changed.

To confirm the caveats, [scripts/after_check.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/scripts/after_check.py) solved P at two more of the
brief's candidate configurations and ran T4's timed solves a second time, for about 0.4 core-hours.

### T2 is one configuration, and `sl` is the more robust rescue

Newton iterations in total on P's path, and where a path stopped
([results/after-check-rescue.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/after-check-rescue.csv)). The first row is T2's own.

| Configuration | Mode | A | C⁺ | S |
|---|---|---|---|---|
| 1.0 nm, −0.12 C/m² | `slcw` | 86 | 122 | 121 |
| 1.0 nm, −0.12 C/m² | `sl` | 81 | 93 | 92 |
| 1.0 nm, −0.16 C/m² | `slcw` | 152 | 182 | 180 |
| 1.0 nm, −0.16 C/m² | `sl` | 119 | 135 | 132 |
| 1.2 nm, −0.12 C/m² | `slcw` | Stalls at −0.12 C/m² | 143 | **Stalls at −0.10 C/m²** |
| 1.2 nm, −0.12 C/m² | `sl` | 91 | 112 | 108 |

- **`slcw` fails where `sl` does not.** At 1.2 nm Newton stops at its limit of 100 iterations, for S
  one step of the wall charge before A. A stops just short of the tolerance, with a relative update
  of 1.3 × 10⁻⁶ against 10⁻⁶, and S far from it, at 1.9 × 10⁻³. The pilot's rule would not have
  pinned this configuration, because A under `slcw` does not converge there.
- **T2's total hides the harder steps.** On the last three solves of T2's path, at the full charge,
  S takes 67 iterations against A's 41, a ratio of 1.63 where the total gives 1.41. C⁺ takes 67 as
  well, so the excess is the diagonal law's. Under `sl` the same three solves take 41 and 35.
- **No fixed part of the path is a steady measure either.** At (1.0, −0.16) under `slcw` the last
  three solves take 49 iterations in S and 73 in A, but the step to −0.14 C/m² takes 52 in S and 19
  in A. T2's two bounds would hold there on the totals, at 1.18 and 0.99.

**What step 3 can take from this:** it can plan on `NUM-14`'s operators, with the streamline term as
the rescue to rely on. The crosswind passed T2 where it was tested, but it costs iterations in every
configuration above, and close to its limit it can lose S before it loses v1.

### The cost of a step is a range

The first run had the machine to itself within its container, but its times fall into a fast group
and a slow one, and the models were not caught in the two equally. The second run was much steadier.

| Case | Mode | S over C⁺, first run | S over C⁺, second run | S over A, first run | S over A, second run |
|---|---|---|---|---|---|
| K1 0.1 M working | `none` | 1.66 | 1.25 | 2.8 | 2.4 |
| K1 0.1 M working | `slcw` | 1.92 | 1.36 | 5.6 | 5.8 |
| P 0.2 nm | `none` | 1.06 | 1.24 | 2.1 | 2.7 |
| P 0.2 nm | `slcw` | 1.29 | 1.33 | 5.7 | 5.8 |

- **T4 holds in both runs and in the check's.** In the second run S's slowest step over C⁺'s fastest
  is at most 1.69 under `none` and 1.65 under `slcw`.
- **S takes about 1.2 to 1.4 times C⁺'s step.** The second run's four medians lie in that range, and
  so does the linearisation in `profile.csv`, at 1.40 and 1.39. The first run's 1.66 and 1.92 on
  K1 did not repeat, and the check met the same scatter: K1 under `none` gave it 1.27 and then 1.73.
- **S takes 2.1 to 3.7 times v1's step under `none`, and 5.6 to 6.4 times under `slcw`,** over the
  two runs here and the check's. The author's question about the cost should be read with these
  ranges.
- **The diagonal law brings about two thirds of S's excess over v1.** The second run gives 66 to 70 %
  in all four comparisons, and the linearisation in `profile.csv` 65 and 68 %. The shares of 39 to 42
  % on K1 and 72 to 88 % on P given above, and the 39 to 88 % under step 3, are not reliable.
- **`profile.csv` and `timing.csv` disagree in seconds.** For C⁺ under `slcw` the parts of a step sum
  to 7.02 s, where `timing.csv` has a median of 4.55 s and the slowest step took 6.65 s. The second
  run's median is 4.01 s. The profile was most likely taken while the machine was slow. Its
  ratios agree with the second run, S's parts summing to 1.36 times C⁺'s, but its seconds should not
  be used.

**The raw step times are now committed.** T4 could not be recomputed from the first commit, which
held medians alone. [results/after-check-step-times.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/results/after-check-step-times.csv) holds
every step of both runs, and the medians of its run 1, without each solve's first step, are those of
`timing.csv`. The column `steps` of `timing.csv` says 24 for P where the median is over 25 steps,
because the scorer subtracted a first step from the one solve that takes none. No mark reads it.

### What a manifest records

- **A manifest of P does not say that the wall distance was substituted.** It holds the source `wall`,
  the cap of 3 nm and the measured minimum, and it lists no deviation for the distance, so it reads
  as a run on the program's own field. Under `FR-25` a manifest has to record every switch set away
  from the default, so P's manifests cannot reconstruct P's runs by themselves. That takes this
  report's first departure, with [scripts/lab.py](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-5b-coupled-flux/scripts/lab.py) at the commit that the manifest's
  `nanopnp` version names. The solve key does not hold the substitution either, which is why P has a
  store of its own.
- **Every manifest's hash changes from run to run, v1's included,** because the hash covers the solve's
  wall time. It also covers the version of `nanopnp`, which moves with each commit. For C⁺ and S the
  digest of the model's class changes between processes too, and with it the hashes of the solve and
  of what is computed from it. The sentence under *Reproducing it* that names C⁺ and S alone is
  therefore incomplete. Between the marks' run and the timed run, the manifests of A and S on K1 at
  zero bias differ in these entries and the timestamp only. No number depends on any of them.

### Smaller points

- **S had already run on K1 and U when the scorer gained T1's uncertainties.** *Departures*, 4 says
  only that it had not yet run on P, which is so. The change touches T1 alone, and T1 is measured on
  P.
- **The analytic distance is exact in the lumen alone,** where it is right to rounding. In the
  reservoirs it is interpolated on a coarse mesh. At wall sizes of 0.2 to 1.0 nm it is up to
  0.055 nm off within 1 nm of the wall and 0.16 nm beyond, and the check finds 0.06 and 0.19 nm.
  Every model shares the field, so the two sides of each comparison carry the same error.
- **The check answers R1's open question.** On a fifth mesh of K1, finer than the brief's, it finds the
  rest norm of S over C⁺'s at 1.27 at 1 M, against 1.25 on the fourth. That solve was not
  repeated here.

### Reproducing this section

With the shell set up as above and `$WORK/timed` the folder of T4's first run:

```bash
spike $SPIKE/scripts/after_check.py --act rescue --rescue $WORK/after-rescue
spike $SPIKE/scripts/after_check.py --act repeat --repeat $WORK/after-timed
spike $SPIKE/scripts/after_check.py --act tables --rescue $WORK/after-rescue \
    --timed $WORK/timed --repeat $WORK/after-timed
```
