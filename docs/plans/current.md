# Current work

Updated 28 December 2026. Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped.

## Streams

Each open stream keeps its own page (§8.4.4).

- Phases 1 to 8 **closed**, `v0.2.0` to `v0.9.0` ([Phase 8's report](phase-8/phase-8-the-workbench-rebuilt.md#end-of-phase-report); its merge takes the tag).
- **Re-planned 28 December 2026** ([rulings](../../specification/history/pr1144-the-project-rescoped-to-v1-0.md)): v1.0 postponed, Phases 13 to 16 before it.
- **No stream is open.** Next: `/np-plan project review`, then `/np-plan phase 9`, `/np-plan phase 13` beside it, and `/np-plan new the review items with no owning phase` (RUL-p1144-6, RUL-p1144-11).

## Not to be re-decided

- **Process rules** are §8.4: the reading limit is 10,000 words, logged and not policed (RUL-P7.1-6; RUL-p771-1);
  the author picks the planning model (BF1, BF9). **Three platforms at a phase's close, its pull request a draft
  until they pass; a pull request tests Linux** (AY4; AZ8; RUL-P7.1-5). **No touches target** (BL10).
- **The repository enforces a rule where it can** (BQ1). **Two doors: the author's sessions run the workflow,
  any other contributor sends code, tests and one note** (BQ2). **Up to three streams, one phase and one package
  each** (BQ3), **a standalone package apart** (RUL-p1000-2). **Versions count releases in merge order, and the
  repository tags a merge** (BQ4, BQ11). **One file per review item** (BQ5). **The generated pages build with the
  site** (BQ6). **The author alone merges and rules; `main` takes an up-to-date pull request** (BQ7). **New names
  cannot clash** (BQ9). **A conflict is repaired on the author's word** (BQ10).
- **A session may restructure code while the push gate passes** (BA7, BA14); **the more modular structure comes
  before a held number** (BL1); **a VER-62 miss is reverted or re-pinned by ruling** (G10).
- **No term names the backend or a dimension** (BL6). **The wind reads every drift** (BL5). **The log branch is a
  case key** (BL7; BM1 to BM3). **One registrar for an installed package** (BL8).
- **3D is in benchmarks alone** (BL4; N4): **the flow built, the corrections not** (RUL-P6.19-1 to RUL-P6.19-3);
  **the pore coarse per push** (BP1).
- **The schema and `nanopnp.PUBLIC` may change until v1.0, and are converted from it** (F4; BC20).
- **The front end is the project's own thin platform of run-time plugins, its maps vtk.js's, built into a
  release's package, its interface documented, its layout the design document's** (RUL-P8.2-10; RUL-8.02-3;
  RUL-P8.3-1, RUL-P8.3-3, RUL-P8.3-6; BC16).
- **v1.0 postponed; Waves 0 to 3 are Phases 13 to 16 in front of it**: the agent interface, the electrolyte
  with its chemistry and sensing, reverse design, the companion packages (RUL-p1144-1, RUL-p1144-2).
  **Validation twice**, the reference model at Phase 12, the platform at Phase 17, which gates v1.0 (RUL-p1144-3,
  RUL-p1144-4). **v1.0's content and gate defined** (RUL-p1144-12). **A companion package's gate is the package,
  not its rented runs** (RUL-p1144-7). **The paper stays in spikes** (RUL-p1144-14). **No second dock**
  (RUL-p1144-13).
- **N1 says what the project ships and validates** (RUL-P7.1-4; RUL-p1144-8).
- **The channel axis's two limits stay** (BE1); **six guard numbers on Linux alone** (BI1, BI2).
- **An orchestrator carries a package** (BC10; BD2).

## Somebody else's

- **The paper's figure data** (D6; BC8); **verdicts at each design round** (AJ8; RUL-P8.3-5); **whether shapes
  replace the sketcher** (BC14).
- E1's ensemble legs; Read the Docs; `$NANOPNP_REFERENCE_DATA` on the nightly runner; rulings on a cycle (H6) or drift (I4).
- **OPN-04**, the mutation list; the customised PDB2PQR (BA9); the PlyAB files
  (OPN-03); a second pore's data (BC19); QR-10's observer (AW2). **From the re-plan:** the measured ClyA currents and
  charge frames, for the paper's spikes; the PlyAB and FraC pH series, for Phases 14 and 17; compute for Phase 16;
  the spikes repository's settings (REV-p1090-1).

## On demand

- **Specification:** `SPECIFICATION.md`; `docs/project/decisions.md`.
- **Workflow:** `.claude/workflow/core.md`, `.claude/skills/np-*/`.
- **Workbench:** `docs/design/workbench.md`.
- **Code:** `docs/project/architecture-survey.md`; `docs/project/ground-up-review.md`.

## Handoff Rules

A stream's page, `phase-<n>/current.md`, holds its In brief and its Position: planning or finishing one of its
packages replaces both, and only that stream's packages edit it. At most 500 words; an In brief of at most 250 (no
backticks or identifiers) ending in **Your call**. This page holds one line per open stream, its phase, series and page
alone, which a phase plan adds and its close removes, and the sections that rarely change, at most 700 words. Measurements stay in their records.
