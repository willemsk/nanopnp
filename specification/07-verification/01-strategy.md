---
type: Specification
title: "7.1 Strategy and ordering"
description: "Sets out the verification strategy: the four test tiers, their runtimes, frequencies and roles in the phase gates."
---

### 7.1 Strategy and ordering

| Tier | Content | Runtime | Frequency | Role |
|---|---|---|---|---|
| 1 | Unit and property tests (§7.2) | seconds | every push | Acceptance gate for Phases 0 and 1 |
| 2 | Analytic benchmarks (§7.3) | minutes | every push; the walks nightly (§7.6) | Acceptance gate for Phases 0 and 1 |
| 3 | Cross-implementation comparison (§7.4) | hours | nightly and on demand, once Tier 2 passes | Recorded, not gated, until §7.4 preconditions hold; VAL-16 and VAL-17 gate a release from WP12.03 |
| 4 | Experimental reproduction (§7.5) | hours | before a tagged release | Sets the validated range of FR-49; a miss is reported and gates no release, but for VAL-10 (RUL-P12.1-7) |

Tiers 1 and 2 are the acceptance gate for Phases 0 and 1. Tier 3 runs only after Tier 2 passes.
A release passes on its agreement with the published simulation (VAL-10, VAL-16, VAL-17), which shows that the code
solves the published model; Tier 4 says where that model agrees with experiment (RUL-P12.1-7).

NOTE (the browser suite; RUL-8.30-4; from WP8.30): the tests that drive the workbench in a browser,
and their helpers, are a suite of their own outside the tiers, in `tests/gui/`, which marks each of
its tests `gui` by its directory as a tier's directory marks its tier. `uv run pytest` runs the
suite with Tiers 1 and 2, and CI runs it on every pull request that is ready, in its browser legs
(§7.6); the push gate never runs it. A `VER-` row whose browser half is in the suite keeps its server half in Tier 1,
and Tier 1 holds no test that takes a browser.

NOTE (the component tests; RUL-0.1015-1; from WP0.1015): a component test draws one view, or the whole page, in a real
headless Chromium over answers recorded from the workbench's server, with no server running. The component tests
stand in `web/tests/`, outside the tiers and the browser suite, and `uv run just web-test` runs them. A test of the
workbench stands in the browser suite only where its claim needs the page and the server together: every tool of a
state drawn from live answers; one edit and one build per suite, followed to the file or the store; what outlives a
page, as a reload, a second tab, a restart, a cut stream or a rebuild; an installed plugin, the console, Comment
Mode and the QA agent; a file the server renders; and the window's picture against the browser's own. Any other claim
about the page is a component test's, and any other about the server a Tier 1 test's. So a `VER-` row's claim about
the page may be checked over the recorded answers of the state the row names, its server half in Tier 1, and VER-122
holds those answers to the server's, and each write a component test sends to what the server takes. A component test
that takes over 3 s in a run of them all on four cores carries the tag `ci`, which leaves it out of the push gate and to
CI (§7.6; RUL-0.1015-4). The documentation's explainers (`docs/javascripts/explainers/`) are drawn by component tests
too, in `web/tests/explainers/`, over the index and the maps of one small study that `uv run just web-answers explainers`
solves and records; VER-132's Tier 1 file holds that index to what the exporter writes.

NOTE (the test scope; §8.2.13 N1, N3; in force: §8.4.3): a test is written only for code that could silently give a
wrong answer or that drives a core mechanism: physics and numerics, content hashing and cache keys,
the store, case resolution, the stage walk and cancellation, warm start, reproducibility, the
manifest's deviations, the solution state and the number-stability goldens, and the licence and
architecture guards (CON-10, CON-12, VER-61, VER-65, VER-79, a module importing no backend). A refusal is
tested only where it is a numerical or physical gate. Each entry point keeps a thin smoke test. A
`VER-` or `VAL-` row outside that scope stays normative and is verified at review; a row that says
so in its text is not discharged by a test, and no test is added to discharge it. Deleting a test
outside the scope is allowed; no tolerance is slackened and no test inside it weakened.

Rationale: an analytic test localises an error to a single term, so a Debye–Hückel failure points
at the axis condition or the r-weighted Poisson form and an MMS failure at the hoop-strain term. A
whole-model comparison localises nothing, so a per-cent-level discrepancy found first offers no
route to a cause and invites adjusting the solver until the number matches.

NOTE (Tier-3 reference files are named, not vendored): the archived golden files Tier 3 compares
against are too large to carry in the repository — the delivered ClyA charge table alone is 77 MB
of text — and no lossy reduction of one is a fair reference: cropping the ClyA table at a
`10⁻⁶` relative threshold still costs 28 MB, and subsampling it by four moves its planar integral
by 1.5 %, which is fifteen times QR-03's budget. The archive SHALL therefore be located by the
environment variable `NANOPNP_REFERENCE_DATA`, naming a directory of files by name, and a Tier-3
test whose file is absent SHALL **skip** rather than fail: Tier 3 is recorded and not gated, so an
unavailable reference is missing evidence, not a defect. Tier 1 and Tier 2 SHALL NOT read the
archive, so the push gate is unaffected by whether it is present.

NOTE (the reference files that are committed; RUL-P12.1-2; RUL-12.02-2, RUL-12.02-6, RUL-12.02-7; from WP12.02): the
paper's tables, the measured currents and one charge file made from the 50 charge frames are small, and SHALL be kept in
the repository with their source, unit and sign, so that VAL-07, VAL-08, VAL-10 and the gated legs of VAL-16 and VAL-17
run on any machine and never skip for a missing file. ClyA-AS's stand in `data/reference/clya-as/`, under the program's
own licence, with a page that asks a reader to cite the paper; their `index.yaml` holds each file's source, digests,
units and signs, and a file that departs from it is refused (VER-156). The measured currents name who collected and who
analysed them. The charge file SHALL be shown, once, to give the charge and the current that the frames give, within
bounds registered before the comparison. It was, on 31 December 2026, at 0.05 M and +50 mV: the current moves by 1.3 ×
10⁻⁵ against a bound of 2 × 10⁻⁴, the water flow by 2.1 × 10⁻⁵ against 5 × 10⁻⁴, and the charge below each of 12 heights
by at most 1.9 × 10⁻⁵ of the whole against 10⁻³ (`docs/project/clya-charge-file.json`). The frames, the trajectory and
the reference model's full maps stay in the archive. From WP12.05 PlyAB's small files are kept the same way: its
measured currents, the reference model's currents and outline, and one charge file for each variant (RUL-P12.1-11). Its
atomic structures stay in the archive.
