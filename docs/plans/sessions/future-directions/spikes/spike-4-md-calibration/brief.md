# Spike 4 — bulk electrolyte MD on rented GPUs, its cost and its calibration: brief

**Status:** approved by the author on 22 December 2026, as written, with model M ruled to be
Madrid-Transport and the budget of 110 T4-hours confirmed against the Colab allowance, after an
independent review of the first draft and that reviewer's second pass and final read (Opus 5.6 at
high effort, the same day). This commit precedes every production run of the spike, and the file
is not edited afterwards; the spike's report records every departure from it. Planning only, not
normative requirements: `SPECIFICATION.md` always governs.

This is Spike 4 of [00-overview.md](../../00-overview.md), the calibration of MD-2 in
[multiscale-bd-md-qc.md](../../multiscale-bd-md-qc.md), which gates Wave 3 of
[01-project-replan-input.md](../../01-project-replan-input.md). The overview asks for the box and
trajectory lengths that converge the viscosity, the permittivity and the cation–anion Onsager
coefficient of NaCl and KCl from 0.1 to 2 M on two families of water and ion models, and for the
distortion that scaled-charge ions suffer at a wall of unscaled charges. This brief runs a pilot of
that, sized to one month of the author's Colab allowance: NaCl at 0.1 and 1 mol/kg, two models, and
one generic charged wall. What the pilot leaves out is listed at the end.

## The question

1. Can a cloud session run molecular dynamics unattended on Colab's GPUs, through Google's hosted
   Colab API, for runs of hours?
2. How long a trajectory does each bulk property need for a stated standard error, at the dilute
   end and at 1 mol/kg? The answer is a cost model for MD-2's Mode A, in GPU-hours a state point.
3. Which of two force fields returns the bulk properties that v1's corrections file was fitted to?
4. How far does a double layer at a charged wall change when scaled-charge ions meet unscaled
   wall charges?

The spike does not fit a correction, does not touch `data/corrections/`, and does not measure
transport under confinement, which is Mode B's.

## Where it runs

Every simulation runs on a Colab runtime that the session creates through the hosted API at
`colaboratory.googleapis.com`: its REST methods for runtimes and its MCP endpoint for sessions and
`execute_code`. The quota project is `nanopnp-colab`, which the author had created for this, and
the credential is the environment's `NANOPNP_COLAB_ADC`. The parent session's pilot on
22 December 2026 established what follows.

- A T4 runtime was created in seconds, and OpenMM 8.6.1 with CUDA installed in under a minute. On
  the T4, four-site water with NaCl at a 2 fs step ran at 345 ns/day in a 4.5 nm box (11,518
  particles) and at 83 ns/day in an 8 nm box (66,936 particles).
- One `execute_code` call is cut off after 600 s while its code keeps running, and the same
  `session` and `executionId` reattach to it. A runtime's proxy token lasts about an hour. A file
  moves in requests of under 50 MB. An access token lasts an hour and is renewed from the
  credential. Google publishes no idle or lifetime limit for a runtime.
- OpenMM ships OPC with ions and neither TIP4P/2005 nor a Madrid model. Its
  `MonteCarloFlexibleBarostat.computeStressTensor` returns the stress tensor, also at constant
  volume, so the Green–Kubo viscosity is available in it; the review found it on the CPU and did
  not time it on a GPU.

**Rules for the author's account.**

- The session creates runtimes named `nanopnp-s4-` and a suffix, at most two at a time, and deletes
  each as soon as its work is copied out, and all of them at any stop. It touches no runtime it did
  not create, and no project, API, role or other Google service.
- **A watchdog runs on every runtime.** The script there releases the runtime when its queue ends,
  after a fixed wall time, or after two hours without a heartbeat from the session. No job runs
  longer than four hours. A session that starts or restarts first lists the `nanopnp-s4-` runtimes
  and deletes any that its state file does not claim. A deletion that fails is retried, and then
  reported to the parent session at once.
- No credential, access token or proxy token is printed, committed or sent anywhere but to Google.
- **The GPU** is the T4 at the standard shape. Where the T4 cannot be had for 30 minutes, the L4
  serves, and the report says which runs took it. The speeds of the L4, the G4 and the A100 on the
  8 nm box are measured for two minutes each and reported, for the cost model alone.
- **Budget: 110 T4-hours** in total, counted for each runtime from its creation to its deletion
  and logged in `results/gpu-hours.csv` at every poll; an hour on the L4 counts as 1.5, and a
  minute on the A100 as five. The API reports no balance of compute units. At the
  community-measured rate of about 1.2 units an hour for the T4 that is about 135 units, and the
  author confirms at the approval that the allowance covers it. At the budget the session stops,
  deletes its runtimes and reports what it has.

## Stage 0 — the plumbing, before any production run

| Check | What it does | Passes when |
|---|---|---|
| Survival | One 2-hour run of pure water, started by one call and polled no more often than every 15 minutes, with the session idle between polls | The run ends with no restart. Where the runtime is reclaimed, the other way of holding it (the run inside the kernel's own execution, or detached from it) is tried once |
| Restart | A run is stopped at a checkpoint and resumed on a fresh runtime | The resumed run starts from the checkpoint's positions, velocities and box, bit for bit |
| Retrieval | A run's result files are copied to the session's container | Their checksums agree |
| Watchdog | A runtime is left with no heartbeat, its limit set to ten minutes for the test, and another with an empty queue | Each releases itself, and the API lists neither afterwards |

Stage 0 also times two minutes of every system of the plan, model M's pair table included, and
the stress tensor's call at a sampling of every 10 fs. Where the plan recomputed from those speeds
exceeds 100 T4-hours, the session drops, in this order, the 8 nm run, variant W2 and the
Green–Kubo runs, and says so. A pair table that slows model M by 30 % would bring all three
drops into force.

**Mark G0:** the four checks pass. Where one fails, the spike stops after Stage 0 with the verdict
*Colab not usable unattended*, and the report says what failed.

## The models and the protocol

- **M:** TIP4P/2005 water with the Madrid-Transport Na⁺ and Cl⁻, whose charges are scaled to
  ±0.75 e and whose ion–ion and ion–water Lennard-Jones terms are given pair by pair. The session
  writes the force-field file from the papers, in the spike's folder, with the source of each
  parameter. The overview names Madrid-2019, at ±0.85 e. Its bulk answer at 1 mol/kg is published
  and misses this brief's bands before any run: `D` of Cl⁻ about 18 % low and a viscosity 24 %
  above water's where the measured rise is 10 %. Madrid-Transport is the same water and the same
  file with a few numbers changed, built for transport. It is near the edge of the bands too:
  its published `D` of Cl⁻ at 1 mol/kg is 10 % low, and about 5 % low if a second group's
  conductivities are read back to diffusivities. **The author rules at the approval** whether M
  is Madrid-Transport, as written here, or Madrid-2019. Under Madrid-2019 the wall has 17 sites of
  −1 e against 20 Na⁺ on a face, spread as evenly as the lattice allows, W2′ has 20 sites of
  −0.85 e and W2 has 17, on a lattice of 0.3075 nm; the published viscosity at 1 mol/kg is
  1.05 mPa·s; G2's table takes that model's values, σ of 0.260838, 0.423867 and 0.300512 nm for
  Na–O, Cl–O and Na–Cl, peaks at 0.232 and 0.305 nm, `D` of 1.11 and 1.45, and the density of the
  paper's supplement; and the expectations on Cl⁻ and on the transport number are rewritten
  before any run.
- **O:** OPC water with the unscaled Na⁺ and Cl⁻ that OpenMM's `amber14/opc.xml` ships, the 12-6
  set of Sengupta and others (2021) under the Lorentz–Berthelot rules. The review found no
  published conductivity for it.
- **The protocol**, the same for both: OpenMM on the CUDA platform at mixed precision; particle-mesh
  Ewald with a 1.0 nm cut-off, which is the Madrid papers' and wider than OPC's 0.8 nm, and the
  long-range dispersion correction; rigid water; a 2 fs step; 298.15 K. Each state is equilibrated
  once at 1 bar for 2 ns, and its replicas run at the mean volume of the second nanosecond under
  one global Nosé–Hoover chain at about 1 ps⁻¹, which leaves transport unchanged. A Langevin
  thermostat is not used in production, because it damps the momentum that every transport
  property here depends on.
- **Replicas and errors.** A state is run as five replicas from different velocity seeds. A
  standard error is taken over blocks of 2 ns within the replicas, 100 blocks a state, and the
  scatter of the five replicas' means is reported beside it. Every quantity derived from the
  Onsager coefficients is computed from the coefficients pooled over the blocks, with a
  delete-one-block jackknife for its standard error: a ratio averaged block by block is biased,
  and for the friction share badly. The density takes its error from blocks of 100 ps of the
  equilibration's second nanosecond.

## The systems

| System | Contents | Box edge | Production, each model |
|---|---|---|---|
| Water | 1,430 waters | 3.5 nm | 3 × 10 ns |
| 1 mol/kg | 20 ion pairs in 1,110 waters | 3.2 nm | 5 × 40 ns |
| 0.1 mol/kg | 8 ion pairs in 4,441 waters | 5.1 nm | 5 × 40 ns |
| 0.1 mol/kg, large | 30 pairs in 16,650 waters | 8.0 nm | 1 × 20 ns, model M alone |
| Water, stress sampled every 10 fs | 1,430 waters | 3.5 nm | 3 × 5 ns, model M alone |
| Wall | See *The wall* | 7.6 nm square, 4 nm of water | 5 × 10 ns for each of three variants |

A collective quantity's error depends on the trajectory's length and not on the number of ions,
so the boxes are small and the runs long. The 8 nm run tests that the small dilute box carries no
bias of its size. The plan is about 93 T4-hours on speeds scaled from the pilot's two: 57 for the
bulk, 23 for the wall, 6 for the 8 nm run, 2 for the stress runs, 2 for equilibration and 3 for
Stage 0.

## The measures

Every transport coefficient but the Green–Kubo viscosity is taken in its Einstein form, as the
slope of a mean-square displacement. Positions are unwrapped. Collective quantities are sampled
every 1 ps, and that series is kept for every replica.

- **Self-diffusion `D_i`:** a sixth of the slope of the species' mean-square displacement over
  lags from 20 to 200 ps, corrected for the box by Yeh and Hummer's term,
  `D = D_box + 2.837 k_B T/(6π η L)`. The viscosity in it is a published one, because the box
  correction read backwards cannot fix it to better than about 9 % on this budget: 0.855 mPa·s for
  TIP4P/2005 water, 0.97 for M at 1 mol/kg, 0.79 for OPC water, and for O at 1 mol/kg OPC's times
  the measured ratio of 1.098; at 0.1 mol/kg, the model's water value times 1.01. An error of 5 %
  in it moves an ion's `D` by about 1 % in the 3.2 nm box.
- **Onsager coefficients:** `L_ij = (1/(6 N_A² k_B T V)) d/dt ⟨ΔR_i(t) · ΔR_j(t)⟩`, with `R_i` the
  sum of the positions of species `i`'s ions relative to the solvent's centre of mass, over lags
  from 50 to 300 ps at 1 mol/kg and from 100 to 500 ps at 0.1 mol/kg. The ionic atmosphere relaxes
  over about 0.07 ns and 0.6 ns at the two, and a window of 5 to 50 ps, which the report gives
  beside these, overstates the conductivity by a few per cent. From the coefficients: the
  conductivity `κ = F² (L_++ + L_−− − 2 L_+−)`; the transport number
  `t_+ = (L_++ − L_+−)/(L_++ + L_−− − 2 L_+−)`; the salt coefficient on the thermodynamic force,
  `D_s = 2RT (L_++ L_−− − L_+−²)/(c (L_++ + L_−− − 2 L_+−))`; and the *friction share*
  `1 − 2 t_+ t_− κ RT/(F² c D_s)`, which is the quantity Spike 5b's law calls `ξ (m_+ + m_−)` and
  which v1's fits put at 0.125 at 0.1 M and 0.256 at 1 M. The conductivity does not depend on the
  frame; the friction share does, and in the barycentric frame v1's 0.256 would read 0.153.
- **Model M's charges.** The conductivity is scored with whole charges on the scaled-charge
  trajectories, which is the model's authors' own convention, and reported with the charges as
  simulated beside it. Only the conductivity depends on the choice: the Onsager coefficients, the
  transport number, `D_s` and the friction share do not.
- **Permittivity `ε_r`:** `1 + (⟨M²⟩ − ⟨M⟩²)/(3 ε_0 V k_B T)` from the water molecules' total
  dipole, sampled every 0.1 ps. It leaves out the cross term between the water's dipole and the
  ions' current, the kinetic decrement, which measured permittivities contain and which is about
  5 units at 1 M by the review's estimate.
- **Density:** from the equilibration at 1 bar.
- **Green–Kubo viscosity,** for its cost alone, on water in model M: the integral to a fixed
  10 ps of the autocorrelation of five components of the stress tensor, kinetic part included:
  the three off-diagonals, `(P_xx − P_yy)/2` and `(2P_zz − P_xx − P_yy)/(2√3)`. Its error is
  taken over blocks of 200 ps. `computeStressTensor` returns the molecular tensor unsymmetrised,
  so its off-diagonals vary more than the normal-stress differences do, and the two families are
  integrated apart.

**The targets, fixed here.** v1's corrections file `willems2020_nacl` is a fit to measured bulk
data. It is evaluated at each box's realised molarity; at round values it gives, at 298.15 K:

| | Water | 0.1 M | 1 M |
|---|---|---|---|
| Density, kg/m³ | 997.0 | 1001.0 | 1036.7 |
| Viscosity, mPa·s | 0.890 | 0.900 | 0.977 |
| Relative permittivity | 78.15 | 77.0 | 67.0 |
| Conductivity, S/m | — | 1.067 | 8.59 |
| Transport number of Na⁺ | — | 0.385 | 0.366 |
| `D` of Na⁺ and of Cl⁻, 10⁻⁹ m²/s | 1.334, 2.032 | 1.283, 1.948 | 1.230, 1.770 |

## Marks

A difference `d` from a target, with standard error `SE`, **holds** where `d ± 2 SE` lies inside
its band, **fails** where it lies wholly outside, and is **undecided** otherwise. A set-up mark,
G1 or G2, stops a model only where it fails; an undecided one is reported and the model goes on.

**G1, the set-up, on pure water, each model.** The review's values, which the session checks
against their sources before any run and reports where it cannot confirm one:

| | Density, kg/m³ | `D`, box-corrected, 10⁻⁹ m²/s | Permittivity |
|---|---|---|---|
| TIP4P/2005 | 997 | 2.30 | 57 |
| OPC | 997.5 | 2.38 | 78 |

The bands are 0.5 % for the density, and 6 % for `D` and for the permittivity, each pooled over
every water run of the model. For the stress runs, the viscosity from the three off-diagonals and
that from the two normal-stress differences agree within twice their joint standard error, and
their mean is within 15 % of 0.855 mPa·s; a failure there voids the viscosity's cost alone.

**G2, the set-up, on the salt, model M at 1 mol/kg.** Every pair term in the built system equals
the paper's table, because OpenMM applies the Lorentz–Berthelot rule to a pair left out and says
nothing. The bands are 0.3 % for the density, 0.003 nm for the first peak of the Na–O and of the
Cl–O distribution, from bins of 0.002 nm and a parabola through the peak, and 12 % for each
ion's `D`, because the sum of the two `D` implied by a second group's smaller boxes, near this
size, is 6 to 8 % above these values.
The review read these for Madrid-Transport, and the session checks each against its source before
any run:

| | Value |
|---|---|
| σ of Na–O, Cl–O, Na–Cl, nm | 0.238725, 0.407631, 0.258012 |
| ε of the same pairs, kJ/mol | 0.793388, 0.061983, 1.438894 |
| σ and ε of Na–Na and of Cl–Cl | 0.221737 nm and 1.472356 kJ/mol; 0.469906 nm and 0.076923 kJ/mol |
| Density at 1 mol/kg, kg/m³ | 1035.2 |
| First peaks, Na–O and Cl–O, nm | 0.212, 0.294 |
| `D` of Na⁺ and of Cl⁻ at 1 mol/kg, 10⁻⁹ m²/s | 1.31, 1.59 |

A model that fails G1 or G2 is set up wrongly: its later numbers are void and its verdicts read
*inconclusive*. Where both models are void, the verdict gives no cost class.

**The cost model.** For each property at each concentration, `SE` is its standard error over the
blocks, on a total length `T`, and the length that a target needs is `t* = T (SE/target)²`. A
hundred blocks fix `t*` to between 0.77 and 1.35 of its value at 95 %.

| Property | Target standard error |
|---|---|
| `D` of each ion | 3 % |
| Conductivity | 3 % |
| Transport number | 0.01 |
| Permittivity | 3 % |
| Friction share | 0.02, absolute |
| Green–Kubo viscosity of water | 5 % |

*The cost of a state point* is the T4-hours that bring `D`, the conductivity, the transport number
and the permittivity to their targets; *the friction's cost* and *the viscosity's cost* are the
same for those alone. Each is classed, for the worse of the models that passed their set-up:
**cheap** at 50 T4-hours or less, **rentable** up to 500, **cluster** above.

**The size of the dilute box.** The 8 nm run against the 5.1 nm replicas of model M, with the
conductivity taken over lags of 5 to 50 ps in both, because one run of 20 ns cannot fix it over
the longer window: the conductivity and each ion's corrected `D` agree within twice their joint
standard error, which is near 4 %, or the report says that the small box is biased and by how
much. Agreement shows no bias above about 8 %, and no more than that.

**The calibration, each model at each concentration, against the targets.**

| Property | Band |
|---|---|
| Density | 0.5 % |
| `D` of each ion | 10 % |
| Conductivity | 10 % at 1 mol/kg, 15 % at 0.1 mol/kg |
| Transport number | 0.04 at 1 mol/kg, 0.05 at 0.1 mol/kg |
| Permittivity, at 0.1 mol/kg alone | 10 % |

A model is *calibrated for transport* where its density, both diffusivities, its conductivity and
its transport number hold at both concentrations, and *calibrated* where the permittivity at
0.1 mol/kg holds too. It is *not calibrated* where a transport property or the density fails, and
*undecided* where none of those fails and one is undecided; the verdict names the property. The
permittivity at 0.1 mol/kg decides only between the two calibrated classes, and at 1 mol/kg it is
reported against its target and enters no class, because of the term it leaves out. Published
values of one model's conductivity differ by 11 % between two groups, so the band of 10 % is at
the edge of what the literature reproduces, and the report says so beside the result. The bands
at 0.1 mol/kg are wider because the planned length cannot decide narrower ones: with these, a
model that is exactly right holds each of the four with a chance of 82 to 93 %.

**Registered expectations, outside the verdict.** Model M misses the permittivity, because
TIP4P/2005's own is near 57. Model O misses the conductivity at 1 mol/kg, because unscaled ions
pair too strongly. Model M's `D` of Cl⁻ reads undecided and its transport number, which the
review estimates near 0.43, fails. The friction share at 1 mol/kg lies between 0.15 and 0.40 in
both models. A state point is *cheap*, and the friction at 0.1 mol/kg is *rentable*.

## The wall

A rigid slab of three layers of Lennard-Jones sites (σ = 0.34 nm, ε = 0.36 kJ/mol) on a square
lattice of 24 by 24 sites at 0.3165 nm, the layers 0.3 nm apart, periodic in its plane and across
the box, so that it presents two faces to one slit of 4 nm of water and needs no vacuum. The
charged sites sit in each face's outermost layer, on a regular grid: 18 sites as 3 by 6 and 24 as
4 by 6. A slab site meets water and ions under the Lorentz–Berthelot rule from each site's own σ
and ε. The slab's sites have no mass and do not move; no barostat acts, the centre-of-mass motion
is not removed, and the number of waters is set so that the density at mid-slit equals the model's
bulk density at that salt within 1 %.
The area, 7.6 nm square, makes the wall charge −0.05 C/m² with 18 whole charges on a face.
Every variant is model M, and holds the counter-ions that neutralise the box and 20 pairs of added
salt.

| Variant | Sites on a face | Charge of a site | Excess Na⁺ on a face |
|---|---|---|---|
| W1, the naive mixture | 18 | −1 e | 24, of +0.75 e |
| W2′, the same face charge in scaled sites | 24 | −0.75 e | 24 |
| W2, scaled throughout | 18 | −0.75 e | 18 |

- **What is arithmetic:** a wall of whole charges takes a third more scaled counter-ions than it
  has sites, whatever the dynamics, and W1 against W2 shows what that does to the layer.
- **What is measured:** W1 and W2′ carry the same face charge, the same ions and the same number
  of them, and differ in the strength and the number of the sites alone. The *compensated share*
  is the ionic charge within the first minimum of W2′'s Na⁺ density profile from a face, over the
  face's own charge; where that profile has no minimum within 0.6 nm, 0.5 nm serves. The
  *distortion* `d` is W1's share less W2′'s, over W2′'s.
- The wall **distorts** where `|d| − 2 SE` exceeds 0.15, **does not distort at this charge**
  where `|d| + 2 SE` is below 0.15, and is **undecided** otherwise. With a standard error near
  0.04, that decides a distortion below about 0.07 or above about 0.23.
- **Expectation:** W1 compensates more at contact than W2′, because a whole charge attracts a
  scaled ion more strongly than a scaled site does.

The wall is a generic one with point charges on a lattice. A protein's carboxylate spreads its
charge over atoms, so the result indicates the size of the effect and does not measure it for a
pore.

## The verdict

The report gives four statements, in this order, and what they mean for Wave 3.

1. **The executor:** Colab is, or is not, usable unattended (G0).
2. **The cost:** the class of a state point, of the friction and of the viscosity, at each
   concentration, with `t*` for each property, the result of the test of the dilute box, and the
   measured speeds of the four GPUs. Where one model is void, the class is the other's and the
   statement says so.
3. **The calibration:** each model as *calibrated*, *calibrated for transport*, *not calibrated*,
   *undecided* or *inconclusive*, with the properties that decide it.
4. **The wall:** *distorts*, *does not distort at this charge*, or *undecided*, with W2 beside
   it.

## Rules of the spike

- The analysis scripts, the force-field files and every published value are committed before the
  first production run. Stage 0 passes before any production run. Stage 0's two-minute timings
  apart, no salt system runs until G1 is evaluated and has not failed, and no other salt run of
  model M until the same holds for G2. Each estimate is computed once,
  by the committed analysis; a fit window or a lag range changed after a result is seen is a
  departure, and the report lists each with the number before and after.
- The session keeps a state file of its runtimes and of each replica's progress in its folder,
  with no secret in it, and commits it at every poll, so that a session that is restarted resumes
  the runs. Replicas checkpoint every nanosecond.
- Trajectories are not kept. The folder holds, for each replica, the collective series at 1 ps,
  the mean-square displacement curves on a fixed grid of lags, the dipole's and the stress's block
  statistics, the density and the profiles.
- The session changes nothing under `src/`, `tests/`, `data/`, `specification/` or `knowledge/`,
  and adds no dependency to the project; OpenMM is installed on the runtime alone.
- A choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.

## What the pilot leaves out

KCl; 2 M and every concentration between the two run here; mixtures and temperatures; Madrid-2019
in bulk, whose published values the report sets beside model M's; the viscosity of a salt
solution; a wall made of protein, and a wall under model O; and every transport property under
confinement. The cost model is what carries the pilot's result to them, and the report says how
far it can be trusted to.

## What the session hands back

The force-field files; the scripts that drive the runtimes, run the systems and analyse them;
`results/` as the rules describe; and `report.md`, which gives the OpenMM version, the runtimes
used and their T4-hours, Stage 0's, G1's and G2's output, the four statements, each expectation's
outcome, every departure, and what the result means for MD-2's Mode A, for the choice of engine
and force field, and for Spike 5b's friction. It commits on its own branch, opens no pull request,
and messages the parent session with the four statements and every departure from this brief.
The parent session has the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
