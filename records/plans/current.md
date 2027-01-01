# Current work

Updated 1 January 2027. Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped.

## Streams

Each open stream keeps its own page (§8.4.4).

- Phases 1 to 8 **closed**, `v0.2.0` to `v0.9.0` ([Phase 8's report](phase-8/phase-8-the-workbench-rebuilt.md#end-of-phase-report)).
- Phase 15, the agent interface, **closed**, `v0.10.0` ([its report](phase-15/phase-15-the-agent-interface.md#end-of-phase-report); its merge takes the tag).
- **Re-planned 28 December 2026** ([rulings](../../specification/history/pr1150-v1-0-after-the-new-electrolyte.md)).
- **Phase 12,** validation of the published model, `v0.11`: [its page](phase-12/current.md).
- The four spikes before Phase 13 are done ([their outcomes](sessions/phases-6-to-11.md#the-order-from-phase-9-rul-p1150-2-to-rul-p1150-8); RUL-p1150-14).

## Not to be re-decided

- **Process rules** are §8.4: the reading limit is 10,000 words, logged and not policed (RUL-P7.1-6; RUL-p771-1); the
  author picks the planning model (BF1, BF9). **Three platforms at a phase's close, its pull request a draft until
  they pass; a pull request tests Linux** (AY4; AZ8; RUL-P7.1-5). **No touches target** (BL10).
- **The repository enforces a rule where it can** (BQ1). **Two doors: the author's sessions run the workflow, any
  other contributor sends code, tests and one note** (BQ2). **Up to three streams, one phase and one package each**
  (BQ3), **a standalone package apart** (RUL-p1000-2). **Versions count releases in merge order, and the repository
  tags a merge** (BQ4, BQ11). **One file per review item** (BQ5). **The generated pages build with the site** (BQ6).
  **The author alone merges and rules; `main` takes an up-to-date pull request** (BQ7). **New names cannot clash**
  (BQ9). **A conflict is repaired on the author's word** (BQ10).
- **A session may restructure code while the push gate passes** (BA7, BA14); **the more modular structure comes
  before a held number** (BL1); **a VER-62 miss is reverted or re-pinned by ruling** (G10).
- **No term names the backend or a dimension** (BL6). **The wind reads every drift** (BL5). **The log branch is a
  case key** (BL7). **One registrar for an installed package** (BL8).
- **3D is in benchmarks alone** (BL4; N4): **the flow built, the corrections not** (RUL-P6.19-1 to RUL-P6.19-3).
- **The schema and `nanopnp.PUBLIC` may change until v1.0, and are converted from it, with the project folder** (F4;
  BC20; RUL-p1150-17).
- **The front end is the project's own thin platform of run-time plugins, its maps vtk.js's, its layout the
  design document's** (RUL-P8.2-10; RUL-8.02-3; RUL-P8.3-1, RUL-P8.3-3; BC16).
- **The order** (§8.1's NOTE): **validation first; then the electrolyte, the forces, sensing, the mutator, the
  sketcher, the last validation** (RUL-p1150-3, RUL-p1150-7); **the agent interface, then figures and explainers, in
  a side lane** (RUL-p1150-4, RUL-p1150-8, RUL-p1150-9). **v1.0 follows all of it, on a release package, and waits for no data** (RUL-p1150-2, RUL-p1150-6,
  RUL-p1150-21). **Reverse design and the companion packages are an unnumbered backlog after it** (RUL-p1150-10).
- **Reactions are general, fixed sites among their species; the regulated charge is a switch off the default**
  (RUL-p1150-11, RUL-p1150-12). **The paper gets one recorded comparison and schedules nothing** (RUL-p1150-15).
- **The paper's simulation gates v0.11; the measured currents set the validated range** (RUL-P12.1-7). **JOSS at v1.0**
  (RUL-P12.1-5).
- **N1 says what the project ships and validates** (RUL-P7.1-4; RUL-p1150-11).
- **The channel axis's two limits stay** (BE1); **six guard numbers on Linux alone** (BI1, BI2).
- **An orchestrator carries a package** (BC10; BD2).

## Somebody else's

- **Verdicts at each design round** (AJ8;
  RUL-P8.3-5); **whether shapes replace the sketcher** (BC14).
- E1's ensemble legs; Read the Docs; `$NANOPNP_REFERENCE_DATA` on the nightly runner; rulings on a cycle (H6) or drift (I4).
- **OPN-04**, the mutation list; the PlyAB files (OPN-03; RUL-P12.1-4); QR-10's observer (AW2); the pH
  series of PlyAB and FraC; the installers' certificates; the spikes repository's settings (REV-p1090-1).
- **Standalone, the author's to start:** the screen items (RUL-p1150-18).

## On demand

- **Specification:** `SPECIFICATION.md`; `records/project/decisions.md`. **Amendments:** `phase-6/phase-6-record.md`.
- **Workflow:** `.claude/workflow/core.md`, `.claude/skills/np-*/`.
- **Workbench:** `docs/design/workbench.md`.
- **Code:** `docs/project/architecture-survey.md`; `docs/project/ground-up-review.md`.

## Handoff Rules

A stream's page, `phase-<n>/current.md`, holds its In brief and its Position: planning or finishing one of its
packages replaces both, and only that stream's packages edit it. At most 500 words; an In brief of at most 250 (no
backticks or identifiers) ending in **Your call**. This page holds one line per open stream, its phase, series and page
alone, which a phase plan adds and its close removes, and the sections that rarely change, at most 700 words. Measurements stay in their records.
