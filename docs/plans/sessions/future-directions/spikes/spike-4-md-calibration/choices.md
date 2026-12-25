# Spike 4 — choices the brief leaves open

**Status:** record of the executing session, written before the first production run. The
[brief](brief.md) governs; this file lists what it leaves to the session, with the reason for each.
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## The models

- **The published values** and their sources are in `scripts/values.py` and in the header of
  `forcefields/madrid-transport-tip4p2005.xml`. All of model M's values are confirmed at their
  source. Three of the brief's values for G1 and for the box correction are not:
  - The `D` of OPC water, 2.38 × 10⁻⁹ m²/s. The model's paper (arXiv 1408.1679, Table 3) gives 2.3
    from its own box, with no correction for the box. The brief's value is used.
  - The viscosity of OPC water, 0.79 mPa·s. The abstract of Ando (2023) gives 10 % below the
    measured value at 298 K, which is 0.80. The full text was not reachable. The brief's value is
    used.
  - The permittivity of TIP4P/2005 water, 57. No source read here prints it. The Kirkwood factor
    of 3.2 in arXiv 2506.00153 gives 58.6, inside the band. The brief's value is used.
- **Model M's pair table runs in a fast form.** The file states all six pairs. OpenMM would turn it
  into a table over every pair of particles. The session instead gives each ion the sigma and
  epsilon with which the Lorentz–Berthelot rule returns the file's ion–water term exactly, and puts
  a second table over the ion–ion and ion–wall pairs alone. The Hamiltonian is the same. The job
  `check` reads all six pairs back from both forms, and compares the energy and the forces of the
  two on the box at 1 mol/kg (`results/jobs/check.check.json`).
- **Particle-mesh Ewald** runs at OpenMM's default error tolerance of 5 × 10⁻⁴. The Lennard-Jones
  terms are cut at 1.0 nm without a switch.

## The runs

- **Start.** Waters and ions start on random sites of a lattice, are relaxed by 500 steps of
  minimisation and equilibrate under a Langevin thermostat at 1 ps⁻¹ and OpenMM's Monte Carlo
  barostat. The end of the equilibration is scaled molecule by molecule to the mean volume.
- **Settling.** Each replica draws its velocities and runs 200 ps under the production thermostat
  before its first sample.
- **Momentum.** The bulk boxes remove the centre-of-mass motion at every step, because the rounding
  of the mesh forces makes it drift. The wall's box does not, as the brief says.
- **Two jobs share a GPU** under NVIDIA's MPS, because Stage 0 found that a pair at 1 mol/kg turns
  out 39 % more nanoseconds than one job alone, a pair at 0.1 mol/kg 15 % and a pair of walls 11 %.
  The costs are counted at those paired speeds, fixed before production in `results/speeds.json`.
- **Jobs.** A replica at either concentration runs as two jobs of 20 ns and the 8 nm run as two of
  10 ns, so that no job reaches four hours. A job hands its checkpoint to the next.
- **Waters followed.** The self-diffusion of the water is taken over every water, and over 2,000 of
  them in the two boxes that hold more.

## The analysis

- **Fits.** A slope is a least-squares line with an intercept over a fixed grid of lags: 1 to 10 ps
  by 1, to 50 ps by 5 and to 500 ps by 10. Every time origin inside a block of 2 ns is used, and no
  pair of times spans two blocks.
- **Peaks.** The parabola goes through seven bins around the highest.
- **Green–Kubo.** The mean compared with 0.855 mPa·s is that of the two families' values. The error
  that sets the cost is that of the average over the five components.
- **The wall's first minimum** is taken on the profile smoothed over five bins of 0.01 nm. The peak
  is the first bin that none within 0.03 nm exceeds and that passes the mean beyond 1.2 nm, and the
  minimum the first bin after it that none within 0.03 nm undercuts. Distances count from the plane
  of the charged layer.

## The wall

- **The slit** is 4.33 nm between the two charged layers: 4 nm of water, and 0.33 nm for the sites'
  own size, which is the sigma of a site with the water's oxygen.
- **The number of waters** is set on W2′, by runs of 350 ps until the mass density of the middle
  2 nm is within 0.3 % of model M's at the molality found there, interpolated between this spike's
  own boxes. W1 takes the same number, so that the two differ in their sites alone, and W2 takes it
  too where its own density allows. The density is measured again over the last nanosecond of each
  variant's equilibration of 2 ns.

## The watchdog and the budget

- **The release** is `google.colab.runtime.unassign()`, the function that Colab's own library offers
  a notebook for this. It posts to the runtime's management service and works from a plain process.
- **At the end of a queue** the runtime waits for the session to confirm that it has copied the
  results, for 30 minutes at most, and then releases itself. Without that wait the release would
  destroy the last results.
- **The G4** has no weight in the brief. It is counted as the A100.
- **Compute units an hour**, which Google does not publish. The T4 is counted at 1.2, the brief's
  figure; users measured 1.07 in July, 1.15 in the autumn and 1.19 in March 2026. The L4 is counted
  at **2.73**, which is Colab's own estimate on the author's page on 23 December 2026 at 09:12 UTC,
  with the first production runtime up for 2.34 hours. The balances that the author read agree with
  it: between two exact readings, at 09:12 and 13:21 UTC, 11.68 units went in 4.15 hours, which is
  2.81 an hour. From the reading before the start, which was to a whole unit, it is 2.5 to 2.7 an
  hour over 6.5 hours. Until then the session counted 1.94,
  which a user reported on 2 November 2026 in issue 6194 of `googlecolab/colabtools`. The A100 is
  counted at 7 and the G4 at 11.2, from the same tracker.
- **What the plan costs at that rate.** The 48.1 hours that it needed on the L4 before production
  cost 131.4 units, and 138 with what was spent before them. That is above the first budget of
  132 units and within the 240 of ruling 4, which fit any rate up to 4.85.
