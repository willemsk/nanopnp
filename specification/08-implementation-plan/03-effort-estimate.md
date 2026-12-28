---
type: Specification
title: "8.3 Effort estimate"
description: "Estimates the work to the validated release in sessions, agent hours and the author's touches, from the measured cost of comparable packages."
---

### 8.3 Effort estimate

The work is done by agents in Claude Code, and its cost is stated in three units (§8.2.37 AM10):

- **sessions**, the context windows it takes, each ended by a compaction the author runs. A package
  takes at least four: its plan, the plan's review, its implementation and its shipping, and one more
  for each compaction checkpoint of its implementation. A package that `/np-carry` carries is one
  session and its helpers (§8.4.4; §8.2.53 BC10);
- **agent hours**, the hours an agent works on it, waits for the gate and CI included and waits for
  the author excluded; a carried package's hours run over its main session and its helpers as one
  timeline (§8.4.5);
- **the author's touches**, each time the author acts: a command, a compaction, a question round, a
  verdict, an approval, a merge or a tag.

The calendar follows from when the author returns and is not estimated. An estimate is taken from
the measured cost of comparable packages, which `.claude/scripts/usage.py` reads from each session's
transcript (§8.4.5; AM11), never from a developer's days. Measured from the first commit to the
last on `main`, waits for the author included, Phase 5's library steps WP5.03 to WP5.06 took 1 to 3
hours each, and WP5.07, WP5.08 and WP5.10, which add a mechanism, a screen or the rules, 7 to 11.

Estimate to the validated release (v0.13, Phase 12; §8.2.5 E2, §8.2.6 F1; §8.2.49 AY1, AY2; §8.2.51 BA5), from 24 November
2026, after the rulings on the ground-up review (§8.2.53). Phase 5's last thirteen packages were estimated on 9 November at about 74 sessions,
66 to 132 agent hours and 122 touches (AM12), and its measured packages give the rates: a text or clean-up package
about 5 sessions, 3 to 6 agent hours and 8 touches, and a shell package about 6 sessions, 6 to 12 agent hours and 10
touches. Each phase's own round estimates it again. The rates are those of before the orchestrator (§8.2.53
BC10). The three packages carried since measured 1 session each, 1.2 to 3.3 agent hours and 2 to 5 touches; no target
is set for the author's touches, and each package reports its own (§8.2.62 BL10):

| Work | Sessions | Agent hours | Touches |
|---|---|---|---|
| Phase 6, the cleanup and the kernel, after WP6.04: the orchestrator (5 sessions, 3 to 6 agent hours, 8 touches); the axis package (4, 2 to 4, 6); the numbers stored for the switches off their default (3, 2 to 3, 4); the kernel's design (5, 3 to 6, 8); the kernel in three packages, from the prototype's measure (9, 8 to 16, 15); VER-13 and VER-17 solved in 3D in three packages, the flow in 3D priced, its machine time not yet measured (9, 8 to 15, 15); NUM-22's iterative fallback, after the direct solve missed its marks in 3D (3, 3 to 6, 5); the installed packages (3, 2 to 3, 4); the flow in 3D, one carried package (1, 3 to 5, 6); the close (3, 2 to 3, 4) (§8.2.51 BA8; §8.2.53 BC1 to BC5, BC7, BC10; §8.2.62 BL3, BL4, BL6; §8.2.64 BN1; RUL-P6.19-1) | 45 | 36 to 67 | 75 |
| Phase 7, the library's foundations, estimated again at its plan on 30 November 2026 (RUL-P7.1-3), and amended on 2 December 2026 by one package, 1 session, 1.5 to 2 agent hours and 4 touches (RUL-P7.2-1): seventeen packages and the close, each carried, at the measured rate of Phase 6's carried packages (1 session, 1 to 4 agent hours and 2 to 7 touches), with the plan and its amendments; and 3 to 5 machine hours on four cores for the comparison at its close (RUL-P7.1-7). §8.2.53 BC7 estimated 68 sessions, 56 to 111 agent hours and 108 touches at the rates of before the orchestrator (§8.2.49 AY1, AY3, AY4, AY6; §8.2.50 AZ4; §8.2.51 BA4; §8.2.53 BC7 to BC9, BC21, BC22) | 21 | 37 to 72 | 104 |
| Phase 8, the workbench rebuilt, estimated again at its second amendment on 6 December 2026 (RUL-P8.3-4): the kit's trial and the alternative measured, delivered and carried, measured at 2 sessions, 9.4 agent hours and 14 touches; then sixteen packages and the close, each carried, from those two packages' rate and Phase 7's, 3.2 agent hours and 6 touches a package: the three foundations 5 to 11 agent hours each, a suite's move 3 to 9, the tree of results and the composer's tool, each with a design round, 6 to 12, and the others 2 to 9, with this amendment and its review. Before it, about 14 packages at the shell rate measured on NiceGUI were estimated at 85 sessions, 85 to 170 agent hours and 140 touches (RUL-P8.1-9; §8.2.47 AW1; §8.2.53 BC6, BC13). Amended on 13 December 2026 by the workbench audit (RUL-P8.4-11): ten more packages, the frame tightened and made robust at 2 to 3 sessions, 12 to 20 agent hours and 8 touches, and nine at the measured rate of WP8.04 to WP8.11's carried packages, 1 to 2 sessions, 6 to 12 agent hours and about 7 touches each; the tree of results, the structure's layers and the performance package grown by about 1.5 sessions, 6 to 14 agent hours and 3 touches; and this amendment, 1 session, about 4 agent hours and 8 touches; about 18.5 sessions more in all, the nine at about 1.5 sessions each as WP8.05 to WP8.08 measured, corrected at the amendment's review (RUL-P8.4-17). Amended on 17 December 2026 (RUL-P8.5-1): one more package, 1 to 2 sessions, 8 to 14 agent hours and 3 touches. Amended on 21 December 2026 (RUL-P8.6-2): two more packages from the design round on the project tree and the library, the library of models at about 2 sessions, 8 to 16 agent hours and 6 touches and its screens at about 3 sessions, 16 to 30 agent hours and 12 touches, the frame's rate; and this amendment, 1 session, about 4 agent hours and 8 touches | 47 | 191 to 349 | 254 |
| Phases 9 and 10, the structural mutator with fractional protonation and the sensitivity to each atomic charge, and the sketcher, estimated at this round from Phase 8's measured rate (RUL-p1144-5): about eight packages for Phase 9, the mutator, fractional protonation, the sensitivity map whose cost `fd-10` measured at about 0.8 of a solve for three quantities, and the structure pipeline's loose ends; about five for Phase 10, the sketcher with the parametric shapes its round rules on (§8.2.53 BC14). Each round estimates it again (§8.2.17 S7; §8.2.49 AY2; §8.2.51 BA1, BA9) | 23 | 106 | 151 |
| Phase 11, the analyte forces: about four packages, re-estimated at this round from Phase 8's measured rate (RUL-p1144-5); §8.2.51 BA5 estimated 20 sessions, 12 to 24 agent hours and 32 touches at the text and clean-up rate, until its round estimates it again | 7 | 32 | 46 |
| Phase 12, the reference model validated: about four packages, the class of each run against the validated range (§8.2.53 BC19), and the machine time of its Tier 3 and Tier 4 runs (the datum below), re-estimated at this round from Phase 8's measured rate (RUL-p1144-5); §8.2.51 BA5 estimated 26 sessions, 22 to 43 agent hours and 44 touches at the rates of before the orchestrator | 7 | 32 | 46 |
| Phase 13, the agent interface, in the auxiliary stream (RUL-p1144-1, RUL-p1144-6): about three packages, the command-line skill, the server over `nanopnp.api` and its action log (FR-56) | 5 | 24 | 35 |
| Phase 14, the electrolyte, the pH and sensing (RUL-p1144-1, RUL-p1144-8 to RUL-p1144-10): about fourteen packages — the species and the reservoirs' composition with activities (FR-53), the reaction mechanism and the buffers (FR-51), the charge regulated by the local pH (FR-52), the consistent driving forces with the friction between the ions and the work item that cuts its cost of assembly, the water's flow at rest (REV-0.1127-3), the wall distance on a coarse mesh, the sensing trajectories (FR-54), and the study's workflow graph with its trajectory datasets. The friction's parameterisation is fitted from measured data, which `fd-4` showed simulation does not yet supply at 10 % | 24 | 113 | 162 |
| Phase 15, reverse design and the assistant (RUL-p1144-1): about twelve packages — the objective grammar, the parametric shape and charge form, the derivative-free optimisers, the pre-filter `fd-2b` measured, the mutagenesis funnel over FR-47, the stability guards, the in-page assistant, and the adjoint gradient `fd-1` found feasible at 0.67 of a solve | 20 | 97 | 139 |
| Phase 16, the companion packages (RUL-p1144-1, RUL-p1144-7): about ten packages over four distributions, and the machine time of whatever compute the author secures; `fd-4` measured 10.5 T4-hours for one state point of NaCl at 1 mol/kg and 72 at 0.1 mol/kg, and 85 to 98 compute units for one model's state points. No comparable package has been measured here, so the band is the widest of the table | 17 | 81 | 116 |
| Phase 17, the platform validated, which gates v1.0 (RUL-p1144-3, RUL-p1144-12): about five packages, each model, reaction and regulated-charge run measured and classed, QR-10 observed on the release candidate, and the machine time of its runs | 9 | 41 | 58 |
| The polish package of the review items with no owning phase, standalone and outside the streams (RUL-p1144-11) | 2 | 13 | 12 |

The rates above are Phase 8's measured ones (RUL-p1144-5): its 32 packages took 53 sessions, 260 agent hours and 371 touches, which is about 1.7 sessions, 8.1 agent hours and 11.6 touches a package, against the 1 session and 1 to 4 agent hours of Phase 6's first carried packages. Its plan and its four amendments took about 8 agent hours more. Summed over the rows above, the path to v1.0 is about 66 packages: roughly 114 sessions, 539 agent hours and 765 touches, and about 70 agent hours and 90 touches more for the nine phase rounds and their reviews. The calendar follows from when the author returns and is not estimated.

A ruling round, a plan and a ship session on Fable 5.2 cost about a quarter to a half more in model spend than on
Opus 5.6 (§8.2.49 AY7; RUL-p950-1); the units above do not change.

Factors making the work more tractable:

- The published results serve as the oracle (VAL-16, VAL-17); field-level reference solutions are
  used where exports exist (VAL-01 to VAL-04, not required).
- The v1 target is 2D axisymmetric and steady, so a direct sparse solve stays viable to about
  2–5 × 10⁶ DOF and MPI is off the critical path.
- The parallelism required is many independent serial solves, which is job-array dispatch rather
  than domain decomposition.
- The physics is published, validated and CC-BY-4.0: correction functions, parameters and
  implementation details are in the ESI, the thesis source and the model report.
- The final pore polygon is published and the table is in the repository (§5.2.1), so solver work
  can proceed on it as a fixture.
- The reference mesh used isotropic grading only, with no boundary layers.

Factors making the work less tractable:

- The contour to CAD to mesh handoff: a raw iso-contour of an ensemble-averaged density is a
  many-hundred-vertex polyline with sub-Ångström wiggles and near-tangential self-approaches at the
  constriction.
- Newton convergence with the corrections active, which makes `D`, `μ`, `ε` and `ϱ` functions of
  local ionic strength and wall distance.
- The desktop GUI, the largest single scope item and the strongest constraint on the backend.
- The analyte net force, a near-cancellation of two terms of about 10 pN and opposite sign.
- A single maintainer.

Throughput datum: the reference sweep of 3,675 solves (5 physics cases × 35 bias values × 21 salt
concentrations) took 41 h. A full-envelope sweep is a day-scale job.

NOTE (QR-06): the scaling claim is about *independent* workers. Processes sharing one linear-algebra
thread pool are not independent, and a scaling curve measured without the thread counts pinned per
worker (§5.3.4) reports the pool rather than the dispatch. A throughput figure SHALL likewise be
computed over the members that were actually solved, cache hits being dictionary lookups that would
otherwise report unbounded throughput for a resumed sweep.

---
