# Phases 6 to 17: the input to each phase's round

**Status: input note, written 22 November 2026 at `/np-plan project` (§8.2.49), Phase 6's section planned the same day (§8.2.50), rescoped 23 November 2026 (§8.2.51), and written again on 24 November 2026 after the rulings on the ground-up review (§8.2.53), Phase 6's packages numbered the same day (§8.2.54), and Phase 6's section amended on 27 November 2026 after the rulings on the kernel's design (§8.2.62) and on 29 November 2026 after the ruling on the 3D direct solve's miss (§8.2.64), and the phases from 9 written again on 28 December 2026 at the project re-plan that put validation first and v1.0 after the new electrolyte (RUL-p1150-1 to RUL-p1150-23); each `/np-plan phase <n>` reads its
section, numbers and orders its packages, may regroup them (§8.2.46 AV5) and estimates the phase again.**

Planning, not requirements: `SPECIFICATION.md` governs. §8.1 holds each phase's deliverable, gate and estimate, §2.7
its release, and `docs/project/review-findings.md` each open item's owner. This note only gathers them by phase. A
package below is provisional and named by its scope. The file keeps its first name; Phase 12 is in it since §8.2.51
and Phases 13 to 17 since RUL-p1150-2. From Phase 9 the sections stand in the order the phases are built
(§8.1's NOTE on the order).

## Phase 6 — the cleanup and the kernel (`v0.7`)

**In flight** ([the plan](../phase-6/phase-6-library-foundations.md)); WP6.01 to WP6.09 are delivered, and the
author has ruled the ground-up review's proposals (§8.2.53) and the kernel's design (§8.2.62). The plan holds what
follows, in this order (BC3; BL9), numbered as the packages are built (§8.2.54 BD1).

| Package | Its items |
|---|---|
| The orchestrator, first, WP6.05 (BC10, BC15; BD2 to BD6) | `/np-carry wp <n>` starts one session that carries a package: the plan, the fixes after its review, each stretch of the implementation and the ship each run in a helper with an empty context. The plan found that the commit gate runs inside a helper, and that a helper can neither start its own nor ask the author, so the main session does both (BD2). The reading limit binds every helper that implements (BD3). The package counts how many of the last 100 pushes that ran tests a safe path rule for the browser tests would have skipped, and applies the rule above a third (BD4). §8.3, §8.4.4, §8.4.5 and §7.6 change with it |
| The channel axis's fault, firm, WP6.06 (BA8; BB1) | REV-279: a plane's centre made robust to a broken tie at a ragged rim; 2WCD's axis measured again (VER-48). It runs under the orchestrator and is measured; the target for the author's touches is set from the first two packages carried, this one and WP6.08 |
| The guard numbers, WP6.08 (BC3; BI1, BI2) | Reference numbers stored for six settings off their default: PHY-23's terms, the log branch, NUM-14's mode, SUPG, and a constant density and no inertia with the flow solved. Its plan checked that none of VER-62's walks takes one; the numbers are held on Linux |
| The kernel's design, WP6.09 (BC2) | A design page and a throwaway prototype: the term, a correction as a shared coefficient, the rule that binds terms (PHY-08), each flux integrated once, the nine names the workbench reads, how an installed package registers. The prototype holds example 01's walk to 10⁻⁸ or the miss goes to the author. It prices the benchmark on a coarse 3D mesh (BC5). The author rules the design; it rewrites ADR-005, §5.4 and §5.5 |
| The kernel, WP6.10 to WP6.12 (BC1, BC4; BL1 to BL3, BL5 to BL7) | FR-40's library half as §5.4.4 states it, the more modular structure before a held number: the composition, with no term naming the backend (MOD-10) and the wind reading every drift (REV-300); switches as data, the log branch a case key (REV-298), and the forces' share of the terms; a model as a list of terms. WP6.12 holds all seven walks of VER-62 and the guard numbers within 10⁻⁸ of their pins before it merges, a walk the kernel moved re-pinned once explained |
| The 3D benchmarks, WP6.13 to WP6.16 (BL4; BN1) | VER-13 on a 3D mesh; the pore's 3D mesh, its direct solve measured first against marks registered before any run, which it missed; NUM-22's iterative solver, measured on that mesh against the same marks; VER-17 on a 3D mesh, potential and ions, and the flow in 3D priced by a trial |
| The installed packages, WP6.17 (BC5; BL8, BL9) | A term, a correction, a shape or a solver found in any installed package through one registrar and named in the manifest; a term with no analytic case marked unverified; REV-67; QR-14 and §5.5 |
| The close | The end-of-phase report; `v0.7.0` |

## Phase 7 — the library's foundations (`v0.8`)

**Planned on 30 November 2026** ([the plan](../phase-7/phase-7-library-foundations.md); RUL-P7.1-1 to RUL-P7.1-9):
sixteen packages and a close, the results file moved to Phase 8 and three entry points added. The table below is
the round's input as it stood: the content §8.2.51 BA4 kept, less what the kernel takes, with what §8.2.53 adds
(BC7), about fourteen packages in this order:

| Package | Its items |
|---|---|
| The error base (AZ3) | One base for every library error, carrying its case path and file; REV-242's fourth point; the kernel's refusals with the rest |
| The run record and the quantity catalogue | The [architecture survey](../../../docs/project/architecture-survey.md)'s steps R1 and R2 (AZ5) |
| The fields | Step R3: fields with their order, read by the cell's own basis, written by the library (REV-270; AZ2). It moves the values read between nodes, so it stays a package of its own |
| The definitions and the results file | Steps R4 and R5: the definitions' evaluator on arrays, the results file and its facade |
| The shell's numbers into the library | The survey's workbench step 2 (QR-13; VER-60) |
| The library's shape | Steps R6 to R8 and R10: `Project` split, no stage building its upstream stages, one registry shape (MOD-08), the dead code |
| The model's open terms (AY6) | Written as terms of the kernel: REV-223, REV-224, REV-257, REV-255's equations, REV-230; the one re-pin of VER-62. A package of its own |
| The tolerances argued and the exports (AY6) | REV-182, REV-225, REV-232; FR-28: REV-41's region export, REV-45; one field of each kind opened in ParaView (REV-285) |
| The verification ledger (BC9) | FR-45: a page generated from the tests, each term and correction against its analytic case and measured error; a term with no case marked unverified |
| The mesh-error estimate (BC9) | FR-46: a ladder of finer meshes, the observed order and an error bar, on the exact benchmarks and the idealised pore; four meshes or a safety factor; whether Netgen meshes a wall layer at the Debye length (REV-286) |
| Unequal reservoirs (BC21) | FR-48: a bulk concentration for each reservoir and the reversal potential, default off; its physics written into §4 first, the boundary conditions ruled by the author at its plan; an analytic benchmark of Tier 2 |
| Python 3.12 (BC22) | The minimum raised, Pint's pin released, QR-09, §2.5 and §8.4.2 amended, the break listed |
| The refusals reworded (AZ3) | FR-35's NOTE; REV-254 |
| The speed-up, last (AY3; BC24) | REV-60, REV-156, REV-171; the assembly first (Z6), each cost against a registered threshold (M2; AZ6); the direct solve at 10⁶ unknowns with UMFPACK and PARDISO, which sets QR-07's numbers (REV-281; BC12); compiled forms and a threaded assembly (REV-282); the trial of a continuation path that switches the corrections on at the target, with the log branch compared, adopted on a full pass of marks registered first (REV-283) |
| The close (BC8) | The frozen ClyA case of example 05 and a current–voltage sweep set beside the published values, in bands, gating nothing; the end-of-phase report; `v0.8.0` |

## Phase 8 — the workbench rebuilt, with the composer's tool (`v0.9`)

**Planned on 4 December 2026 as far as the kit's trial, and amended on 5 December for the author's ruling on the
kit, the project's own thin platform** ([the plan](../phase-8/phase-8-the-workbench-rebuilt.md); RUL-P8.1-1 to
RUL-P8.1-9; RUL-P8.2-1 to RUL-P8.2-14): WP8.01 in full, beside Phase 7 in flight. **Amended on 6 December 2026, after
the trial's two packages and Phase 7's close, to plan the rebuild as WP8.03 to WP8.19** (RUL-P8.3-1 to RUL-P8.3-7),
with the polish pass's items fixed as each suite moves. The table below is the round's
input as it stood: confirmed in full (BA2), a phase later (BC7), with the composer's tool (BC6).

| Package | Its items |
|---|---|
| The kit's trial, first (BC13) | The workbench's hardest view built in NiceGUI and audited against QR-16, on pass marks the round registers first; whether Plotly pans a field map of 10⁵ cells (REV-284, REV-287). The rebuild starts after the author has seen the result; on a miss the author rules the kit |
| The workbench's foundations | The survey's workbench steps 1, 3 to 6 and 8 to 11: test probes, a state and link bus per browser client, view hosts with Plotly, one form, the workspace, the views moved suite by suite, the style in the shared parts; REV-275's forms |
| The tree of results | FR-32's tree; WB-54 to WB-63; REV-268, REV-270's explorer rework, REV-273 (its four points at the design round; AX2), REV-275 |
| The structure's layers | WB-49; REV-240's variation view, REV-243, REV-265, REV-274 |
| The performance package | WB-23's 200 ms measure on the author's GPU; REV-258 |
| The polish pass | QR-16's keyboard pass; WB-52; REV-235 to REV-237, REV-241, REV-245, REV-254's suite words, REV-255, REV-261 to REV-263, REV-266, REV-267, REV-269, REV-274, REV-275 |
| The guided route and new models | FR-36; REV-240's safeguards, REV-241's PQR, REV-242's first two points, REV-249; the full guide (AW3) |
| The composer's tool (BC6) | FR-40's tool over the kernel, in the Physics suite, with room for equations the user writes later (S3); not estimated |
| The close | `v0.9.0` |

## The order from Phase 9 (RUL-p1150-2 to RUL-p1150-8)

Two lanes. The main line builds Phase 12, Phase 13, Phase 11, Phase 14, Phase 9, Phase 10 and Phase 17, then the release
package that takes v1.0. The side lane, which changes no solver code, builds Phase 15 and then Phase 16. Every estimate is
a package count at Phase 8's measured rate (§8.3). Before `/np-plan phase 13` the author runs four spikes with
`/np-spike`, the first two first (RUL-p1150-14): the charge that follows the local pH; reactions at real rates inside the
model of one free energy with the ion friction, a buffer and further species together; buffers of several protons; and
calcium chloride with the ion friction.

The four ran, and the author confirmed their verdicts by merging them on 31 December 2026. Every number is the spike's own,
on nanopnp `v0.10.0-alpha.10`, and none is compared with a measurement.

| Spike | Question | Verdict, 31 December 2026 | Main number and limit | Caveat |
|---|---|---|---|---|
| [`fd-12`](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-12-local-ph-charge) | Can a pore's charge follow the local pH inside the solve, and does it matter? | It matters on ClyA, and a definition changes the answer (class 5): by its brief, `FR-52` carries those definitions as a switch, its default the author's at Phase 13's round, and regulated runs are recorded as unmeasured until pH data exist | Against a charge fixed at the reservoir's pH, the cation's share of the salt's current moves by up to 0.055, over a limit of 0.015, at 2 of 18 states, both at 0.05 M; a Newton step costs at most 1.23 times as much (limit 1.5) | How PROPKA's pKa values join the local pH is open and moves far more, up to 45 % of the current, so that round puts the join to the author too. The buffer is at equilibrium, which does not hold for MES or acetate (`fd-7`) |
| [`fd-13`](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-13-real-rate-reactions) | Can reactions at real rates be solved inside the model of one free energy, with friction, a buffer and further species? | Realised, with no qualifier | A Newton step costs 1.07 times one without reactions (limit 1.5); 6 iterations at 1 to 10⁴ times the published rates (limit 12) | Equal reservoirs and a one-proton buffer only, two of the rates assumed. Rest is reached in the lumen's core: at the pore's sharp rims one reaction's affinity, in units of RT, is 0.40 and grows as the mesh is refined, against a limit of 0.01 in the core |
| [`fd-14`](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-14-polyprotic-buffers) | Do the two equations of a pH buffer, and their guard, serve buffers of several protons? | No: such a buffer is solved as reacting species (verdict 6) | The guard of `fd-7` admits 48 scored points, and 22 of them disagree (limit none) | They differ in a wall site's pH, not in the fluxes (at most 2.3 % apart, limit 5 %), and the choice of verdict 6 over 5 hangs on the site's assumed rates. **The check also found the guard wrong for one proton with an anionic acid** (phosphate as H₂PO₄⁻ and HPO₄²⁻: 7 of 8 admitted points disagree), which touches the one-proton guard of Phase 13's reactions; its script is not in the repository, so this cannot be reproduced from it |
| [`fd-15`](https://github.com/willemsk/nanopnp-spikes/tree/main/spikes/spike-2026-12-fd-15-cacl2-friction) | Can the model with friction between the ions take calcium chloride? | Yes, only with the measured activity, and not with it added as a function of the ionic strength | With the steric term's activity instead, the friction between the ions turns negative from 0.9 mol/L (limit: positive up to 3 mol/L). With the measured one, friction raises the current on a charged pore by 8.7 % at 0.1 mol/L and 0.4 % at 1 mol/L | Both failures depend on the ions' size, which is NaCl's as a stand-in; an ionic-strength activity that replaces the steric term, instead of adding to it, does solve (the check's) |

## Phase 12 — validation of the published model (`v0.11`), first

**Planned on 29 December 2026** ([the plan](../phase-12/phase-12-validation-of-the-published-model.md); RUL-P12.1-1 to
RUL-P12.1-12): seven packages and a close. The text below is the round's input as it stood.

The validation runs (REV-46, REV-61, REV-64); V&V in CI (REV-91); Tier 3 against the published results (VAL-16,
VAL-17), with AM2's measurement of the three gaps, E1's carried numbers and E4's decision on NUM-07; Tier 4 (VAL-07 to
VAL-10); each run classed against the validated range (FR-49; BC19); the tutorials, the JOSS paper, the DOI archive
and PyPI (QR-15). It builds no new physics (BA5). The gated comparison with the published results is its own; one
recorded comparison precedes it at Phase 7's close (BC8). About five packages. Two things are new from the re-plan:

- **It is built first** (RUL-p1150-3), so its round asks for the paper's figure data and the ensemble archive at once.
- **It fixes the water's false flow at rest** (REV-0.1127-3; RUL-p1150-13). Its plan is written before the cause is
  known. The item names the candidates it did not try: the default mesh, a second-order pressure and a pressure-robust
  formulation. `fd-6` found that a rounded rim removes the trend where the wall's charge fades along it, and the
  author's answer A3 of 26 December 2026 is to round the rims and test it first. The test of rest refines every
  triangle evenly, because a graded series hides the rate, and is for the classical model between equal reservoirs: the
  full model may circulate at 0 mV, since its corrections break the Einstein relation.

It no longer defines v1.0, whose content and gate the author gave on 28 December 2026 (RUL-p1150-6, RUL-p1150-17,
RUL-p1150-21; OPN-08 closed).

## Phase 13 — the electrolyte, the pH and the reactions (`v0.13`)

About sixteen packages, in the order its round sets, its physics written into §4 before the package that builds it. The
inputs are [the electrolyte note](future-directions/first-principles-electrolyte-models.md), the spikes' outcomes in
[the overview](future-directions/00-overview.md) and [the note after the spikes](future-directions/02-after-the-spikes.md)
with the author's answers A1 to A15, which its round promotes to rulings.

| Package | Its items |
|---|---|
| Fractional protonation and the sensitivity map, moved from Phase 9 (RUL-p1150-3) | FR-43 as the project's own implementation, the customised PDB2PQR a cross-check that gates nothing, which amends BA9's condition at this round (REV-183); FR-47 by one adjoint solve, about 0.8 of a solve for three quantities (`fd-10`), with the decision whether a user can check a map against a finite difference. From [the Monograph intake](monograph-intake.md#2-the-rest-of-the-bundle): a transposed solve on the linear solver's interface, which has none today, that uses the converged factors again; and the map stored with the run, so that ranking the residues needs no further solve |
| The species and the reservoirs (FR-53) | Each reservoir's composition; correction files of several salts, each with its own fits; the driver of a mixture's properties, which the author rules here (`fd-9` advises the ionic strength, and PHY-01's mean is wrong for a mixture); the chloride rule kept |
| The two models (FR-54) | The model of one free energy, then the friction between the ions, which ship together (Spikes 5a and 5b); the cost item on assembly; measured friction and viscosity where they exist (answer A5); the frame of reference under `density_continuity` |
| The reactions (FR-51) | The kernel gains a term that adds an unknown; dissolved species and fixed sites; mass action, a typed rate law (REV-8.18-1) and a registered one; water and the buffers; the equilibrium reduction with its guard, whose thresholds are found again (`fd-7`); a site that exchanges with two partners is not at equilibrium |
| The regulated charge (FR-52) | The charge pipeline carries each class of group and its pKa into the solve; the local pH and the regulated charge as fields; the two treatments of PROPKA's coupling term; a band from the pKa's uncertainty by FR-47 |
| The wall distance on a coarse mesh | Answer A4; it stands against NUM-34 until this round amends it (OPN-10) |
| The workbench's increment and the close | The comparison with the measured ClyA currents, in bands, gating nothing (RUL-p1150-15); `v0.13.0` |

OPN-10 holds three clauses its deliverables depart from. Its limits are the spikes': the salt was always NaCl, the
friction is a stand-in fitted from v1's own data, and no result has been compared with a measurement.

## Phase 11 — the analyte forces (`v0.14`)

A phase of its own (BA5): the rigid body of revolution on the pore's axis (FR-21) and `F^em`, `F^hd` and `ΔU` over a
series of positions, with the ionic current at each beside the open pore's (FR-22; BC18), a library capability first,
with VER-19 to VER-22 and VAL-11. About five packages, one of them the analyte's own groups regulated by the local pH
(FR-52; RUL-p1150-12). Its round sets its gate and its estimate, decides whether the workbench surfaces it, and asks
for the PlyAB model files (OPN-03), without which VAL-12 to VAL-14 stay unmet. RSK-04 is its risk, and REV-8.19-1 its
review item.

## Phase 14 — sensing (`v0.15`)

About three packages (RUL-p1150-5): the trajectories read their forces, drag and currents from Phase 11's series of
solves (answer A6), and the drag needs a second, unit-velocity solve at each position; the kernel in NumPy with an
optional accelerator (CON-07's NOTE); the study that chains solves and trajectories, above the case and its stages; the
trajectory datasets, kept small. Spike 3 found the open pore's fields good for the force only up to a radius ratio of
0.2 on one pore and for the current at no ratio, so that route is a preview. It promises trends, and an absolute dwell
time only with its band.

## Phases 9 and 10 — the tools (`v0.16`, `v0.17`)

After the forces and the sensing (RUL-p1150-7). Each is a library capability with its own Tier 1 and Tier 2 tests
before the workbench surfaces it (§8.2.17 S4, S5). Its round sets its gate and its estimate.

| Phase | Its items |
|---|---|
| 9, the structural mutator | FR-41, with a dependency vetted at its round; REV-149, REV-238; the structure pipeline's loose ends (AY6): REV-151, REV-180, REV-181, REV-186, and from the re-plan REV-8.19-2, REV-8.19-4 and REV-8.19-14 (RUL-p1150-18). About six packages. Fractional protonation and the sensitivity map are Phase 13's. From [the Monograph intake](monograph-intake.md#2-the-rest-of-the-bundle): the contacts of a residue with its neighbours, which nothing computes today, counted from the structure file; and a mutation described by such facts, with what was not computed named (folding, assembly), and never by a verdict such as *safe*, for which a continuum model has no basis |
| 10, the 2D sketcher | FR-42; REV-244; REV-8.05-2. Its round first puts to the author whether registered parametric shapes (a cone, an hourglass, a given surface charge) come before the sketcher, take its place until version 1, or are not added (BC14; GU-11). From the re-plan, a pore that no structure defines, with a wall charge that varies along the wall (FR-59; RUL-p1150-20), which the backlog's reverse design needs. About seven packages |

## Phase 17 — the last validation (`v0.18`), and v1.0

About six packages (RUL-p1150-6, RUL-p1150-17, RUL-p1150-20): each model, reaction and regulated-charge run of Phase 13
measured against the published results and the author's measurements, or recorded as unmeasured with the datum it
waits for; the conversions of the case file, the run record and the project folder; the installers. Its close is the
release candidate. A release package then holds QR-10's trial and its fixes and takes `v1.0.0` (RUL-p1150-21). Its round
asks for the pH series of PlyAB and FraC with their buffers and concentrations, and for the signing certificates.

## Phase 15 — the agent interface (`v0.10`), in the side lane

**Planned on 29 December 2026** ([the plan](../phase-15/phase-15-the-agent-interface.md); RUL-P15.1-1 to RUL-P15.1-12):
five packages and a close. The text below is the round's input as it stood.

About six packages, beside Phase 12 (RUL-p1150-8, RUL-p1150-16): the command-line skill; the server, with its
confirmation and budget for a solve and its action log (FR-56); the assistant inside the workbench, a plugin, after a
design round (FR-57); CON-15's test. [The agentic note](future-directions/agentic-ai.md) is its input. The server
writes a project through `nanopnp.api`, as the console does, and such an edit is outside the undo history; the
assistant's edits are inside it.

## Phase 16 — figures and explainers (`v0.12`), in the side lane

About eight packages, after Phase 15 (RUL-p1150-9, RUL-p1150-20): the explainers' five later views in the order of
RUL-0.1127-7; a figure's settings, its export and the 3D revolution (REV-8.16-4, REV-8.24-3); the legibility of a map
(REV-8.19-12); a material system (REV-8.12-7); a project's own sweep as a page, for which the explainers' exporter was
kept movable; REV-p1142-1 and REV-0.1127-2. Its round chooses one drawing library for the 3D views, the project's own
WebGL or the vtk.js the workbench ships. Pages computed before Phase 13 show today's models, and Phase 13 draws again
what it changes.

Its round also takes or declines what [the Monograph intake](monograph-intake.md#6-the-features-sorted) left to it. None
of it needs new physics, and none of it is in the estimate above:

- moving ions and water, and the protein, in the 3D view of the solved field;
- a split view of two variants with a sliding divider, in 3D too, which needs the drawing library that the round chooses
  and builds on the package that compares variants, which the author starts;
- a picture that fills the window, with the title bar and the tabs hidden;
- a one-page summary of a run, with its picture, its numbers and its origin;
- links to a saved view, last.

## After v1.0, and outside the phases

Reverse design, the companion packages and 3D in production follow v1.0 in that order, unnumbered (RUL-p1150-10); the
notes under [future-directions](future-directions/00-overview.md) stay their input. Three standalone packages are the
author's to start: the screen items (RUL-p1150-18), the development records (RUL-p1150-19) and the trial of Dockview
(RUL-p1150-22). A fourth follows from [the Monograph intake](monograph-intake.md#6-the-features-sorted): the comparison
of variants.

A later package on the screens also takes one item of that intake. The import of measured currents (WP8.24) should ask
the user to confirm which side was grounded, whether the leak was subtracted and which junction offset was applied, and
keep the answers with the data.

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| A ruling if the 3D iterative solve misses its marks (BN1); the ruling on the flow in 3D (BL4) | WP6.16; after WP6.16's trial | WP6.16 waits and WP6.17 is built meanwhile; the flow in 3D is not built |
| The paper's figure data (D6) | Phase 7's close, for the recorded comparison | The table holds the values the paper states in its text, and no curve |
| The boundary conditions of unequal reservoirs | The plan of Phase 7's reservoirs package | The package waits; §4 is not amended on a guess |
| A Google login for the Colab tool, by the route WP8.01's plan settles (RUL-P8.1-5) | WP8.01, the kit's trial | The software mark gates alone and the card's measure is carried |
| The stored Google login, still valid: WP8.01's Colab route works | WP8.15, Phase 8's performance package | The headless numbers stand and the measure is carried |
| Verdicts at each design round (AJ8), and on the kit's trial | Phase 8 and each tool phase | The package waits |
| The customised PDB2PQR (REV-183) | `/np-plan phase 13`, as a cross-check | Nothing waits: FR-43 is the project's own implementation first, and BA9's condition is amended at that round (RUL-p1150-3) |
| The PlyAB model files (OPN-03) | `/np-plan phase 11` | The forces rest on Tiers 1 and 2; VAL-12 to VAL-14 stay unmet |
| A second pore's structure and published conductances, if any (BC19) | `/np-plan phase 12` | Validation stays on ClyA |
| The paper's figure data and the ensemble archive under `NANOPNP_REFERENCE_DATA`, on the nightly runner too (D6; E1) | Phase 12, which is built first (RUL-p1150-3) | The gated legs cannot run and the phase does not close |
| v1.0's content and gate (OPN-08) | **Given, 28 December 2026** (RUL-p1150-6, RUL-p1150-17, RUL-p1150-21) | — |
| QR-10's observer | v1.0's release candidate, Phase 17's release (AW2; RUL-p1150-21) | No trial; v1.0 waits |
| The four spikes' briefs approved, their runs started and their verdicts confirmed (RUL-p1150-14) | **Given, 31 December 2026** (the rows under *The order from Phase 9*) | — |
| The pH series of PlyAB and FraC, with their buffers and concentrations | Phases 13 and 17 | The regulated charge rests on ClyA and synthetic tests and ships recorded as unmeasured (RUL-p1150-6) |
| The signing certificates of the installers | Phase 17 | Its round rules what ships unsigned (RSK-23) |
| The choice between pull requests 1144 and 1150 (RUL-p1150-1) | Before any phase is planned | Two re-plans stay open and no phase's round can start |
| Merges; tags a session cannot push | Each package | The session dispatches `tag.yml` and prints the commands |

## Open decisions

| Decision | Owner |
|---|---|
| The kernel's design, its packages and their numbers, and the benchmarks in 3D | Settled by the author, 27 November 2026 (§8.2.62 BL1 to BL9) |
| Whether the flow in 3D is built | The author, after WP6.16's trial, on its price (BL4) |
| Whether the push gate chooses the browser tests by path | WP6.05, by its count (BC15) |
| The target for the author's touches a package | Settled by the author, 27 November 2026: none (BL10) |
| What the reading limit counts once an orchestrator carries a package | Settled by the author, 24 November 2026: every helper that implements (BD3) |
| Phase 7's packages, their numbers and grouping | Settled by the author, 30 November 2026 (RUL-P7.1-3) |
| What AM2's "moves one of them" means, and the drift that stops the re-pin | The author, at the plan of Phase 7's equations package, before any measurement |
| A run above order 2; the speed-up's thresholds; the names after `Project` splits | Their packages' plans, in Phase 7 |
| The pass marks of the continuation trial | The plan of WP7.15, the continuation trial, before any run (BC24; RUL-P7.1-3) |
| The pass marks of the kit's trial | Settled by the author, 4 and 5 December 2026 (RUL-P8.1-3, RUL-P8.1-5, RUL-P8.1-6; RUL-P8.2-13) |
| The kit | Settled by the author, 4 December 2026: the project's own thin platform (RUL-P8.2-10) |
| The dock, the loader's host or the chart library, on that part's miss | Settled by the author, 6 December 2026: vtk.js for the (r, z) views (RUL-8.02-3) |
| Phase 8's packages after the trial, their numbers, grouping and estimate | Settled by the author, 6 December 2026 (RUL-P8.3-4) |
| Whether parametric shapes come before the sketcher or in its place | The author, at `/np-plan phase 10` (BC14) |
| Whether VAL-12 to VAL-14 are Phase 11's, if the PlyAB files arrive (§7.5) | `/np-plan phase 11` (review 079, finding 6) |
| Each tool phase's and the analyte phase's gate, estimate and dependencies | Its round |
| v1.0's content and gate | Settled by the author, 28 December 2026 (RUL-p1150-6, RUL-p1150-17, RUL-p1150-21; OPN-08 closed) |
| The order of the phases from 9, and where v1.0 sits | Settled by the author, 28 December 2026 (RUL-p1150-2 to RUL-p1150-8) |
| The driver of a mixture's properties; NUM-17, NUM-34 and a regulated run's deviations (OPN-10); the cost marks of the new models | The author, at `/np-plan phase 13` |
| The drawing library of the 3D views | `/np-plan phase 16` |
| The dock, after the trial of Dockview | Settled by the author, 30 December 2026: Lumino stays (RUL-0.1202-4) |
