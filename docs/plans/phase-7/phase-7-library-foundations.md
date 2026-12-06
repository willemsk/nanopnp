# Phase 7 (The library's foundations): one results side, the equations as written, and proofs a reader can open

**Status: in progress. Delivered: WP7.01, WP7.02, WP7.03, WP7.04, WP7.05, WP7.06, WP7.07, WP7.08, WP7.09, WP7.10, WP7.11, WP7.12, WP7.13, WP7.14, WP7.15, WP7.16, WP7.18. Seventeen packages and a close, sixteen planned on 30 November 2026 by Fable 5.2 at high effort (RUL-P7.1-1 to RUL-P7.1-9); WP7.01's entry amended on 1 December 2026 (RUL-7.01-1 to RUL-7.01-4), WP7.05's on 2 December 2026 (RUL-7.05-1 to RUL-7.05-5), and WP7.18 added that day (RUL-7.05-4; RUL-P7.2-1; [the record](phase-7-record.md)) and its entry amended at its plan (RUL-7.18-1, RUL-7.18-2), and WP7.06's on 3 December 2026 (RUL-7.06-1, RUL-7.06-2), and WP7.07's that day (RUL-7.07-1), and WP7.08's at its plan that day (RUL-7.08-1 to RUL-7.08-4), and WP7.09's at its plan that day (RUL-7.09-1 to RUL-7.09-3), and WP7.10's at its plan on 4 December 2026 (RUL-7.10-1 to RUL-7.10-3), and WP7.11's at its plan that day (RUL-7.11-1 to RUL-7.11-3), and WP7.12's at its plan that day (RUL-7.12-1 to RUL-7.12-3), and WP7.16's at its plan on 5 December 2026 (RUL-7.16-1 to RUL-7.16-3) and at its build that day (RUL-7.16-4, RUL-7.16-5), and WP7.17's at its plan that day and the next (RUL-7.17-1 to RUL-7.17-5). Release: v0.8 (`v0.8.0`).**

## In brief

**What changes.** Phase 7 rebuilds the library's foundations in seventeen small steps and releases them as version
0.8. A user will notice: refusals that say which line of the case file is wrong; maps, cuts and probes that show
the solved field exactly; two equations brought in line with the written model, which moves the stored numbers
once; reservoirs of unequal concentration, with the reversal potential; exported fields; a page showing
each term's proof; an error bar from finer meshes; three more ways for an outside
package to extend the program; your own names for the solved fields; and, last, a faster solve. Python 3.11 is no
longer supported. The workbench looks the same, but for a table of those names.

**Cost.** About 21 sessions, 37 to 72 agent hours and 104 times you act, mostly merges, and three to five
machine hours to compare with the paper. A project saved by version 0.7 opens without its runs.

**What could go wrong.** A restructure could move a number silently: thirteen stored runs are compared after every
package. The equations package and the continuation trial may move them on purpose; each is reviewed alone. A
dependency update moves them a thousandth at most. A missed pass mark stops its package and comes to you.

**Your call.** By the close: the paper's figure data. *Recommendation:* send it;
without it the table holds only the values in the paper's text.

## Context

`SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are this round's, RUL-P7.1-1 to
RUL-P7.1-9 ([the record](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md)), on
§8.2.49 to §8.2.53 (AY, AZ, BA, BC), and RUL-P7.2-1
([the first amendment](../../../specification/history/phase-7.2-a-fields-name-set-in-the-physics-model.md)). The [architecture survey](../../project/architecture-survey.md) names the
restructure's steps R1 to R10; [the input note](../sessions/phases-6-to-11.md) gathered the content.

Phase 7 answers one question: **does the library hold one results side, the model's equations as §4 writes them
and a proof for each term, before the workbench is rebuilt on it?** Its gate is §8.1's.

True of the codebase today:

- **No error has a common base.** `core/errors.py` holds `EXIT_CODES`, keyed by a class's path as a string, and
  `classify`; about 70 classes derive from `ValueError`, `RuntimeError` and others, about 450 `raise` sites in
  110 modules name a built-in class, and no error carries its case path or file.
- **A run record has no type.** `pipeline/run.py` `read_run` parses `run.json` as raw JSON, and seven readers
  do the same.
- **A field is read linearly on a cell split in four.** `post/fields.py` `field_at` does so (REV-270);
  `post/export.py` `SolutionFields` holds no order, and `sampled_fields` exponentiates `ln c` at the nodes.
- **The shell computes numbers.** `gui/render.py` `render_charge_elements` integrates element means, and
  `gui/charge.py` and `gui/web/analysis.py` hold block means and a colour scale.
- **Three shipped terms state no analytic case** in `physics/coupled.py` `COUPLED_TERMS`: Variable density,
  Dielectric decrement and Dielectric-gradient force (REV-6.17-2).
- **The reservoirs share one concentration.** `io/case.py` has one `electrolyte.concentration_M`, and
  `mesh/primitives.py` `CoupledBoundaries` sets one value on `cis|trans`.
- **The corrections ride six rungs.** `solve/continuation.py` `default_ladder` switches them on at 0.05 M.

Risks: none is retired. WP7.13 gives RSK-09 this project's own mesh error; WP7.16's measure at 10⁶ unknowns is data
for RSK-10; WP7.15 tests RSK-01's mitigation.

Excluded: the results file and the tree of results, Phase 8 (RUL-P7.1-1); the suites' own words, Phase 8's polish
pass (AZ3); shapes the project ships itself, Phase 10's round (BC14); a converter of old run records (AZ5); a
backend swap (Z6); the gated comparison with the paper, Phase 12 (BC8); a rename of the kernel's
electrolyte-specific names (RUL-P7.1-4).

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| Order | Python 3.12, the error base, the results side, the library's shape, the entry points, the equations, the reservoirs, the proofs, the refusals, the trial, the speed-up | Each step is reviewed alone, on numbers nothing else has moved (RUL-P7.1-3; BA4; AY3) |
| The results file | Phase 8's, with the tree | Its design round is open (RUL-P7.1-1) |
| An installed package | Three more doors: a pore shape, a charge form, a stage | The author's ruling, against the recommendation (RUL-P7.1-2) |
| A moved number | Two packages may re-pin, WP7.09 once and WP7.15 on a full pass; a dependency update re-pins within 10⁻³ of the old pin, in WP7.01 and after it | AY6; BC24; RUL-7.01-4 |
| N1 | What the project ships and validates | RUL-P7.1-4 |
| A missed new criterion | Fixed, or put to the author before the merge | RUL-P7.1-8 |
| The comparison | Three concentrations, in the close's session | RUL-P7.1-7 |

## Conventions established by earlier phases

- **A VER-62 miss is reverted, or re-pinned by ruling** (G10); **a moved edge edits `modularity-layering.yaml`**
  (VER-61); **a session may restructure while the push gate passes** (BA7).
- **A deviation from the validated model is a switch, default off** (`.claude/rules/physics-numerics.md`).
- **The schema and `nanopnp.PUBLIC` may change until v1.0**, each break in `changelog.d/` with its migration (F4);
  **no run record is converted** (AZ5).
- **A cost is fixed after it is measured against a threshold registered first** (M2; AZ6).
- **Each refusal a package adds is written once, on the base, in the plain style** (AZ3; FR-35's NOTE).

## Work packages

Each package is carried (`/np-carry wp <n>`), takes `v0.8.0-alpha.N` in merge order, and claims its proposed
clauses in its plan, numbered on from VER-88. They are built in the order below; WP7.18, added later, keeps the
last number. No other stream is open, so no package waits on one.

### WP7.01 — delivered

| Package | Live |
|---|---|
| [WP7.01](wp7.01-python-312-ci-and-dependencies.md), Python 3.12, the CI pipeline and the dependencies (QR-09; §2.6; §7.6; VER-62; VER-80; BC22; RUL-P7.1-9; RUL-7.01-1 to RUL-7.01-4), 1 December 2026 | Python 3.12 to 3.14; every lower bound the locked version. A dependency update re-pins by the fold's `--update` within 10⁻³ of the old pin, its pull request listing each walk's move (`CONTRIBUTING.md`, *Updating a dependency*); NGSolve 6.2.2608 re-pinned the thirteen, the largest drift 1.179 × 10⁻⁴; `2wcd-charged` holds one mesh |

### WP7.02 — delivered

| Package | Live |
|---|---|
| [WP7.02](wp7.02-the-error-base.md), the error base (AZ3; IF-02; VER-32; VER-70; VER-88; RUL-7.02-1, RUL-7.02-2; REV-254 and REV-242 in part), 2 December 2026 | Every error class on `NanopnpError` alone, declaring `exit_code`; a built-in raise a `BUILTIN_RAISES` row; a raise naming a case field passes `case_paths`; a catch names the own class (VER-88). WP7.14 rewords the refusals |

### WP7.03 — delivered

| Package | Live |
|---|---|
| [WP7.03](wp7.03-the-run-record-and-the-quantity-catalogue.md), the run record and the quantity catalogue (R1, R2; AZ5; FR-25; IF-02; VER-89; VER-90; RUL-7.03-1), 2 December 2026 | `run.json` is read by `io.runs.read_record` alone, under `nanopnp/run/v0.8`, an earlier schema refused, an exempt use a `RECORD_USE_EXEMPT` row (VER-89); a change of the record's keys takes a new schema; a key's unit is a row of `core.quantities.UNITS` (VER-90). WP7.04 adds the fields' order and branch; Phase 8 the run labels and the results file |

### WP7.04 — delivered

| Package | Live |
|---|---|
| [WP7.04](wp7.04-the-fields.md), the fields (R3; AZ2; AZ5; FR-30; FR-32; VER-91; RUL-7.04-1; REV-270), 2 December 2026 | A view reads a field through `post.fields.field_at` or `Located`, by the cell's basis, never on the split; a node set's cells hold six nodes or ten; `<run>/fields.npz` is written by `pipeline.run.write_fields` under `nanopnp/solved-fields/v0.8`, and a change of its header takes a new schema. WP7.05 evaluates the definitions on `Located`; WP7.11 exports from the file (REV-7.04-1) |

### WP7.05 — delivered

| Package | Live |
|---|---|
| [WP7.05](wp7.05-the-definitions.md), the definitions (R4; AG2; FR-32; FR-39; VER-92; RUL-7.05-1 to RUL-7.05-5), 2 December 2026 | One walk over an expression's tree, `io.expressions.walk`, serves a case's variables and the definitions, the arithmetic in its `ops`; a definition is checked once from its names' units and evaluated on `Located` points, NaN where no value is finite. A field's symbol is made by `post.definitions.symbol` alone, which WP7.18 sets from the physics model. `j_<species>_A_m2` is sampled with the fields and read by no current (NUM-23); its error at a wall is estimated by WP7.11 (REV-7.05-1). `api.results.RunData` reads a run's folder; Phase 8's tree evaluates on `Definitions.at` |

### WP7.18 — delivered

| Package | Live |
|---|---|
| [WP7.18](wp7.18-a-fields-name-in-the-physics-model.md), a field's name in the physics model (FR-32; FR-39; IF-03; VER-47; VER-71; VER-93; RUL-7.05-4; RUL-P7.2-1; RUL-7.18-1, RUL-7.18-2), 2 December 2026 | `physics.names` keys no stage: `CaseArtefact` leaves it out, and a run folder's key adds a table not empty. A formula reads a field by `post.definitions.field_names` over `post.export.field_keys`, which `pipeline/checks.py:check_names` runs at resolution; `RunData.definitions(names=...)` reads a run in another's names. `nanopnp/case/v0.8` and `nanopnp/physics-model/v0.8`; a `v0.6` file reads as its upgrade. A leaf checked alone honours its field's constraints (`case_paths.FieldReference.constraints`). A map's labels by the names are Phase 8's (REV-7.18-1) |

### WP7.06 — delivered

| Package | Live |
|---|---|
| [WP7.06](wp7.06-the-shells-numbers-into-the-library.md), the shell's numbers into the library (QR-13; VER-44; VER-60; RUL-7.06-1, RUL-7.06-2), 3 December 2026 | A number a view shows is computed in the library, beside the data it reads, with a Tier 1 test that imports no `gui` module; the shell draws it. `post.deployed` and `post.scenes` hold the deployed coefficient, its element means and the data of a 3D scene; a quality bar counts `mesh.quality.in_band`'s members; a charge's colour scale and a field map's keep their two rules (`plot.data.colour_scale`, `map_scale`) until Phase 8's design round. `gui` imports no `numerics` and stays in VER-65's set through `gui/web/selftest.py`. The render child's 3D charge scene, which no screen asked for, goes (REV-7.06-1) |

### WP7.07 — delivered

| Package | Live |
|---|---|
| [WP7.07](wp7.07-the-librarys-shape.md), the library's shape (R6 to R8, R10; QR-14; FR-25; FR-27; VER-64; VER-93; MOD-08; RUL-7.07-1 to RUL-7.07-4; REV-7.18-2), 3 December 2026 | `Project` reaches six parts, `models`, `studies`, `runs`, `inputs`, `storage` and `window`, in `api/project/`, no part importing the package; a script calls a part. A stage reads only what it is handed and builds no upstream stage; `Session.inputs` hands it what the walk does. A registry is a `core.registry.Registry` naming its door and case paths; one a case names joins `pipeline.checks.REGISTRIES`, which the case check and the manifest's extensions read. WP7.08's three doors take this shape. An output states the record keys it writes, and resolution reserves their symbols from `physics.names`. `Registrar.API_VERSION` is 0 until v1.0, each break listed in the release notes; a stage of one's own writes `nanopnp/stage/<name>/v0.8` |

### WP7.08 — delivered

| Package | Live |
|---|---|
| [WP7.08](wp7.08-the-entry-points.md), the entry points (FR-09; FR-25; FR-27; QR-08; QR-14; VER-94; RUL-7.08-1 to RUL-7.08-4; REV-6.17-1; REV-6.17-3), 3 December 2026 | A pore shape is a `geometry.shapes.PORE_SHAPES` entry, an outline or a drawing, its numbers keys of `geometry.pore` checked at resolution; a cylinder's case hash and region key are held. A charge form is a case's `inputs.charge.form`; a document naming an installed form is refused. An installed stage walks after the pipeline's own and before a session's, keying only its artefact. The manifest names each extension; a reproduction reports a moved one, compares no artefact hash then, and refuses an absent one. `API_VERSION` stays 0 |

### WP7.09 — delivered

| Package | Live |
|---|---|
| [WP7.09](wp7.09-the-models-open-terms.md), the model's open terms (PHY-07; PHY-20; PHY-23; NUM-04; NUM-28; VER-18; VER-22; VER-62; VER-80; RUL-7.09-1 to RUL-7.09-3; REV-223; REV-224; REV-230; REV-255; REV-257), 3 December 2026 | `physics.density_continuity` stays off until Phase 12 rules the continuity row; its measured move is NUM-04's NOTE. `F^em` subtracts the pore charge's work. `ε_p` is continuous in the electrolyte; the solve's algorithm revision is 2. WP7.12 inherits VER-18's varying-density solution (D6) |

### WP7.10 — delivered

| Package | Live |
|---|---|
| [WP7.10](wp7.10-unequal-reservoirs.md), unequal reservoirs (FR-48; PHY-09; NUM-18; NUM-26; NUM-27; NUM-30; VER-95; RUL-7.10-1 to RUL-7.10-3), 4 December 2026 | `electrolyte.trans_concentration_M` is a deviation, off; the bias sits between Ag/AgCl electrodes, concentrations for activities. Where the reservoirs differ, `conductance_S` is none and `slope_conductance` gives the conductance; the ladder holds the reservoirs' ratio from stage 5's trans ramp on. No stored key moved |

### WP7.11 — delivered

| Package | Live |
|---|---|
| [WP7.11](wp7.11-the-tolerances-argued-and-the-exports.md), the tolerances argued and the exports (FR-28; IF-07; NUM-08; NUM-16; VER-03; VER-49; VER-96; VER-97; RUL-7.11-1 to RUL-7.11-4; REV-41; REV-45; REV-182; REV-225; REV-232; REV-7.04-1; REV-7.05-1), 4 December 2026 | An export's schema is `nanopnp/export/v0.8`, and a third-order run's is a `.vtu` with a `.json` sidecar. `wall_current_A` is measured, gates nothing and moves no reported number. REV-285 is `fixed` on a headless ParaView 5.13.3's reading of the exports (RUL-7.11-4). No stored key moved |

### WP7.12 — delivered

| Package | Live |
|---|---|
| [WP7.12](wp7.12-the-verification-ledger.md), the verification ledger (FR-45; PHY-10; PHY-23; NUM-04; VER-18; VER-98; VER-99; RUL-7.12-1 to RUL-7.12-3; REV-6.17-2), 4 December 2026 | `tests/data/ledger.json` holds each measuring test's value, compared on Linux within a tenth; a new measurement records with `uv run just ledger`, never under CI, and no `slow` test measures. PHY-23's decrement holds the concentrations at second order (its NOTE). No shipped term reads unverified. No stored key moved |

### WP7.13 — delivered

| Package | Live |
|---|---|
| [WP7.13](wp7.13-the-mesh-error-estimate.md), the mesh-error estimate (FR-46; NUM-32; VER-100; RUL-7.13-1, RUL-7.13-2; REV-286), 4 December 2026 | `nanopnp mesh-error` and the sweep's `mesh_error` report each quantity's order, bar and verdict, the value the case mesh's. The bar leaves out the mesher's grading, which `size_scale` does not scale (NUM-32's NOTE); a supplied mesh gets no estimate. REV-286 is `fixed`. No stored key moved |

### WP7.14 — delivered

| Package | Live |
|---|---|
| [WP7.14](wp7.14-the-refusals-reworded.md), the refusals reworded (FR-35; QR-12; VER-88 (e); RUL-7.14-1 to RUL-7.14-3; REV-254), 5 December 2026 | Every message outside `gui/`, the help text and the exit codes' meanings are whole sentences, a clause's code in a bracket that closes its sentence. VER-88 (e) counts the style on every push; a text that must break a rule is a `STYLE_EXEMPT` row with its reason. `gui/`'s words are Phase 8's polish pass (REV-269). No class, exit code or stored key moved |

### WP7.15 — delivered

| Package | Live |
|---|---|
| [WP7.15](wp7.15-the-continuation-trial.md), the continuation trial (NUM-18; FR-17; VER-62; RUL-7.15-1, RUL-7.15-2; REV-283), 5 December 2026 | NUM-18's ladder stands: the path with the corrections at the target salt is refused at a tube's 5 M corners at −0.05 C/m², past the packing limit (NUM-18's NOTE on the trial). `fold`'s `bound` refuses a re-pin beyond it. Example 07 fails at three of its corners on the ladder, REV-7.15-1 to REV-7.15-3. No stored key or pin moved |

### WP7.16 — delivered

| Package | Live |
|---|---|
| [WP7.16](wp7.16-the-speed-up.md), the speed-up (QR-07; NUM-21; RUL-7.16-1 to RUL-7.16-5; REV-60, REV-156, REV-171, REV-281, REV-282), 5 December 2026 | A solve builds its equations on every core unless a count is pinned, the BLAS held to one thread inside the task manager (QR-07's NOTE on threads), and UMFPACK keeps its factorisation between Newton steps. QR-07 reads 2,000 s and 9.6 GiB on the development container; the close runs `python -m nanopnp.validation.speedup whole` again and records it, not gated. PARDISO is measured and stays an option a user registers (NUM-21's NOTE). REV-7.16-1, `reduce_map` over its limit, is the close's to place. No stored key or pin moved |

### WP7.17 — The close (BC8; RUL-P7.1-5, RUL-P7.1-7; RUL-7.17-1 to RUL-7.17-5)

[Planned](wp7.17-the-close.md). Each open decision resolved or carried; the report's numbers run again on its
tree; 27 solves of ClyA-AS at 0.05, 0.5 and 3 M, the five frozen points among them, on the paper's outline with the
paper's 50 charge frames (RUL-7.17-1, RUL-7.17-2), beside the published values and the measured currents
(RUL-7.17-3), in bands, and the five frozen points once more on the program's own outline, the frames relabelled to
the trajectory's chains (RUL-7.17-5); REV-7.12-1 and
REV-7.18-3 fixed and the phase's five other open items placed (RUL-7.17-4); the notes folded, `CHANGELOG.md` and
`CITATION.cff`; its pull request a draft until the three platforms pass. `/np-ship phase 7`; its merge takes
`v0.8.0`.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 to 9 | The results file, the entry points, the sequence, N1, the close's draft, the reading limit, the comparison, a miss, WP7.01's scope | **Settled by the author, 30 November 2026** (RUL-P7.1-1 to RUL-P7.1-9) |
| 10 | The boundary conditions of unequal reservoirs | **Settled by the author, 4 December 2026**: each reservoir its own salt, between silver-chloride electrodes (RUL-7.10-1); the reversal potential searched and read from a sweep (RUL-7.10-2); the slope at the run's bias as the conductance (RUL-7.10-3) |
| 11 | What AM2's "moves one of them" means, and the drift that stops the re-pin | **Settled by the author, 3 December 2026**: the term built behind a switch, off (RUL-7.09-1); measured on the five ClyA cases and example 02's charged pore (RUL-7.09-2); 10⁻³ for both (RUL-7.09-3) |
| 12 | A pore shape's interface | **Settled by the author, 3 December 2026**: an outline or the whole drawing (RUL-7.08-1), its numbers keys of the pore (RUL-7.08-2); a charge form written in the case (RUL-7.08-3); one package (RUL-7.08-4) |
| 13 | The names after `Project` splits; the speed-up's thresholds; the trial's marks | Their packages' plans, before any run. The speed-up's thresholds: **settled by the author, 5 December 2026**, half, twice and a twentieth (RUL-7.16-1). The names after `Project` splits: **settled by the author, 3 December 2026**, six named parts and the old calls gone (RUL-7.07-1). A `raise` of a built-in class: **settled by the author, 1 December 2026**, classified now by one rule (RUL-7.02-1). A run above order 2: **settled by the author, 2 December 2026**, kept at ten points per cell and read exactly (RUL-7.04-1) |
| 14 | A dependency update that moves a stored number | **Settled by the author, 1 December 2026**: recorded again within 10⁻³ of its pin, held beyond it (RUL-7.01-1, RUL-7.01-4) |
| 15 | A solved field's name | **Settled by the author, 2 December 2026**: set in the physics model, by WP7.18 (RUL-7.05-4; RUL-P7.2-1), in the physics block of any case (RUL-7.18-1); a formula over two runs whose names differ is written in the first run's names (RUL-7.18-2) |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| Merges | Each package | The stream waits |
| A ruling on a dependency update that misses VER-62's bound | WP7.01, if one does | The update stays at its old version, with its review item |
| ParaView's reading of three exported files (RUL-7.11-3, met by RUL-7.11-4) | WP7.11, after its build | Met: REV-285 `fixed` on a headless ParaView's reading |
| The paper's figure data (D6) | WP7.17 | The table holds the values the paper states in its text, and no curve |

## Verification

```bash
.claude/hooks/gate.sh run
uv run just docs
```

| Package | Tier | Identifiers |
|---|---|---|
| WP7.01 | 1, 2 | VER-62 and VER-80, the thirteen walks re-pinned by the fold's `--update` within 10⁻³ (RUL-7.01-4), its bound in `tests/tier1/test_stability_golden.py`; the constraints' guards (CON-10, CON-12) |
| WP7.02 | 1 | VER-88, the base's guard, on every class and `raise` the syntax trees hold (RUL-7.02-1, RUL-7.02-2) |
| WP7.03, WP7.05 | 1 | The reader's refusal of another schema; VER-92, the array evaluator against the scalar one, and each ion's sampled current density, summed over a cross-section, against its recorded current |
| WP7.04 | 1, 2 | VER-91, the exact read of a quadratic and, at order 3, of a cubic; VER-62 |
| WP7.18 | 1 | VER-93: a renamed study keys as its twin, each renamed field reads its twin's array, a clash is refused at resolution and a `v0.6` file reads as its upgrade |
| WP7.06 | 1 | The moved numbers' tests, a 3D scene's against the solved field at its nodes among them; VER-61 |
| WP7.07 | 1 | VER-61; VER-56 |
| WP7.08 | 1, 2 | VER-94: a cone through each door of a shape against its closed form, a charge form written in the case conserving its charge, an installed stage walked and recorded, a reproduction reporting another version; beside VER-85 |
| WP7.09 | 1, 2 | VER-18, a second solution with a varying density and the term on; VER-22, a charge in the fluid; VER-62 re-pinned within 10⁻³ (RUL-7.09-3); VER-80's seventh walk; VER-81; VER-82 |
| WP7.10 | 1, 2 | VER-95: the reversal potential, searched and read from a sweep, against Planck's junction and the electrodes' term; the slope conductance against a sweep's members; the ladder's top against a cold solve |
| WP7.11 | 1, 2 | VER-96, a completed run's export read back against its fields file and case file, a third-order field held exactly, and each ion's current into the wall against its closed form; VER-97, that current falling with the wall's mesh; NUM-16's floor in `tests/tier2/test_ladder.py` |
| WP7.12 | 1, 2 | VER-98 and VER-99, two manufactured solutions (RUL-7.12-2, RUL-7.12-3); the ledger's comparison and its guard over the cases (FR-45; RUL-7.12-1) |
| WP7.13 | 1, 2 | VER-100: the observed order and the bar on VER-14, VER-18 and an exact current built for it, and the order on VER-17's idealised pore through the case path (RUL-7.13-2); the estimate's arithmetic and the sweep's ladders in Tier 1 |
| WP7.14 | 1 | VER-88 (e), each message's counted rules on a synthetic package and on `src/nanopnp` (RUL-7.14-3); VER-62 |
| WP7.16 | none new | Reviewed; each cost against RUL-7.16-1's limits; VER-62's and VER-80's fourteen walks after the last fix; QR-07's whole solve (RUL-7.16-2) |
| WP7.15 | 2 | The trial's corners (RUL-7.15-1); VER-62's five ladder walks and VER-80's two stabilisation guards within 10⁻⁶ on a full pass (RUL-7.15-2) |
| WP7.17 | 1, 2 | The comparison's readers, bands and record in the paper's units and our sign (BC8); VER-99, a manufactured solution's sources refusing a fit outside its range; VER-93 (c) without its schema cases. The comparison is recorded, not gated |

The push gate walks two of VER-62's seven; the other five and VER-80's seven carry `nightly` (BA14). WP7.01, WP7.09
and WP7.15, on its first mark's pass, run all of them with `--nightly` before they merge; the nightly run reads them
after any other package.

**The phase is complete when** (§8.1's gate; a miss of a new criterion is fixed or put to the author before its
package merges, RUL-P7.1-8):

1. **Tiers 1 and 2 pass on Linux, macOS and Windows**, Python 3.12 to 3.14, on the close's own full run, its pull
   request a draft until then (AY4; RUL-P7.1-5). No waiver.
2. **VER-62's walks and VER-80's guards hold 10⁻⁸** in every package but WP7.09, which re-pins a walk it moves
   within 10⁻³ of its old pin, the old pin holding 10⁻⁸ with the change undone (RUL-7.09-3), WP7.15 on a full pass,
   and a dependency update of WP7.01, which re-pins where each quantity is within 10⁻³ of its old pin (RUL-7.01-4;
   three walks measured at 1.3 × 10⁻¹³). Predicted elsewhere: at most 3 × 10⁻¹², Phase 6's largest. A miss is
   reverted, or re-pinned by ruling (G10). WP7.01 re-pinned the thirteen at NGSolve 6.2.2608, the largest drift
   1.179 × 10⁻⁴ (2WCD charged).
3. **A quadratic field is read back within 10⁻¹² between nodes**, on the logarithmic branch too (WP7.04).
4. **Every library error descends from the one base** and carries its case path and file (WP7.02).
5. **The workbench computes no physical number** of the survey's list, nor a 3D scene's data (WP7.06; QR-13;
   RUL-7.06-1), by review, and **VER-61 holds**; a cycle goes to the author (H6).
6. **A pore shape through either door, a charge form written in the case and a stage from an installed package are
   found and named in the manifest**, each with its test, and a reproduction reports one that differs (WP7.08; VER-94).
7. **FR-28, FR-45, FR-46 and FR-48 each have their test**, FR-48's an analytic benchmark of Tier 2 within a
   tolerance its plan argues; FR-46's order within a band its plan argues, its bar holding the exact value where
   the benchmark has one.
8. **No shipped term reads unverified** (WP7.12; three do today).
9. **The trial's marks are registered before any run**; a full pass re-pins, any miss leaves NUM-18 (BC24).
10. **Each cost the speed-up names is measured against its threshold**, and each one over it fixed or carried;
    QR-07 holds seconds and gigabytes (AZ6; BC12). No factor is promised.
11. **The comparison is in the report**, in bands, with its stabilisation mode; it gates nothing (BC8).
12. **Each row the phase owns is `fixed` or ruled**, and **each package is reported** with its sessions, agent
    hours, touches and first windows against 10,000 words (BC10; RUL-P7.1-6).

## End-of-phase report

The close fills it, each number run again on its own tree:

- the platform legs' tests and times (the full run);
- the largest drift of each stored walk and guard, with WP7.09's re-pin and WP7.15's outcome (VER-62; VER-80);
- the quadratic's read error (WP7.04's test);
- the ledger's rows: each term, its case and its measured error (WP7.12);
- the observed orders and error bars on the exact benchmarks and the idealised pore (WP7.13);
- the reversal potential against its closed form (WP7.10);
- the trial's corners and marks (WP7.15);
- each cost against its threshold, the tube's time before and after, QR-07's numbers (WP7.16);
- the comparison's table and its machine time (WP7.17);
- the dependencies updated and those held, with reasons (WP7.01);
- the phase's cost, from the pull requests' **Measured** lines, against the estimate.
