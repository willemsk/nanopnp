---
type: Specification
title: "8.3 Effort estimate"
description: "Estimates the work to v1.0 in sessions, agent hours and the author's touches, from the measured cost of comparable packages."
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

Estimate to v1.0. The rows of Phases 6 to 8 are those of 24 November 2026, after the rulings on the ground-up review
(§8.2.53), each estimated again at its own round; the rows from Phase 9 are those of the project re-plan of 28 December
2026 (RUL-p1150-23). Phase 5's last thirteen packages were estimated on 9 November at about 74 sessions,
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
| Phase 12, validation of the published model, built first (RUL-p1150-3), estimated again at its plan on 29 December 2026 (RUL-P12.1-8): seven packages and the close at Phase 8's rate, 14 sessions, 65 agent hours and 93 touches, PlyAB among them (RUL-P12.1-4); and by the session's judgement about 6 agent hours for the HOLE cross-check and the spline (RUL-P12.1-9). Its machine time is about 10 to 20 hours, a rough figure from WP7.17's 1.6 hours for 27 points and a mesh ladder on 24 cores | 14 | 71 | 93 |
| Phase 13, the electrolyte, the pH and the reactions: about sixteen packages, eleven for the species, the two models, the reactions among dissolved species, the buffers and the regulated charge, two for fractional protonation and the sensitivity to each atomic charge, moved from Phase 9 (§8.2.51 BA9; §8.2.53 BC17), two for the fixed sites (RUL-p1150-11) and one for a typed rate law (RUL-p1150-20); and 3 to 5 machine hours on four cores for the comparison at its close (RUL-p1150-15) | 27 | 130 | 186 |
| Phase 11, the analyte forces: about five packages, one of them the analyte's regulated charge (§8.2.51 BA5; RUL-p1150-12) | 9 | 41 | 58 |
| Phase 14, sensing: about three packages (RUL-p1150-5) | 5 | 24 | 35 |
| Phase 9, the structural mutator: about six packages, without fractional protonation and the sensitivity (§8.2.17 S7; §8.2.51 BA1) | 10 | 49 | 70 |
| Phase 10, the sketcher: about seven packages, two of them the pore that no structure defines (§8.2.53 BC14; RUL-p1150-20) | 12 | 57 | 81 |
| Phase 17, the last validation: about six packages, two of them the installers (RUL-p1150-6, RUL-p1150-20), and the machine time of its runs; then the release package that takes v1.0, 2 sessions, 8 agent hours and 12 touches, with QR-10's trial (RUL-p1150-21); and about 4 agent hours for the JOSS paper, moved from Phase 12 (RUL-P12.1-5) | 12 | 61 | 82 |
| Phase 15, the agent interface, in the side lane, estimated again at its plan on 29 December 2026 (RUL-P15.1-4): six packages at Phase 8's rate, 10 sessions, 49 agent hours and 70 touches; and what the round's rulings add, by the session's judgement: the notebook 1, 5 and 6 (RUL-P15.1-2), the trial of twelve tasks 1, 5 and 2 (RUL-P15.1-3), the approval in the workbench 1, 5 and 8 (RUL-P15.1-5), and about 6 agent hours for the second limit, the second format, the list of what was sent and the deletions (RUL-P15.1-6, RUL-P15.1-7, RUL-P15.1-10, RUL-P15.1-11) | 13 | 70 | 86 |
| Phase 16, figures and explainers, in the side lane: about eight packages, one of them the publishing of a sweep (RUL-p1150-9, RUL-p1150-20) | 14 | 65 | 93 |

From Phase 9 every row is its package count times the rate Phase 8 measured over its 32 carried packages:
53 sessions, 260 agent hours and 371 touches, which is 1.7 sessions, 8.1 agent hours and 11.6 touches a package (its
end-of-phase report), with what a round's rulings added in the rows of Phases 12, 15 and 17. No row is a measure of its own kind of work, and each phase's round estimates it again. The two
lanes hold about 66 packages to v1.0, 52 in the main line with the release package and 14 in the side lane: 112
sessions, 535 agent hours and 766 touches at that rate, where the rows, each rounded and three with their additions,
sum to 116, 568 and 784. The nine phase rounds add about 72 agent hours and 144 touches, each at twice an amendment's
measured 4 agent hours and 8 touches, for the round and its review. Three standalone packages belong to no phase (§8.1's
NOTE on the order): the screen items, the development records and the trial of Dockview, 3 to 4 packages, 5 to 7
sessions, 24 to 32 agent hours and 35 to 46 touches. WP0.1151 stands beside them: 4 sessions, 21 to 31 agent hours and
25 touches, from WP0.1127's measured 12.7 agent hours for a stack of five parts. The four spikes of RUL-p1150-14 are not
estimated, no spike's cost having been measured here. The work after v1.0 carries no estimate (RUL-p1150-10).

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
