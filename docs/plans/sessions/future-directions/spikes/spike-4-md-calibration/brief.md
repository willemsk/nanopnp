# Spike 4 — bulk electrolyte MD on rented GPUs, its cost and its calibration: brief

**Status:** second draft, revised after an independent review of the first (Opus 5.6 at high
effort, 22 December 2026), and awaiting that reviewer's second pass and the author's approval. No
production run of the spike starts before the approval is recorded here. Planning only, not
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
| Watchdog | A runtime is left with no heartbeat, and another with an empty queue | Each releases itself, and the API lists neither afterwards |

Stage 0 also times two minutes of every system of the plan, model M's pair table included, and
the stress tensor's call at a sampling of every 10 fs. Where the plan recomputed from those speeds
exceeds 100 T4-hours, the session drops, in this order, the 8 nm run, variant W2 and the
Green–Kubo runs, and says so.

**Mark G0:** the four checks pass. Where one fails, the spike stops after Stage 0 with the verdict
*Colab not usable unattended*, and the report says what failed.

## The models and the protocol

- **M:** TIP4P/2005 water with the Madrid-Transport Na⁺ and Cl⁻, whose charges are scaled to
  ±0.75 e and whose ion–ion and ion–water Lennard-Jones terms are given pair by pair. The session
  writes the force-field file from the papers, in the spike's folder, with the source of each
  parameter. The overview names Madrid-2019, at ±0.85 e. Its bulk answer at 1 mol/kg is published
  and misses this brief's bands before any run: `D` of Cl⁻ about 18 % low and a viscosity 24 %
  above water's where the measured rise is 10 %. Madrid-Transport is the same water and the same
  file with a few numbers changed, built for transport. **The author rules at the approval**
  whether M is Madrid-Transport, as written here, or Madrid-2019.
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
  scatter of the five replicas' means is reported beside it.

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
bias of its size. The plan is about 90 T4-hours on speeds scaled from the pilot's two: 56 for the
bulk, 22 for the wall, 6 for the 8 nm run, 2 for the stress runs, and 4 for equilibration and
Stage 0.

## The measures

Every transport coefficient but the Green–Kubo viscosity is taken in its Einstein form, as the
slope of a mean-square displacement. Positions are unwrapped. Collective quantities are sampled
every 1 ps, and that series is kept for every replica.

- **Self-diffusion `D_i`:** a sixth of the slope of the species' mean-square displacement over
  lags from 20 to 200 ps, corrected for the box by Yeh and Hummer's term,
  `D = D_box + 2.837 k_B T/(6π η L)`. The viscosity in it is a published one, because the box
  correction read backwards cannot fix it to better than about 9 % on this budget: 0.855 mPa·s for
  TIP4P/2005 water, the model's own published value for M at 1 mol/kg, 0.79 for OPC water, and for
  O at 1 mol/kg OPC's times the measured ratio of 1.098. An error of 5 % in it moves an ion's `D`
  by about 1 % in the 3.2 nm box.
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
- **Model M's charges.** The conductivity and every coefficient that carries a charge are scored
  with whole charges on the scaled-charge trajectories, as the model's authors argue, and reported
  with the charges as simulated beside it.
- **Permittivity `ε_r`:** `1 + (⟨M²⟩ − ⟨M⟩²)/(3 ε_0 V k_B T)` from the water molecules' total
  dipole, sampled every 0.1 ps. It leaves out the cross term between the water's dipole and the
  ions' current, the kinetic decrement, which measured permittivities contain and which is about
  5 units at 1 M by the review's estimate.
- **Density:** from the equilibration at 1 bar.
- **Green–Kubo viscosity,** for its cost alone: the integral of the autocorrelation of the five
  independent shear components of the stress tensor, kinetic part included, on water in model M.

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
its band, **fails** where it lies outside, and is **undecided** otherwise.

**G1, the set-up, on pure water, each model.** The review's values, which the session checks
against their sources before any run and reports where it cannot confirm one:

| | Density, kg/m³ | `D`, box-corrected, 10⁻⁹ m²/s | Permittivity |
|---|---|---|---|
| TIP4P/2005 | 997 | 2.30 | 57 |
| OPC | 997.5 | 2.38 | 78 |

The density holds within 0.5 %, and `D` and the permittivity, pooled over every water run of the
model, within 6 %. For the stress runs, the variance of `P_xy` equals that of `(P_xx − P_yy)/2`
within 10 %.

**G2, the set-up, on the salt, model M at 1 mol/kg.** Every pair term in the built system equals
the paper's table, because OpenMM applies the Lorentz–Berthelot rule to a pair left out and says
nothing. The density holds within 0.3 %, the first peaks of the Na–O and Cl–O distributions within
0.003 nm, and `D` of each ion within 8 %, each against the model's paper, whose values are
committed with their source before any run.

A model that fails G1 or G2 is set up wrongly: its later numbers are void and its verdicts read
*inconclusive*.

**The cost model.** For each property at each concentration, `SE` is its standard error over the
blocks, on a total length `T`, and the length that a target needs is `t* = T (SE/target)²`. A
hundred blocks fix `t*` to between 0.7 and 1.5 of its value at 95 %.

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

**The size of the dilute box.** The 8 nm run against the 5.1 nm replicas of model M: the
conductivity and each ion's corrected `D` agree within twice their joint standard error, or the
report says that the small box is biased and by how much.

**The calibration, each model at each concentration, against the targets.**

| Property | Band |
|---|---|
| Density | 0.5 % |
| `D` of each ion | 10 % |
| Conductivity | 10 % |
| Transport number | 0.03 |
| Permittivity, at 0.1 mol/kg alone | 10 % |

A model is *calibrated for transport* where its density, both diffusivities, its conductivity and
its transport number hold at both concentrations, and *calibrated* where the permittivity at
0.1 mol/kg holds too. It is *not calibrated* where one of them fails, and the verdict names it; it
is *undecided* where none fails and one is undecided, and the verdict names that. The permittivity
at 1 mol/kg is reported against its target and enters no class, because of the term it leaves
out. Published values of one model's conductivity differ by 11 % between two groups, so the band
of 10 % is at the edge of what the literature reproduces, and the report says so beside the
result.

**Registered expectations, outside the verdict.** Model M misses the permittivity, because
TIP4P/2005's own is near 57. Model O misses the conductivity at 1 mol/kg, because unscaled ions
pair too strongly. The friction share at 1 mol/kg lies between 0.15 and 0.40 in both models. A
state point is *cheap*, and the friction at 0.1 mol/kg is *rentable*.

## The wall

A rigid slab of three layers of Lennard-Jones sites (σ = 0.34 nm, ε = 0.36 kJ/mol) on a square
lattice of 0.3 nm, the layers 0.3 nm apart, periodic in its plane and across the box, so that it
presents two faces to one slit of 4 nm of water and needs no vacuum. The charged sites sit in each
face's outermost layer, spread as evenly as the lattice allows. The slab's sites have no mass and
do not move; no barostat acts, the centre-of-mass motion is not removed, and the number of waters
is set so that the density at mid-slit equals the model's bulk density at that salt within 1 %.
The area, about 7.6 nm square, makes the wall charge −0.05 C/m² with 18 whole charges on a face.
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
  face's own charge. The *distortion* is W1's share less W2′'s, over W2′'s.
- The wall **distorts** where the distortion holds outside 0.15, **does not distort at this
  charge** where it holds inside, and is **undecided** otherwise, by the rule of two standard
  errors above.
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
  first production run. Stage 0 passes before any production run; G1 passes before any salt
  system is run, and G2 before any other run of model M with salt. Each estimate is computed once,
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
