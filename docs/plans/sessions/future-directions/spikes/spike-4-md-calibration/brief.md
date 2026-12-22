# Spike 4 — bulk electrolyte MD on rented GPUs, its cost and its calibration: brief

**Status:** first draft, awaiting an independent review and the author's approval. No production
run of the spike starts before the approval is recorded here. Planning only, not normative
requirements: `SPECIFICATION.md` always governs.

This is Spike 4 of [00-overview.md](../../00-overview.md), the calibration of MD-2 in
[multiscale-bd-md-qc.md](../../multiscale-bd-md-qc.md), which gates Wave 3 of
[01-project-replan-input.md](../../01-project-replan-input.md). The overview asks for the box and
trajectory lengths that converge the viscosity, the permittivity and the cation–anion Onsager
coefficient of NaCl and KCl from 0.1 to 2 M on two families of water and ion models, and for the
distortion that scaled-charge ions suffer at a wall of unscaled charges. This brief runs a pilot of
that, sized to one month of the author's Colab allowance: NaCl at 0.1 M and 1 M, two models, and
one generic charged wall. What the pilot leaves out is listed at the end.

## The question

1. Can a cloud session run molecular dynamics unattended on Colab's GPUs, through Google's hosted
   Colab API, for runs of hours?
2. How long a trajectory, in how large a box, does each bulk property need for a stated standard
   error, at the dilute end where ions are few and at 1 M? The answer is a cost model for MD-2's
   Mode A, in GPU-hours a state point.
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
22 December 2026 established what follows, and the session verifies none of it at the author's
cost beyond Stage 0.

- A T4 runtime was created in seconds, and OpenMM 8.6.1 with CUDA installed in under a minute. On
  the T4, four-site water with NaCl at a 2 fs step ran at 345 ns/day in a 4.5 nm box (11,518
  particles) and at 83 ns/day in an 8 nm box (66,936 particles).
- One `execute_code` call is cut off after 600 s while its code keeps running, and the same
  `session` and `executionId` reattach to it. A runtime's proxy token lasts about an hour. A file
  moves in requests of under 50 MB. An access token lasts an hour and is renewed from the
  credential.
- OpenMM exposes no pressure tensor, so the Green–Kubo viscosity is not available in it. OpenMM
  ships OPC with ions and neither TIP4P/2005 nor Madrid-2019.

**Rules for the author's account.**

- The session creates runtimes named `nanopnp-s4-` and a suffix, at most two at a time, and deletes
  each as soon as its work is copied out, and all of them at any stop. It touches no runtime it did
  not create, and no project, API, role or other Google service.
- No credential, access token or proxy token is printed, committed or sent anywhere but to Google.
- **The GPU** is the T4 at the standard shape. Where the T4 cannot be had for 30 minutes, the L4
  serves, and the report says which runs took it. The speeds of the L4, the G4 and the A100 on the
  8 nm box are measured for two minutes each and reported, for the cost model alone.
- **Budget: 100 GPU-hours** in total, counted for each runtime from its creation to its deletion
  and logged in `results/gpu-hours.csv` at every poll. The API reports no balance of compute
  units. At the community-measured rate of about 1.2 units an hour for the T4, 100 hours is about
  120 units, and the author confirms at the approval that the allowance covers it. At 100 hours
  the session stops, deletes its runtimes and reports what it has.

## Stage 0 — the plumbing, before any production run

| Check | What it does | Passes when |
|---|---|---|
| Survival | One 2-hour run of model M's 1 M box, started by one call and polled at most every 15 minutes, with the session idle between polls | The run ends with no restart. Where the runtime is reclaimed, the other way of holding it (the run inside the kernel's own execution, or detached from it) is tried once |
| Restart | A run is stopped at a checkpoint and resumed on a fresh runtime | The resumed run starts from the checkpoint's positions, velocities and box, bit for bit |
| Retrieval | A run's result files are copied to the session's container | Their checksums agree |

**Mark G0:** the three pass. Where one fails, the spike stops after Stage 0 with the verdict
*Colab not usable unattended*, and the report says what failed.

## The models and the protocol

- **M:** TIP4P/2005 water with Madrid-2019's Na⁺ and Cl⁻, whose charges are scaled to ±0.85 e and
  whose ion–ion and ion–water Lennard-Jones terms are given pair by pair. The session writes the
  force-field file from the two papers, in the spike's folder, with the source of each parameter.
- **O:** OPC water with the unscaled Na⁺ and Cl⁻ that OpenMM's `amber14/opc.xml` ships. The report
  names that ion set.
- **The protocol**, the same for both: OpenMM on the CUDA platform at mixed precision; particle-mesh
  Ewald with a 1.0 nm cut-off and the long-range dispersion correction; rigid water; a 2 fs step;
  298.15 K. Each system is equilibrated at 1 bar for 2 ns, and its production runs at the mean
  volume of the second nanosecond, under a Nosé–Hoover chain thermostat. A Langevin thermostat
  with a friction of 1 ps⁻¹ or more is not used in production, because it damps the momentum that
  every transport property here depends on.
- **Replicas.** A state is run as five replicas from different velocity seeds, and every standard
  error is the standard error of the mean over the five.

## The systems

| System | Box edge | Contents | Production, each model |
|---|---|---|---|
| Water | 2.5, 3.5 and 5.0 nm | Pure water | 3 × 5 ns at each edge |
| 1 M, main | 4.5 nm | About 53 ion pairs | 5 × 20 ns |
| 1 M, small and large | 3.2 and 6.4 nm | About 19 and 152 pairs | 5 × 4 ns at each |
| 0.1 M, main | 8.0 nm | About 30 ion pairs | 5 × 12 ns |
| Wall | 7.4 nm square, 4 nm of water | See *The wall* | 3 × 10 ns for each of three variants |

The plan is about 72 GPU-hours on the pilot's speeds: 62 for the bulk of both models, 8 for the
wall and 2 for Stage 0. The rest of the budget is for restarts.

## The measures

Every transport coefficient is taken in its Einstein form, as the slope of a mean-square
displacement, which is the time integral of the Green–Kubo form and needs no fast sampling.
Positions are unwrapped. Collective quantities are sampled every 1 ps.

- **Self-diffusion `D_i`:** a sixth of the slope of the species' mean-square displacement over
  lags from 20 to 200 ps, corrected for the box by Yeh and Hummer's term,
  `D = D_box + 2.837 k_B T/(6π η L)`, with `η` the same model's.
- **Viscosity `η`:** from the same correction read backwards. Water's `D_box` at the three edges
  of a concentration is fitted against `1/L`, and `η = 2.837 k_B T/(6π |slope|)`. It is measured
  for pure water and at 1 M. At 0.1 M it differs from water's by 1 %, which this route does not
  resolve, and water's value is used there.
- **Onsager coefficients:** `L_ij = (1/(6 k_B T V)) d/dt ⟨ΔR_i(t) · ΔR_j(t)⟩` over lags from 5 to
  50 ps, with `R_i` the sum of the positions of species `i`'s ions relative to the solvent's centre
  of mass. From them: the conductivity `κ = F² (L_++ + L_−− − 2 L_+−)`; the transport number
  `t_+ = (L_++ − L_+−)/(L_++ + L_−− − 2 L_+−)`; the salt coefficient on the thermodynamic force,
  `D_s = 2RT (L_++ L_−− − L_+−²)/(c (L_++ + L_−− − 2 L_+−))`; and the *friction share*
  `1 − 2 t_+ t_− κ RT/(F² c D_s)`, which is the quantity Spike 5b's law calls `ξ (m_+ + m_−)` and
  which v1's fits put at 0.13 at 0.1 M and 0.26 at 1 M.
- **For model M** the conductivity is reported twice: with the charges as simulated, and with
  whole charges on the same trajectories, which is `1/0.85²` of it. The literature is divided on
  which to compare with experiment, and the calibration is given for each.
- **Permittivity `ε_r`:** `1 + (⟨M²⟩ − ⟨M⟩²)/(3 ε_0 V k_B T)` from the water molecules' total
  dipole, sampled every 0.1 ps.
- **Density:** from the equilibration at 1 bar.

**The targets, fixed here.** v1's corrections file `willems2020_nacl` is a fit to measured bulk
data, and it gives at 298.15 K:

| | Water | 0.1 M | 1 M |
|---|---|---|---|
| Density, kg/m³ | 997.0 | 1001.0 | 1036.7 |
| Viscosity, mPa·s | 0.890 | 0.900 | 0.977 |
| Relative permittivity | 78.15 | 77.0 | 67.0 |
| Conductivity, S/m | — | 1.067 | 8.59 |
| Transport number of Na⁺ | — | 0.385 | 0.366 |
| `D` of Na⁺ and of Cl⁻, 10⁻⁹ m²/s | 1.334, 2.032 | 1.283, 1.948 | 1.230, 1.770 |

Each water model's own published density, self-diffusion, viscosity and permittivity at 298 K are
taken from its paper and committed, with their sources, before any production run.

## Marks

**G1, the set-up, on pure water, each model.** The density within 0.5 %, the self-diffusion within
5 %, the viscosity within 10 % and the permittivity within 5 % of the model's own published
values. A model that fails G1 is set up wrongly: its later numbers are void and its verdicts read
*inconclusive*.

**The cost model.** For each property at each concentration, `SE` is its standard error over the
five replicas of the main box, of total length `T`, and the length that a target needs is
`t* = T (SE/target)²`, because a standard error falls as the inverse square root of the length.
Five replicas fix `SE` to about a third, so `t*` is good to a factor of two, and the report gives
it so.

| Property | Target standard error |
|---|---|
| `D` of each ion | 3 % |
| Conductivity | 5 % |
| Permittivity | 3 % |
| Viscosity, at 1 M | 10 %, propagated from the fit against `1/L` |
| Friction share | 0.05, absolute |

*The cost of a state point* is the GPU-hours on the T4 that bring every property but the friction
share to its target, the small and large boxes included; *the friction's cost* is the same for
the friction share alone. Each is classed for the worse of the two models: **cheap** at 50
GPU-hours or less, **rentable** up to 500, **cluster** above.

**The calibration, each model at each concentration, against the targets above.** A property is
judged only where its standard error is at most a third of its band, and reads *undecided*
otherwise.

| Property | Band |
|---|---|
| Density | 0.5 % |
| `D` of each ion | 10 % |
| Conductivity | 10 % |
| Viscosity at 1 M over water's | 5 % of the ratio, which is 1.098 |
| Permittivity | 10 % |
| Transport number | 0.03 |

A model is *calibrated for transport* where its density, both diffusivities, its conductivity and
its viscosity ratio hold at both concentrations, and *calibrated* where the permittivity holds
too.

**Registered expectations, outside the verdict.** Model M misses the permittivity, because
TIP4P/2005's own is near 58. Model O misses the conductivity at 1 M, because unscaled ions pair
too strongly. The friction share at 1 M lies between 0.15 and 0.40 in both models.

## The wall

A rigid slab of three layers of Lennard-Jones sites, periodic in its plane and across the box, so
that it presents two faces to one slit of 4 nm of water and no vacuum is needed. Each face carries
17 charged sites spread evenly, over an area that makes the wall charge −0.05 C/m² at whole
charges, about 7.4 nm square. The slit holds the counter-ions that neutralise the box and 20 pairs
of added salt.

| Variant | Model | Charge of a wall site | Excess Na⁺ on a face |
|---|---|---|---|
| W1, the naive mixture | M | −1 e | 20, of +0.85 e |
| W2, scaled throughout | M | −0.85 e | 17 |
| W3, unscaled throughout | O | −1 e | 17 |

- **Contact adsorption:** the Na⁺ ions on a face that lie nearer than the first minimum of the
  Na⁺ density profile, taken from W2 and used for all three, per wall site.
- **Compensation at 1 nm:** the ionic charge within 1 nm of a face over the face's own charge,
  each in the charges as simulated.
- **The distortion** is W1 against W2: the relative difference of the contact adsorption, and the
  difference of the compensation. The wall *distorts* where the first exceeds 0.15 or the second
  0.10 in size; it *does not distort at this charge* where both are below half of those; it is
  *undecided* between, or where a standard error over the three replicas exceeds a third of a
  threshold.
- **Expectation:** W1 adsorbs more at contact than W2, because an unscaled site attracts a scaled
  ion more strongly than a scaled one does.

The wall is a generic one with point charges on a lattice. A protein's carboxylate spreads its
charge over atoms, so the result indicates the size of the effect and does not measure it for a
pore.

## The verdict

The report gives four statements, in this order, and what they mean for Wave 3.

1. **The executor:** Colab is, or is not, usable unattended (G0).
2. **The cost:** the class of a state point and of the friction, at 0.1 M and at 1 M, with `t*`
   for each property, the box each needs, and the measured speeds of the four GPUs. It says
   whether the viscosity's route through the box correction met its target at a cost in the class
   of the rest, or whether Mode A needs an engine with a pressure tensor.
3. **The calibration:** each model as *calibrated*, *calibrated for transport*, *not calibrated*
   with the properties that fail, or *inconclusive*; model M under each convention for its
   conductivity.
4. **The wall:** *distorts*, *does not distort at this charge*, or *undecided*, with W3 beside
   it.

## Rules of the spike

- The analysis scripts, the force-field files and every published target are committed before the
  first production run. Stage 0 and G1 pass, and their output is committed, before any salt
  system is run. Each estimate is computed once, by the committed analysis; a fit window or a lag
  range changed after a result is seen is a departure, and the report lists each with the number
  before and after.
- The session keeps a state file of its runtimes and of each replica's progress in its folder,
  with no secret in it, and commits it at every poll, so that a session that is restarted resumes
  the runs. Replicas checkpoint every nanosecond.
- Trajectories are not kept. The folder holds, for each replica, the mean-square and
  cross-displacement curves on a fixed grid of lags, the dipole's block statistics, the density
  and the profiles; and for one replica of model M at 1 M the reduced series itself, under 5 MB,
  so that the check can run the analysis again.
- The session changes nothing under `src/`, `tests/`, `data/`, `specification/` or `knowledge/`,
  and adds no dependency to the project; OpenMM is installed on the runtime alone.
- A choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.

## What the pilot leaves out

KCl; 2 M and every concentration between the two run here; mixtures and temperatures; the
Green–Kubo viscosity from a pressure tensor; a wall made of protein; and every transport property
under confinement. The cost model is what carries the pilot's result to them, and the report says
how far it can be trusted to.

## What the session hands back

The force-field files; the scripts that drive the runtimes, run the systems and analyse them;
`results/` as the rules describe; and `report.md`, which gives the OpenMM version, the runtimes
used and their GPU-hours, Stage 0's and G1's output, the four statements, each expectation's
outcome, every departure, and what the result means for MD-2's Mode A, for the choice of engine
and force field, and for Spike 5b's friction. It commits on its own branch, opens no pull request,
and messages the parent session with the four statements and every departure from this brief.
The parent session has the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
