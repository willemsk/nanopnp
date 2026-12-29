# Software Specification — nanopnp

Open-source continuum simulation of biological nanopores (ePNP-NS)

| Field | Value |
|---|---|
| Package | `nanopnp` |
| Version | Versioned together with the code via the release tags of §2.7 (no separate specification version). Each release corresponds to this tree at its tag, and [`CHANGELOG.md`](CHANGELOG.md) records what changed at every tag |
| History | Dated author rulings and their rationales live in [`specification/history/`](specification/history/index.md); full edit history is in `git log -- SPECIFICATION.md specification/` |
| Author of record | Kherim Willems |
| Structure | ISO/IEC/IEEE 29148 (requirements), IEEE 1016 (design), IEEE 1012 (verification and validation) |

---

## How to read this specification

This file is the entry point. The specification itself is stored as the OKF bundle
[`specification/`](specification/index.md), with one file per section; this file holds the title
block, reading rules, and section maps.

- **Read the current section files by default.** They describe what holds today in the present
  tense. Every active requirement, design clause, and numerical method lives there, and
  `SPECIFICATION.md` is normative through them.
- **Read [`specification/history/`](specification/history/index.md) on demand.** It records the
  Phase 0 exit criteria and the author's dated rulings (§8.2.1 to §8.2.39) verbatim along with their
  rationales. Consult it when you need the reasoning behind a rule. The
  [decisions register](records/project/decisions.md) tracks where each ruling currently holds.
- **Development process rules** that do not belong to a specific technical clause live in §8.4
  ([`specification/08-implementation-plan/04-development-process.md`](specification/08-implementation-plan/04-development-process.md)).
- **Print any clause by identifier** with `uv run .claude/scripts/clause.py VER-62 §7.6 J8`. It
  prints the definition followed by every NOTE and ruling that references it, labelled with file and
  line numbers. Pass `--no-history` to show only the definition and its NOTEs.
- Any reference to `SPECIFICATION.md §x` refers to section `x` regardless of its file; use the map
  below to locate it.

### Authority and conventions

- **Keywords.** SHALL indicates a mandatory requirement, SHOULD a recommendation, and MAY an
  optional feature (RFC 2119). Every requirement has a unique identifier (§1.5). Withdrawn `VER-`
  rows remain in place, and their identifiers are never reused (§7.2).
- **Precedence.** This specification takes precedence over `records/plans/`, user documentation, and
  code. For physics, §4 defines and governs the model equations, supported by
  [`knowledge/01-physics-epnpns/`](knowledge/01-physics-epnpns/index.md). Where sources disagree,
  the COMSOL model report governs (§1.6), and known source errata are documented in §4.6.
- **NOTEs.** Any NOTE referencing a clause is attached to it and printed immediately after it by
  `clause.py`.
- **Units and spelling.** Units are explicit SI throughout, and prose uses British spelling (§1.5).

### Where to start, by task

| Task | Read |
|---|---|
| Implement or modify a pipeline stage | §3.2 (relevant FR), §5.2, §5.3.2, the cited PHY or NUM clauses, and §5.4 and §5.5 for the stage protocol |
| Change the case file | §5.3.1, §5.3.3, Appendix A, and [`records/plans/current.md`](records/plans/current.md) for the release in flight |
| Modify physics or a correction | §4 and [`knowledge/01-physics-epnpns/`](knowledge/01-physics-epnpns/index.md), plus §6 if the change affects discretisation or tolerances |
| Modify numerics, solver, or mesh | §6, §7.3, and the NGSolve traps in [`knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md`](knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md) |
| Write or review a test | §7.1 (tiers and test scope), §8.4.3 (naming and placement), the relevant VER or VAL row via `clause.py`, and Appendix A |
| Change the workbench | FR-31 to FR-39, QR-10, QR-16, [`docs/design/workbench.md`](docs/design/workbench.md), and §8.4.4 (`/np-gui`) |
| Plan or ship a work package | §8.1, §8.4, and [`records/plans/current.md`](records/plans/current.md) |

### Changing the specification

- Whenever a code change alters specified behaviour, update the corresponding clause in its current
  section file in the same commit.
- Record each new author ruling verbatim in a new file under `specification/history/`, add it to
  [`specification/history/index.md`](specification/history/index.md), and record where it currently
  holds in `specification/history/holds-now.yaml` (read by the decisions register; site navigation is
  generated from the index pages). If a ruling establishes a standing process rule without its own
  technical clause, also restate it in §8.4.
- Every new file in the bundle must begin with `type`, `title`, and `description` front matter and
  be listed in its directory's `index.md`.

### Section to file

| Section | File |
|---|---|
| §1 Introduction (purpose, scope, definitions, conventions, provenance) | [`specification/01-introduction.md`](specification/01-introduction.md) |
| §2 Product overview (S1–S4 scenarios, P1–P3 personas, release scope) | [`specification/02-product-overview.md`](specification/02-product-overview.md) |
| §3 Requirements (IF, FR, QR, CON; N1–N7 exclusions) | [`specification/03-requirements.md`](specification/03-requirements.md) |
| §4 Physics specification (PHY) | [`specification/04-physics.md`](specification/04-physics.md) |
| §5 Software design: introduction | [`specification/05-software-design/index.md`](specification/05-software-design/index.md) |
| §5.1 Architectural overview | [`specification/05-software-design/01-architectural-overview.md`](specification/05-software-design/01-architectural-overview.md) |
| §5.2 Pipeline stages | [`specification/05-software-design/02-pipeline-stages.md`](specification/05-software-design/02-pipeline-stages.md) |
| §5.3, §5.3.1 Data design, the case file | [`specification/05-software-design/03-1-case-file.md`](specification/05-software-design/03-1-case-file.md) |
| §5.3.2 Artefacts and interchange formats | [`specification/05-software-design/03-2-artefacts.md`](specification/05-software-design/03-2-artefacts.md) |
| §5.3.3 Provenance manifest | [`specification/05-software-design/03-3-provenance-manifest.md`](specification/05-software-design/03-3-provenance-manifest.md) |
| §5.3.4 Sweep specification and dataset | [`specification/05-software-design/03-4-sweeps.md`](specification/05-software-design/03-4-sweeps.md) |
| §5.3.5 Project folder | [`specification/05-software-design/03-5-project-folder.md`](specification/05-software-design/03-5-project-folder.md) |
| §5.4 Component design | [`specification/05-software-design/04-component-design.md`](specification/05-software-design/04-component-design.md) |
| §5.5 Extension points | [`specification/05-software-design/05-extension-points.md`](specification/05-software-design/05-extension-points.md) |
| §5.6 Architecture decisions (ADR) | [`specification/05-software-design/06-architecture-decisions.md`](specification/05-software-design/06-architecture-decisions.md) |
| §6 Numerical methods (NUM) | [`specification/06-numerics.md`](specification/06-numerics.md) |
| §7 Verification and validation: introduction | [`specification/07-verification/index.md`](specification/07-verification/index.md) |
| §7.1 Strategy and ordering, the test scope | [`specification/07-verification/01-strategy.md`](specification/07-verification/01-strategy.md) |
| §7.2 Tier 1 (VER) | [`specification/07-verification/02-tier-1.md`](specification/07-verification/02-tier-1.md) |
| §7.3 Tier 2 (VER) | [`specification/07-verification/03-tier-2.md`](specification/07-verification/03-tier-2.md) |
| §7.4 Tier 3 (VAL) | [`specification/07-verification/04-tier-3.md`](specification/07-verification/04-tier-3.md) |
| §7.5 Tier 4 (VAL) | [`specification/07-verification/05-tier-4.md`](specification/07-verification/05-tier-4.md) |
| §7.6 Continuous integration | [`specification/07-verification/06-continuous-integration.md`](specification/07-verification/06-continuous-integration.md) |
| §8 Implementation plan: introduction | [`specification/08-implementation-plan/index.md`](specification/08-implementation-plan/index.md) |
| §8.1 Phases and gates | [`specification/08-implementation-plan/01-phases-and-gates.md`](specification/08-implementation-plan/01-phases-and-gates.md) |
| §8.2 Rulings by date (stub pointing to history) | [`specification/08-implementation-plan/02-rulings.md`](specification/08-implementation-plan/02-rulings.md) |
| §8.2 Phase 0 exit criteria and §8.2.1 to §8.2.39 (dated rulings) | [`specification/history/index.md`](specification/history/index.md) |
| §8.3 Effort estimate | [`specification/08-implementation-plan/03-effort-estimate.md`](specification/08-implementation-plan/03-effort-estimate.md) |
| §8.4 Development process | [`specification/08-implementation-plan/04-development-process.md`](specification/08-implementation-plan/04-development-process.md) |
| §9 Risk register (RSK) | [`specification/09-risks.md`](specification/09-risks.md) |
| §10 Open items (OPN) | [`specification/10-open-items.md`](specification/10-open-items.md) |
| §11 Companion knowledge base | [`specification/11-companion-knowledge-base.md`](specification/11-companion-knowledge-base.md) |
| §12 References | [`specification/12-references.md`](specification/12-references.md) |
| Appendix A Requirements traceability matrix | [`specification/a-traceability-matrix.md`](specification/a-traceability-matrix.md) |
| Appendix B Reference COMSOL model settings | [`specification/b-comsol-settings.md`](specification/b-comsol-settings.md) |

### Identifier to file

| Identifier | Defined in |
|---|---|
| `FR-nn`, `QR-nn`, `CON-nn`, `IF-nn` | [`specification/03-requirements.md`](specification/03-requirements.md) |
| `PHY-nn` | [`specification/04-physics.md`](specification/04-physics.md) |
| `NUM-nn` | [`specification/06-numerics.md`](specification/06-numerics.md) |
| `VER-nn` | [`specification/07-verification/02-tier-1.md`](specification/07-verification/02-tier-1.md), [`specification/07-verification/03-tier-2.md`](specification/07-verification/03-tier-2.md) |
| `VAL-nn` | [`specification/07-verification/04-tier-3.md`](specification/07-verification/04-tier-3.md), [`specification/07-verification/05-tier-4.md`](specification/07-verification/05-tier-4.md) |
| `ADR-nn` | [`specification/05-software-design/06-architecture-decisions.md`](specification/05-software-design/06-architecture-decisions.md) |
| `RSK-nn` | [`specification/09-risks.md`](specification/09-risks.md) |
| `OPN-nn` | [`specification/10-open-items.md`](specification/10-open-items.md) |
| `S1`–`S4`, `P1`–`P3` | [`specification/02-product-overview.md`](specification/02-product-overview.md) |
| `N1`–`N7` (exclusions) | [`specification/03-requirements.md`](specification/03-requirements.md) |
| One or two letters plus a number (`A1`, `J8`, `AJ2`: rulings) | [`specification/history/index.md`](specification/history/index.md) |
| Requirement-to-test traceability | [`specification/a-traceability-matrix.md`](specification/a-traceability-matrix.md) |

Note that `S`, `P`, and `N` also prefix the dated rulings in §8.2.17, §8.2.14, and §8.2.13. Always
cite a ruling together with its section (for example, `§8.2.13 N1`); bare `S1`–`S4`, `P1`–`P3`,
and `N1`–`N7` refer to the scenarios, personas, and exclusions in §2 and §3.5.

Identifiers maintained outside the specification:
- `REV-nn` (open review items): [`records/project/review-findings.md`](records/project/review-findings.md)
- `MOD-nn` (modularity findings): [`records/project/modularity-findings.md`](records/project/modularity-findings.md)
- `WB-nn` (workbench design decisions): [`docs/design/workbench.md`](docs/design/workbench.md)
