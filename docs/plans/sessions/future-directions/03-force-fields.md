# Force fields for the ions and for a protein's charged groups

**Status:** reading study, second version, 27 December 2026. The author asked for it on 26 December
2026 (answers A8 and A13 of [02-after-the-spikes.md](02-after-the-spikes.md)). The first version rested
on the papers at hand, and the author has since supplied the six that were missing. It reports what
published force fields reach for NaCl and KCl, and what a calibration of the ions and of a protein's
charged groups together would need. The author chose on 27 December 2026 to go on to a calibration of
the binding, as the spike `fd-11` (A15). Planning only, not normative requirements: `SPECIFICATION.md`
always governs.

All statements come from full texts, with the page of the PDF or the section, table or figure. Most of
the deviations in per cent are this note's arithmetic.

---

## In brief

- **No published force field read here gives the diffusion of both ions, the conductivity and the
  transport number of NaCl together.** Madrid-Transport comes nearest and misses the transport number
  (0.43 against 0.37). Polarisable and machine-learned models have not shown better.
- **In a protein pore the force fields also disagree on what happens inside.** Three standard ones
  differ by a factor of 2.4 to 3.3 on the conductance of MspA and CytK. More than half of that comes from
  their bulk. A factor of 1.2 to 1.7 is left after each is divided by its own bulk conductivity, and this
  is the part that concerns nanopnp, which takes the bulk from measurement.
- **A good bulk does not make a good pore.** A polarisable model with the right conductivity in 1 M KCl
  gives about a third of the measured conductance of the porin OmpC, and the wrong selectivity. Its
  authors put this down mainly to K⁺ that sticks to the carboxylate groups.
- **Scaled charges need care in three places.** The ions and the charged groups have to be scaled
  together. The force of an applied field has to be corrected, or every current comes out low by the
  factor itself. And a density profile near a wall cannot be compared with ePNP-NS directly, because the
  scaled model screens too much. Along a strongly charged wall the scaled model had twice the flow of
  the whole one in the one comparison read.
- **No published set joins a good water, good ions and matching protein charges.** That is the gap that
  a calibration would fill.
- **Recommended: no calibration, and three short runs**, of about 90 compute units together. They test
  the viscosity method, the charge of a carboxylate group against measured osmotic coefficients, and
  what the charges do to the current and the flow along a protein-like wall. The author chose to have the
  calibration follow them, in one spike.

## What nanopnp needs a force field for

The project already has measured diffusivities, conductivities, transport numbers and viscosities
of NaCl and KCl, and the author has ruled that measurements are used wherever they exist (A5).
Molecular dynamics therefore has two uses left.

- **A salt or buffer without measured data (Mode A).** The force field then has to predict bulk
  transport, and its error on NaCl shows what to expect.
- **The first nanometre at a protein's surface (Mode B).** `PHY-10` and `PHY-11` need the mobility
  of the ions and the viscosity near the wall, relative to the bulk. No measurement gives them.

For the second use, an error that multiplies a diffusivity by the same factor near the wall and in
the bulk cancels in the ratio. The number of ions that sit at a charged side chain does not cancel.
Spike 4 found a third more of them when the ions' charges are scaled and the wall's are not. The
binding of ions to charged groups therefore matters more to the program than the last 10% of the bulk
transport.

## What published models reach for NaCl

At 1 mol/kg and 25 °C, as deviations from measurement. The measured values are those of Spike 4:
1.23 and 1.77 × 10⁻⁹ m²/s for the self-diffusion of Na⁺ and Cl⁻, 8.41 S/m, and a transport number of
0.366; the viscosity is 0.97 mPa s. The percentages are this note's arithmetic from the printed
numbers, and a dash means that the source does not report the quantity.

| Model (water; charge of the ions) | Na⁺ diffusion | Cl⁻ diffusion | Conductivity, with the correlations between ions | Transport number of Na⁺ | Viscosity | Source |
|---|---|---|---|---|---|---|
| Madrid-Transport (TIP4P/2005; 0.75) | +7% | −10% | −3% | 0.432, too high | – | Spike 4 |
| Madrid-Transport, its authors | +6% | −10% | −7 to +3% | – | 0% | Blazquez 2023a, Tables IV, VI, VII; 2023b, Table 1 |
| Madrid-2019 (TIP4P/2005; 0.85) | −10% | −18 to −22% | −22% | – | +8% | the same, and 2023b, Table S1 |
| Joung–Cheatham (SPC/E; 1) | −13% | −22% | −28% | – | – | 2023b, Table S1 |
| Smith–Dang (SPC/E; 1) | +3% | −16% | −15% | – | – | 2023b, Table S1 |
| Joung–Cheatham (TIP4P/2005; 1) | −35% | −36% | – | – | +18% | 2023a, Tables IV, VI, VII |
| Unscaled ions in OPC water | −26% | −21% | −32% | 0.332, undecided | – | Spike 4 |

The other works use other concentrations or temperatures.

| Work | What was fitted | What it reaches |
|---|---|---|
| Wheeler and Newman (2004, parts 1 and 2), SPC/E, whole charges | Density and the cation's transport number at 1 mol/kg | They do not report how well the transport number was met. The conductivity of NaCl is 9% low at 1 mol/kg and 43% low at 4, that of KCl 15% and 27% (read from Fig. 5, p. 7). They blame a too strong association of the ions (part 2, p. 5) |
| Reiser *et al.* (2014), SPC/E, whole charges | The ions' self-diffusion, by one energy shared by all ions | Na⁺ stays about 20% slow, because the energy hardly changes its diffusion (p. 9). K⁺ and Cl⁻ are within 10%, without a correction for the size of the box. The conductivity of NaCl is within 10% |
| Su *et al.* (2025), the same ions | Nothing further | The diffusion of the salt is good below 3 mol/L NaCl and 2 mol/L KCl, because a friction that is too strong and a thermodynamic factor that is too high cancel (pp. 11 to 13) |
| Loche *et al.* (2021), SPC/E, whole charges | Solvation free energy and activity | The conductivity agrees up to 2 mol/kg, but it is computed without the correlations between ions (Eq. 7, p. 3), which would lower it |
| Gullbrekken *et al.* (2023), SPC/E, whole charges | Nothing. The ions come from a fit to the solution's structure | The transport number agrees with measurement (0.37 to 0.35). The conductivity falls to half the measured value at 4 mol/L (read from Fig. 1, p. 4) |
| Mamatkulov and Schwierz (2018), TIP3P | Solvation free energy and activity | At infinite dilution Na⁺ is 28% and K⁺ 24% slow, after rescaling for the water's viscosity (Table V, p. 7) |
| Fan *et al.* (2025), scaled water of its own; 0.81 | Structure, density and viscosity | The viscosity is within about 4% for NaCl and 7% for KCl. No diffusion of the ions and no conductivity. NaCl dissolves to about 1 mol/kg only (pp. 10 and 11) |

For KCl, Madrid-Transport gives the conductivity within 5% at 2 and 4 mol/kg and a viscosity 10% too
high at 4 (Blazquez 2023a, Table VI of the supplement; 2023b, Table 2). No work read gives its ions'
diffusion or a transport number in KCl, so no force field is tested on all three for that salt.

**What the numbers have in common.**

- **No model read has the two diffusivities, the conductivity and the transport number right
  together.** Madrid-Transport is the best on diffusion, conductivity and viscosity, and it is the one
  whose transport number fails. The models with whole charges that meet the transport number have
  a conductivity that is far too low.
- **The scaled charge is what repairs the speed.** From a charge of 1 to 0.75 in the same water, Na⁺
  goes from 35% slow to 6% fast at 1 mol/kg (Blazquez 2023a, Table VI). Fitting the Lennard-Jones
  parameters alone at whole charge did not get there in either of the two attempts (Wheeler and
  Newman, Reiser *et al.*).
- **What is left is a matter of the two ions' shares.** Madrid-Transport needs Na⁺ slower by about 7%
  and Cl⁻ faster by about 10%, with their sum kept. Its authors fixed the Lennard-Jones parameters by
  the density and chose the charge by the viscosity and the diffusion (2023a, pp. 9 and 17 to 20).
  No work read has fitted those parameters to the ions' separate mobilities.
- **The price of a charge of 0.75** is the structure, the surface tension and the change of the
  permittivity with salt, which all get worse (2023a, pp. 13, 28 and 36). The permittivity of
  TIP4P/2005 itself is 25% low (Spike 4). ePNP-NS takes that quantity from measurement.

### Polarisable models

- The Drude ions were fitted to the binding of one water molecule and to hydration energies (Yu *et
  al.*, 2010, [doi:10.1021/ct900576a](https://doi.org/10.1021/ct900576a)). At infinite dilution Na⁺ is
  19% and K⁺ 11% too fast and Cl⁻ 10% too slow (Table 2), the same fault as Madrid-Transport's.
- At 1 and 2.45 mol/L they give a transport number of about 0.49, too high, and a conductivity that
  falls short as that of whole charges does (Gullbrekken *et al.*, Fig. 1).
- Nan and MacKerell (2024a, [doi:10.1021/acs.jctc.3c01380](https://doi.org/10.1021/acs.jctc.3c01380))
  leave NaCl in water as it was. Its diffusion at about 0.1 mol/kg is about 26% low, and its
  conductivity is 16% low at 0.9 mol/L and 37% low at 3.4 mol/L (read from Fig. 8 and Fig. S15). They
  name a fit to the osmotic pressure and the conductivity together as future work.
- They report about 50 ns a day on one GPU for a box of 2 mol/L sodium acetate (Table S6). A
  polarisable model usually costs 5 to 10 times a non-polarisable one (Panagiotopoulos and Yue, 2023,
  [doi:10.1021/acs.jpcb.2c07477](https://doi.org/10.1021/acs.jpcb.2c07477), p. 11).

The evidence is not uniform. Prajapati *et al.* (2020,
[doi:10.1021/acs.jcim.0c00389](https://doi.org/10.1021/acs.jcim.0c00389)) drove the same Drude ions with
a field at 310 K and compared them with their own measurements. NaCl is within about 5% up to 3 mol/L and
22% low at 4. KCl is within about 5% up to 1.5 mol/L and 13% low at 4 (read from Fig. 2, p. 15). No work
read explains why this is better than the two results above. A stronger coupling to the thermostat halves
the conductivity, so in such a run the thermostat is part of the model. The shares of the two ions are in
the supplement, which is not at hand.

### Machine-learned models

- Fong *et al.* (2025, [doi:10.1021/acsnano.4c18956](https://doi.org/10.1021/acsnano.4c18956)) compute
  the ions' diffusion, the conductivity and the transport number of NaCl from a network trained on
  density-functional theory. They test one number against measurement: 9.0 ± 0.6 against 8.6 S/m at
  1 mol/L and 300 K (read from Fig. S3). The rest is at 350 K, where the transport number is about 0.45.
- Avula *et al.* (2023, [arXiv:2307.15576](https://arxiv.org/abs/2307.15576)) report the diffusion of
  water and the viscosity alone. At 3 mol/kg the viscosity rises by 14%, against about 36% measured
  (Fig. 2).
- Ciacchi *et al.* (2026, [arXiv:2604.13659](https://arxiv.org/abs/2604.13659), a preprint) also report
  these two alone. At 3.56 mol/kg NaCl slows the water by 13%, against about 22% measured, and raises the
  viscosity by 24 ± 8%, against about 43% (Table S3; Figs. 6 and 7).
- Panagiotopoulos and Yue (2023, Fig. 4) show another such potential with KCl. Computed at 330 K, its
  viscosity falls by 6 to 26% on adding salt, where the measured one at 298 K hardly changes.
- None of them treats a protein or a charged organic group. The speed is several nanoseconds a day for
  tens of thousands of atoms on a cluster of GPUs (the same, p. 12).

They are a source of reference data for small boxes, not a tool for a pore. Two reviews by
Panagiotopoulos (2020, [doi:10.1063/5.0012102](https://doi.org/10.1063/5.0012102), and 2023) name no
model that is tested on conductivity or transport number.

## What force fields do in a protein pore

Gargano *et al.* (2025, [doi:10.1021/acs.jctc.5c01032](https://doi.org/10.1021/acs.jctc.5c01032)) ran
the same four pores in 1 M KCl with three standard force fields, none of them with scaled charges.
The conductances are in nS (Tables S2 and S3); the bulk conductivities are read from Fig. 2.

| | CHARMM36, TIP3P water | Amber ff14SB, TIP3P water | Amber ff19SB, OPC water | Measured |
|---|---|---|---|---|
| Bulk, 1 M KCl, S/m | 15.3 | 15.6 | 7.9 | 13.8 |
| MspA, wild type | 7.0 | 7.3 | 2.8 | 4.1 to 5.1 |
| MspA, mutant M3 | 3.9 | 3.4 | 1.5 | 2.9 |
| CytK, mutant 2E4D | 2.8 | 2.7 | 1.2 | 1.5 |
| CytK, mutant 6K | 2.2 | 2.9 | 0.9 | 1.2 |

- **The force fields disagree by a factor of 2.4 to 3.3 on one pore.** Dividing each by its own bulk
  conductivity, which is this note's arithmetic, leaves a factor of 1.2 to 1.7, which arises inside the
  pore. The authors also find that rescaling does not bring the currents and flows together, and
  suspect the interaction between ions and protein, which they did not isolate (Sec. 3.2).
- **After that division the sets lie from 10% below to 117% above the measured value**, against 49%
  below to 145% above before it. The structure of the pore and the measurement contribute as well.
- **The binding alone can move a pore by half.** In Amber ff14SB the correction CUFIX, which weakens
  the binding of ions to charged groups, raises the conductance of MspA from 4.6 to 7.3 nS and changes
  the bulk by less than 5%. It leaves the mutant M3 unchanged.
- **A good bulk does not make a good pore.** Prajapati *et al.* also ran the porin OmpC in 1 M KCl. The
  Drude model, whose bulk conductivity is right there, gives 1.0 to 1.3 nS for the trimer at 1 V,
  against 3.4 measured at up to 0.1 V, and Cl⁻ carries about nine tenths of the current through a pore
  that prefers cations (pp. 25 and 26). The main cause they name is the binding of K⁺ to the acidic side
  chains, where it stays for 10 to 60 ns, against 0.2 to 1 ns in CHARMM36 (pp. 12, 22 and 24). Without
  the special terms between K⁺ and the protein, the conductance rises to 1.8 nS and K⁺ carries more than
  half of it. CHARMM36 lands within 15 to 19% of the measurement, with a bulk that is 18% too high.
- **The flow cannot be checked.** The authors state that it cannot be measured directly in a
  biological nanopore (Sec. 4). With OPC water it is about half of the others' or less, and in one
  mutant at one voltage it vanishes.

## Charged groups of a protein

| Approach | Charges | What it was fitted to | Water | Transport tested |
|---|---|---|---|---|
| prosECCo75 (Nencini *et al.*, 2024) | 0.75 for every ion and every group of whole charge: carboxylate, ammonium, guanidinium, termini, lipid head groups | The factor follows from the refractive index of water. Tested on osmotic coefficients and on binding to membranes | TIP3P | None |
| Hui *et al.* (2025, [doi:10.1073/pnas.2423866122](https://doi.org/10.1073/pnas.2423866122)) | 0.78 for the ions and the charged side chains; the ions' sizes refitted | The factor was chosen by the measured currents and the selectivity of potassium channels | TIP3P | Channel currents. No bulk diffusion or conductivity |
| CUFIX (Yoo and Aksimentiev, 2018, [doi:10.1039/C7CP08185E](https://doi.org/10.1039/C7CP08185E)) | Whole. The contact distance of each pair of ion and group is raised by 0.01 to 0.3 Å (Tables 3 and 4) | Osmotic pressure of solutions of the matching small molecules, one pair at a time | TIP3P | None reported in the review |
| Drude (Nan *et al.*, 2024b, [doi:10.1021/acs.jpcb.4c06354](https://doi.org/10.1021/acs.jpcb.4c06354)) | Whole, with explicit polarisation and a correction for each pair of ion and group | Quantum chemistry of small clusters, 669 scans | SWM4-NDP | None for this set. Tested on the effective charge of proteins and on competition at DNA. An earlier set failed in OmpC (above) |

- **The ions and the groups have to be scaled together.** Scaling the ions alone does not cure the
  binding to lipids. For calcium on calmodulin it lowers the binding energy from 19 to 10 kcal/mol,
  against 5.4 measured, and only scaled acidic side chains bring it close (Duboué-Dijon *et al.*, 2020,
  pp. 20, 22 and 23). Spike 4 points the same way at a lattice wall. Předota and Biriukov hold a mixture
  of factors in one system to be "inconsistent to impossible" (2020, p. 17). No work read tests a
  protein pore with the ions alone scaled.
- **The effect on the current can be smaller than on the density.** Shabbir, Boda and Ható (2026,
  [arXiv:2602.10600](https://arxiv.org/abs/2602.10600), Table II and Fig. 1) ran NaCl ions of charge 0.75
  through a silica pore of 1.3 nm radius, with the wall's groups whole and scaled. The peak of Na⁺ at the
  wall is 4.9 against 2.6 mol/L, and the cation carries 71 against 67% of the current. The total wall
  charge differs too, so the two effects are mixed. The ions at the wall hardly move.
- **Standard charges bind far too strongly.** At 3 mol/kg sodium acetate has a measured osmotic
  coefficient of about 1.2, and the standard CHARMM and AMBER sets give less than 0.2, because the salt
  forms one large cluster (Yoo and Aksimentiev, 2012, pp. 2 and 3). At 2 mol/kg guanidinium acetate has
  a measured osmotic pressure of 139 bar and a simulated one of 18 (the same, 2018, Sec. 3.1.2). The
  correction brings sodium acetate and glycine into agreement and leaves guanidinium acetate at about
  half (Figs. 2 and 5).
- **The right factor is not settled.** Theory gives 0.75. Fitted values are 0.78 with TIP3P water
  (Hui), 0.81 with a water model made for it (Fan), and 0.80 to 0.85 for some ion pairs
  (Duboué-Dijon, p. 15). In one channel the conductance changes from about 62 to 128 pS between the
  factors 0.80 and 0.77 (Hui, read from Fig. 2). That channel is a filter for single ions, and a wide
  pore need not be as sensitive.
- **In an applied field, a scaled charge has to be pushed with the whole one's force.** Scaling the
  charges stands in for the electrons of the water, which weaken the forces between charges and not the
  pull of an outside field. A run with scaled charges and the real field therefore moves everything too
  slowly by the factor itself. The remedy is to divide the mobility by the factor, or to apply the field
  divided by it (Předota and Biriukov, 2020, pp. 14 and 15; Biriukov *et al.*, 2020, p. 19; Kolafa, 2020,
  p. 3, for the conductivity).
  - The one numerical test read is Kolafa's, for ions in a polarisable argon. With the correction, which
    is a factor of 1.9 there, the scaled model's conductivity lies 8 to 19% above that of the polarisable
    model it stands for (Table 4, p. 7).
  - Blazquez *et al.* and Spike 4 compute the conductivity from the fluctuations with whole charges, which
    gives the same result in linear response. Their numbers stand.
  - Hui *et al.* apply the full field to the scaled charge and count one whole charge per ion. By the
    argument above their currents are 22% too low at 0.78, as far as a channel responds linearly. They
    chose the factor by those currents, so it rests on this convention as well. That is this note's
    inference.
- **The flow depends on the scaling where the charge is high.** Biriukov *et al.* drove NaCl solution at
  about 0.3 mol/L along quartz, with ions and wall both whole and both scaled to 0.75, and corrected the
  field. The zeta potential, which is proportional to the flow, is −19 mV whole and −25 scaled at
  −0.06 C/m², and −25 and −52 mV at −0.12 (read from Fig. 4, p. 22). On rutile the two agree at −0.1 and
  −0.2 C/m² and differ by a factor of two at the ends of the range. The authors explain the larger flow
  by counter-ions that sit less firmly, and by their scaled Na⁺, which also diffuses too fast (p. 20). So
  the ions may cause part of the difference, and not the wall alone. The figure has no error bars.
- **At 0.75 the usual waters screen the charges too much.** The permittivity that whole charges would see
  is 103 in TIP4P/2005, 121 in SPC/E and 167 in TIP3P, against 78.5 measured (Předota and Biriukov,
  Table 2). The factor that gives 78.5 is 0.86 in TIP4P/2005 and 1.09 in TIP3P (Table 3). In TIP3P, the
  water of both scaled protein sets, two charges far apart thus act on each other with half of the
  right force. A density profile near a wall from such a model may be compared with ePNP-NS only when
  the continuum model is solved with the model's own permittivity.
- **No published set joins a water with the right viscosity, ions with the right transport and a
  protein whose groups match those ions.** Both scaled sets for proteins and CUFIX use TIP3P water,
  whose viscosity is 0.32 mPa s, a third of the measured one (Gargano *et al.*, Sec. 3.1).
  Madrid-Transport has no protein. The Drude model comes nearest, with proteins and a water of about the
  right viscosity, and its cation carries too large a share of the current. This is the gap that a
  calibration would fill.

## What a calibration would need

**The data.**

| Target | Source | State |
|---|---|---|
| Conductance, transport number and diffusion of NaCl and KCl, 0 to 3 mol/L | Miller (1966), Woolf and Harris (1978) | At hand |
| Viscosity of NaCl and KCl | Zhang and Han (1996), copied into `fd-9` | At hand |
| Binding of ions to single groups: osmotic coefficients | Hamer and Wu (1972, [doi:10.1063/1.3253108](https://doi.org/10.1063/1.3253108)) for sodium and potassium acetate to 3.5 mol/kg (1.001 and 1.018 at 1 mol/kg, 1.179 and 1.230 at 3; Tables 63 and 64) and for ammonium chloride; Nencini *et al.*, Tables S13 to S15, for amino acids and peptides; Macaskill *et al.* (1977, [doi:10.1021/je60075a024](https://doi.org/10.1021/je60075a024), Table II) for guanidinium chloride, 0.802 at 1 mol/kg and 0.708 at 3, which Schrier and Schrier (1977, [doi:10.1021/je60072a009](https://doi.org/10.1021/je60072a009), Table I) confirm within 1% | At hand |
| How long an ion stays: conductance and transport number of the same salts | None identified | Missing |
| A whole protein: the effective charge of lysozyme, albumin and T4 lysozyme | Cited by Nan *et al.* (2024b) | To be found |
| A pore: conductance and reversal potential, best of ClyA-AS | The author's data | Awaited |

**The simulations.** The costs are estimates from Spike 4's rates, in which one state point at
1 mol/kg takes 13 compute units and one at 0.1 mol/kg 86. Spike 4 used 139 units in all.

| Step | What it takes | Estimate |
|---|---|---|
| The method for the viscosity, on a water of known viscosity, by two programs | A few short runs | Below 10 units |
| A carboxylate group: osmotic coefficient of sodium acetate at 1 and 3 mol/kg, in a model with whole charges throughout and in one with all charges scaled | Four runs of 50 ns, and two of NaCl as a control, in a box of about 6,000 waters with the ions held in one half by soft walls (Yoo and Aksimentiev, 2012, supplement, Table S2) | About 40 units |
| A protein-like wall in NaCl, with real carboxylate and ammonium groups and a field along it, so that the current and the flow are measured beside the densities. Ions and groups both whole, and both scaled | One variant with five runs of 10 ns took 8.5 units in Spike 4. The slit has to grow from 4 to about 5.5 nm, because the flow becomes that of the bulk only 1.5 to 2 nm from the wall (Biriukov *et al.*, p. 19), and the start needs a longer equilibration | About 15 units a variant. 30 for the two, 45 with the calibrated set |
| Ions alone: fit one salt to the diffusion of both ions, the conductivity and the transport number | Seven parameters, hence eight runs a round, and three rounds at 1 mol/kg; a test at two more concentrations | About 400 units a salt, and a week or more on the one runtime that the account gets at a time |
| Ions with groups | One contact distance for each of about five pairs of ion and group, against osmotic coefficients. Yoo and Aksimentiev ran two to six trial values a pair at about 3 mol/kg, for 25 to 100 ns each, and then three lower concentrations as a check (2012, Figs. S1 to S3; 2016, Fig. S1) | About 150 to 400 units |
| A pore as the test | Gargano *et al.* used 333,000 to 359,000 atoms and 400 ns for each voltage | Beyond the rented runtime. It needs a computing centre |

A short time window for the correlations cuts the cost of a state point to between a sixth and a
twentieth, with a bias that Spike 4 could not resolve. That may do for the rounds of the fit, and not
for the final test.

**How sharp the osmotic test is.** Yoo and Aksimentiev's error bars are about 3 to 6 bar for 50 to
100 ns (2012, read from Figs. S1 to S3). Sodium acetate has an osmotic pressure of about 50 bar at
1 mol/kg and 175 at 3, so the test is good to about 10% at the lower concentration and 3% at the higher.
It is weak for K⁺, where a change of the contact distance from 0.16 to 0.30 Å moved the pressure by
4 bar (Fig. S2). A binding that lasts long shows in a pore's current and not in this test, which is why
the third run measures the current.

**Four known traps.**

- **The field.** A field of 0.07 V/nm is near the upper end of the linear range at a wall. A stronger one
  washes the ions off (Biriukov *et al.*, p. 14). With scaled charges the field has to be corrected, as
  said above.
- **The pressure.** Kolafa (2020, pp. 3 and 4) shows that a model with scaled charges can need a large
  correction of its pressure, because the electronic permittivity depends on the density. He treats
  molten salts, ionic liquids and crystals, and leaves water for later (p. 10). In an osmotic run the
  density hardly changes from one side to the other, so the effect should be small. That is this note's
  judgement, and the brief should say how it is checked.
- **The viscosity.** Three published values for TIP4P/2005 water are 0.83 ± 0.05 mPa s at 300 K (Tazi *et
  al.*, 2012, Table II) and 0.85 ± 0.05 and 0.82 ± 0.01 at 298.15 K (Blazquez 2023b, Table 1). Spike 4's
  0.691 lies 16 to 19% below them, which points to that run and not to the water model.
- **The unwrapping.** The common way of unwrapping a trajectory run at constant pressure inflates the
  diffusivity on long runs, about 2.3-fold for 515 water molecules after 1 µs. Von Bülow *et al.* (2020)
  give the correct scheme (Eq. 1, p. 4) and the run time from which the error matters (Eq. 7, p. 5).

## The choice, and the recommendation

| Option | What it gives | What it costs |
|---|---|---|
| **1. No calibration. Three short runs: the viscosity, the carboxylate group and the protein-like wall** | The cause or the exclusion of the 19% missing from Spike 4's viscosity, which charge a carboxylate group needs beside scaled ions (decision 11), and what that choice does to the density, the current and the flow at a wall. The bulk stays with the measured fits | About 80 to 95 units |
| 2. Option 1, then the binding of ions to charged groups, calibrated on a published ion set | Mode B with the error that matters most under control, for the salts of the experiments | A further 150 to 400 units |
| 3. The ions and the groups, calibrated together | A force field fitted to diffusion, conductivity and transport number at once and matched to protein groups. By the works read it would be the first, and a paper of its own | About 400 units a salt for the bulk, then option 2, then a computing centre for the test in a pore |

**Option 1 is recommended**, for four reasons.

- The bulk coefficients of NaCl and KCl are measured, so a better bulk fit adds little to the program.
- The binding to charged groups is the larger error, by Spike 4, by Gargano *et al.*, and now by the test
  in OmpC, where a model with the right bulk failed mainly for this reason. One well-measured salt can
  show which charge is right before anything is fitted.
- `fd-6` found that a change of the wall charge by 12 to 32% hides the difference between the continuum
  models. An error of a third in the bound charge is therefore of a size that matters to nanopnp.
- The one comparison read of whole and scaled charges in a flow is on two oxides, has no error bars, and
  shows a factor of two at the highest charges. Mode B is to give the friction at a protein's wall, so
  it needs that number for carboxylate and ammonium groups.

**What the last six papers changed.** The recommendation stands, and the plan of the runs is sharper.

- The carboxylate run goes to 3 mol/kg, where the test is three times as sharp as at 1.
- Both runs compare two consistent models, with whole charges throughout and with all charges scaled. An
  acetate of −1 beside a sodium of +0.75 is no neutral one-to-one salt, so the mixture cannot be put to
  the osmotic test, and the papers above reject it.
- The wall run needs a wider slit and a corrected field. KCl is left out, and would add about 30 units.

If one choice of charges meets the osmotic coefficients, no calibration is needed for that group.
If none does, option 2 follows. Option 3 is worth its cost only as a goal in itself.

**The author's choice.** On 27 December 2026 the author chose option 2, "Go for a calibration": the
three runs and then the fit of the binding, on a published set of ions. Both are one full spike,
[`fd-11`](https://github.com/willemsk/nanopnp-spikes/pull/6), whose brief the author approved on the same
day with a budget of 340 units. The brief governs where it differs from this note. The groups are
CHARMM36's, the fit is decided pair by pair after the first runs, and NaCl is a control: the scaled model's
water screens too much, which shifts every salt's coefficient alike and would hide in a fitted binding.

**What is still open in the literature.** No work read tests how a field acts on scaled charges against a
measured current. None gives the diffusion of both ions, the conductivity and the transport number of KCl
from one model. The supplement of Prajapati *et al.* has the ions' shares of the bulk conductivity for the
Drude model and is not at hand.

## Sources without a link above

| Cited as | Reference |
|---|---|
| Blazquez 2023a | Blazquez, Conde and Vega, J. Chem. Phys. 158, 054505, [doi:10.1063/5.0136498](https://doi.org/10.1063/5.0136498) |
| Blazquez 2023b | Blazquez *et al.*, J. Chem. Theory Comput. 19, 5380, [doi:10.1021/acs.jctc.3c00562](https://doi.org/10.1021/acs.jctc.3c00562) |
| Wheeler and Newman (2004) | J. Phys. Chem. B 108, 18353 (part 1, [doi:10.1021/jp047850b](https://doi.org/10.1021/jp047850b)) and 18362 (part 2, [doi:10.1021/jp047849c](https://doi.org/10.1021/jp047849c)) |
| Reiser *et al.* (2014) | J. Chem. Phys. 140, 044504, [doi:10.1063/1.4858392](https://doi.org/10.1063/1.4858392) |
| Su *et al.* (2025) | Ind. Eng. Chem. Res. 64, 20045, [doi:10.1021/acs.iecr.5c02685](https://doi.org/10.1021/acs.iecr.5c02685) |
| Loche *et al.* (2021) | J. Phys. Chem. B 125, 8581, [doi:10.1021/acs.jpcb.1c05303](https://doi.org/10.1021/acs.jpcb.1c05303) |
| Gullbrekken *et al.* (2023) | J. Phys. Chem. B 127, 2729, [doi:10.1021/acs.jpcb.2c08047](https://doi.org/10.1021/acs.jpcb.2c08047) |
| Mamatkulov and Schwierz (2018) | J. Chem. Phys. 148, 074504, [doi:10.1063/1.5017694](https://doi.org/10.1063/1.5017694) |
| Fan *et al.* (2025) | J. Chem. Theory Comput. 21, 9023, [doi:10.1021/acs.jctc.5c00873](https://doi.org/10.1021/acs.jctc.5c00873) |
| Nencini *et al.* (2024) | J. Chem. Theory Comput. 20, 7546, [doi:10.1021/acs.jctc.4c00743](https://doi.org/10.1021/acs.jctc.4c00743) |
| Duboué-Dijon *et al.* (2020) | J. Chem. Phys. 153, 050901, [doi:10.1063/5.0017775](https://doi.org/10.1063/5.0017775) |
| Předota and Biriukov (2020) | *Electronic continuum correction without scaled charges*, J. Mol. Liq. 314, 113571, [doi:10.1016/j.molliq.2020.113571](https://doi.org/10.1016/j.molliq.2020.113571); pages of the pre-proof |
| Biriukov *et al.* (2020) | *Zeta potential determination from molecular simulations*, J. Phys. Chem. C 124, 3159, [doi:10.1021/acs.jpcc.9b11371](https://doi.org/10.1021/acs.jpcc.9b11371); pages of the accepted manuscript, its supplement not read |
| Kolafa (2020) | *Pressure in molecular simulations with scaled charges. 1. Ionic systems*, J. Phys. Chem. B, [doi:10.1021/acs.jpcb.0c02641](https://doi.org/10.1021/acs.jpcb.0c02641) |
| Yoo and Aksimentiev (2012), (2016) | J. Phys. Chem. Lett. 3, 45, [doi:10.1021/jz201501a](https://doi.org/10.1021/jz201501a), and J. Chem. Theory Comput. 12, 430, [doi:10.1021/acs.jctc.5b00967](https://doi.org/10.1021/acs.jctc.5b00967), both with their supplements |
| Tazi *et al.* (2012), von Bülow *et al.* (2020) | [doi:10.1088/0953-8984/24/28/284117](https://doi.org/10.1088/0953-8984/24/28/284117), [doi:10.1063/5.0008316](https://doi.org/10.1063/5.0008316) |
| Miller (1966), Woolf and Harris (1978) | [doi:10.1021/j100880a033](https://doi.org/10.1021/j100880a033), [doi:10.1039/f19787400933](https://doi.org/10.1039/f19787400933) |
| Zhang and Han (1996) | J. Chem. Eng. Data 41, 516, [doi:10.1021/je9501402](https://doi.org/10.1021/je9501402) |
| Spike 4 | [The archive](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-4-md-calibration) |
