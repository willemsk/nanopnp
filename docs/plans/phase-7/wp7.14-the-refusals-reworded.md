# WP7.14 — The refusals reworded

**Status: planned, not started; a draft, its three marked decisions with the author.**
Drafted on 5 December 2026, on `747058a`, under `/np-carry`, by Fable 5.2 at high effort. It inherits WP7.02's
error base, its fields and VER-88's reader, and WP5.18's reworded texts of `pipeline/`, `io/` and the project.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

*Draft: the In brief, the implementation details, the work items, the verification rows and the amendments are
written on the author's rulings.*

## Execution brief

**Scope.** The words of every refusal, gate diagnostic and warning the library and the command line give, in the
plain style of FR-35's NOTE, each keeping its rule, its value, its place and its remedy. No class, exit code,
field, stored text, key or number moves; the tests that read a text follow its new words, none loosened.

**Dependencies.** WP7.02, merged; WP7.13, merged at `747058a`. No other stream is open.

**Pointers.** FR-35 and its NOTE; QR-12 and its two NOTEs; IF-02's exit-code NOTE; VER-88; VER-70; VER-45; VER-62;
§7.1; §8.2.13 N1; §8.2.50 AZ3; §8.2.67 BQ1; WB-42; REV-254; REV-269; RUL-p722-1 to RUL-p722-3.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What is reworded | Every text a `raise` of the package gives outside `gui/`, where it is built: at the raise, in an error class's own template, in a helper, in a Pydantic validator. The `validation/` tools are among them. With them the command line's own refusals (`parser.error`, `_refuse`, `ArgumentTypeError`, the two lines of `main`) and each warning or error a stage logs. Not reworded: `--help`'s descriptions and the exit codes' meanings, which are reference text; progress lines; a raise listed in `BUILTIN_RAISES`; another library's words quoted in ours; `gui/` | The phase entry names "the stages' diagnostics and the command line's messages"; REV-254 lists nine subpackages and §8.2.46 AV1 five more, `validation/` in neither. **The author's** (question 1; the recommendation is this row). The log lines and the exclusions decided by the plan |
| D2. The style | A text is whole sentences in this order: what is wrong, with the value at its case path or the gate, its quantity, its value, its limit and its place; the rule, in a sentence or two; the remedy last, an imperative that names a setting the run reads, a file or a command, and none where the code knows none. **Counted:** no sentence over 25 words, a formatted value counting as one; no semicolon between clauses; none of *may*, *might*, *should*, *shall*, *could*, *would*; a full stop at the end, or a formatted value; a capital at the start, or a name as the case, a file or a command writes it. **Judged:** an instruction of at most 20 words; one topic to a sentence; the active voice; the simple tenses; *must* and *can*; no noun cluster over three words | FR-35's NOTE; QR-12 and its NOTE on the remedy; the form WP5.18's item 9 gave `pipeline/checks.py`. Decided by the plan |
| D3. A clause's identifier in a text | Kept, after its words: an identifier or a section number stands in brackets at the end of the sentence it supports, `(PHY-18)`, `(section 5.3.1)`, and is never a word of the sentence | FR-35 asks a refusal to name its rule, and does not say by its words or by its number. **The author's** (question 2; the recommendation is this row) |
| D4. The check | VER-88 gains (e): `validation/errors.py` reads the literal text of each raise of D1, of each error class's template and of each `parser.error` and `_refuse` call, and fails on a break of a counted rule of D2, at its file and line; a text that must break one is a row of a table with its reason, a stale row failing. `gui/` is left out by one constant, which Phase 8's polish pass removes. The judged rules stay the review's | §8.2.67 BQ1 holds a rule in the repository where a check can; §8.2.13 N1 took the tests of a message's wording out, and the phase entry gives this package no new identifier. **The author's** (question 3; the recommendation is this row) |
| D5. What does not move | Each raise keeps its class, its exit code, its `case_paths` and its `file`, and a gate class its fields. A text an artefact, a record or a plan stores stays as it is: its hash moves with its words. A test that reads a text follows the new words, its pattern as narrow as before; none is deleted or loosened. No run is solved again, and VER-62 holds | §8.2.50 AZ3: the words alone; the phase's verification row. Decided by the plan |
| D6. A reader of a sentence | None is left in the library. `post/fields.py:_carried` tells a vector's refusal by its class, a subclass of `UnknownNameError` that `_held` raises. `io/case.py:_problem_lines` keeps its layout, one `  <path>: <words>` line a problem, which `io/models.py:_located` reads; Pydantic's own words in it stay | REV-254's cause, a place read back out of a sentence. Decided by the plan |
| D7. The records | FR-35's NOTE says which texts follow the style and which wait; VER-88's row and Appendix A's FR-35 row; REV-254 `fixed`, the suites' words being REV-269's; `changelog.d/wp7.14.md`, for a script that reads a refusal's words | Outside the test scope (§8.2.13 N1). Decided by the plan |
| D8. Lanes | Lanes A and B after two serial items, the check's reader and the texts of `core/`, `io/` and `pipeline/`; joined A then B. A: `structure/`, `density/`, `symmetry/`, `geometry/`, `plot/`, `charge/`, `materials/`, `validation/`. B: `mesh/`, `numerics/`, `physics/`, `solve/`, `post/`, `sweep/`, `api/`, `cli/`. Serial about 580 minutes, lanes about 400. Balanced again where question 1 takes `validation/` out | No test file reads a text of both lanes (Grounding). Ruled by the author, "Lanes where they pay" (RUL-p722-1), and decided by the plan |

### Grounding

Each fact is read on `747058a` from the syntax trees of `src/nanopnp` and `tests/`, or measured there by a run of
Tier 1 that recorded, for each test file, the module that raised each error. The scripts are scratch and not kept.

**D1.**

- `src/nanopnp` holds 1,324 `raise` statements. Outside `gui/`, about 1,110 raise a text written at the raise,
  about 19,150 words: 296 in `core/`, `io/` and `pipeline/`, 423 in lane A's subpackages (about 140 of them in
  `validation/`) and 395 in lane B's. 42 of them are a `ValueError` of a Pydantic validator (13 in `io/`, 12 in
  `validation/`, 6 in `geometry/`, 5 in `sweep/`, 3 each in `charge/` and `materials/`), which Pydantic prints
  after `Value error, `.
- 68 raises outside `gui/` pass a text built elsewhere. Templates in a class's `__init__`:
  `geometry/contour.py:ContourGateError`, `geometry/gate.py:RegionGateError` and
  `mesh/generate.py:WallSizeGateError` (`stage N … gate, {criterion}: {measured}, against {threshold}, {where}
  (section …, FR-nn)`), `mesh/quality.py:MeshQualityError`, `numerics/gates.py:GateViolationError` (its detail
  joined by `; `), `charge/fields.py:ChargeFieldError`, `validation/geometry.py:GeometryToleranceError`. Helpers:
  `io/case.py:stored_artefact_refused`, `io/runs.py:_refused_schema`, `io/variables.py` and
  `io/expressions.py` (`problem`), `core/registry.py:_unknown`, `pipeline/checks.py:_offset_refusal` and
  `_conflict_message`, `pipeline/run.py:_refuse`, `charge/stage.py:_missing_derived` and `_missing_stage`,
  `mesh/meshers.py:_missing_gmsh`, `numerics/measures.py:_refusal`, `solve/state.py:_refusal`,
  `post/definitions.py:problem`. `physics/coupled_model.py` joins its conflicts with `"; "`.
- `validation/`: `nanopnp validate` (`cli/validating.py`, seven subcommands) reaches `comsol.py`, `compare.py`,
  `probe.py`, `runs.py` and `attribution.py`; the other modules raise to a developer's test or script
  (`apbs.py` 24 raises, `modularity.py` 13, `mms.py` 10, `stability.py` 9, `costs.py` 8).
- `cli/`: 21 `args.parser.error` calls, 8 of `cli/common.py:_refuse` and 6 `argparse.ArgumentTypeError`;
  `cli/__init__.py:main` prints `nanopnp <command>: <error>` and, on exit 1, `unexpected <Class>; re-run with
  --traceback`. 145 `help=` strings, which `cli/reference.py` renders into the generated command reference
  (VER-45), and `core/errors.py:EXIT_MEANINGS` are fragments, not sentences.
- 25 calls log a warning or an error outside `gui/`; `tests/tier2/test_clamp_logging.py` reads the words of
  `materials/electrolyte.py`'s.
- Stored texts: `structure/cavity.py:straightness_warning` and `joggle_warning` go into the structure
  artefact's header (`structure/stage.py`, `header["warnings"]`, present only when one fired "so the header of
  a channel that warns of nothing keeps its digest"); `sweep/plan.py:SweepPlan.warnings` into the plan's
  record; `physics/stabilisation.py`'s and `materials/models.py`'s `note` and `charge/stage.py`'s provenance
  `notes` into summaries. A sweep member's `error` (`sweep/run.py:MemberResult`) is a stored row that no
  reader parses.

**D2.**

- `core/errors.py:NanopnpError.__str__` gives `<file>: <message>`, and `Refusal.message` the words alone, which
  a workbench card shows without the file.
- WP5.18's item 9 gave `pipeline/checks.py` the order `<path> is <value>. <rule>. <remedy>.`; `io/case.py`'s
  texts start in lower case after the file (`a case file must be a YAML mapping. It is a dict.`).
- Of those texts, 822 break a counted rule: 125 hold a sentence over 25 words, 322 a semicolon between
  clauses, 71 one of the six modal verbs, 597 end without a full stop and 590 start with a lower-case word. In
  `core/`, `io/` and `pipeline/`, 103 of 296 break one, 24 one of the first three; in `io/` and `pipeline/`,
  which WP5.18 reworded, 77 of 269 and 16. `gui/` holds 67 texts, 65 breaking one.

**D3.**

- 195 texts outside `gui/` cite a clause or a section: 132 an identifier, 77 a section; 56 of them in
  `pipeline/`, 36 in `charge/`, 18 in `structure/`, 16 in `numerics/`. In 59 the citation is a word of the
  sentence (`A boundary layer is FR-11`, `The NUM-18 ladder ignores`); in the others it stands in brackets.
- About 5 `match=` patterns and 12 other assertions of `tests/` read an identifier in a text
  (`tests/tier2/test_axis_quadrature.py`: `hoop-strain term.*NUM-07`).

**D4.**

- `validation/errors.py` holds VER-88's reader: `_raises` yields each raise with its function and whether a
  validator holds it; `_literal_text` joins a call's string constants; `case_path_findings` is (d);
  `ErrorFinding(path, line, function, what)` is a finding; `BUILTIN_RAISES` is the form of a table with
  reasons whose stale row fails. `tests/tier1/test_error_base.py` runs each check on `src/nanopnp` and on a
  synthetic package of source snippets.
- An f-string's formatted value has no literal text: the reader counts it as one word, and a text built by a
  helper is read at the helper's own raise or not at all.

**D5 and D6.**

- `post/fields.py:_carried` catches `UnknownNameError` from `field_values` and re-raises where `"is a vector"`
  is in its words, which `_held` writes. `io/models.py:_located` matches each line of a
  `CaseValidationError`'s message against `_PROBLEM`, `^  ([^\s:]+): `. `validation/probe.py` reads NGSolve's
  `not in mesh`, a foreign text. `gui/` strips the project's root from a text and reads no other word of one.
- One document quotes a refusal: `docs/guide/extensions.md`, `written for extension interface`
  (`pipeline/registrar.py`). No other guide, example, knowledge concept or clause holds a sentence of one.
- `tests/` holds 361 `match=` patterns in 91 files, 353 in Tier 1 and 8 in Tier 2, and about 90 other reads of an
  error's words. Tier 2's: `test_mms.py` (`validation/mms.py`), `test_clamp_logging.py`
  (`materials/electrolyte.py`), `test_reproducibility.py` (`api/reproduce.py`, `pipeline/run.py`),
  `test_stabilised_mode.py` (`physics/stabilisation.py`), `test_axis_quadrature.py` and `test_coupled_gates.py`
  (`numerics/`), `test_sweep.py` (`api/sweep.py`).
- Tier 1 passes 1,973 tests and skips 146 in 130 to 157 s on four cores. The 146 are
  `tests/tier1/test_gui_screens.py`'s, skipped with no browser, here and in a lane's worktree; CI installs
  Chromium (`.github/workflows/ci.yml`). No string of that file or of `gui/` is found in a library raise's text.

**D8.**

- 95 Tier 1 test files catch a library error in `pytest.raises`, 45 of them one of `core/`, `io/` or
  `pipeline/`. Leaving those three out, a test file catches errors of two subpackages only in these pairs:
  `charge`–`density`, `charge`–`materials`, `charge`–`structure`, `structure`–`validation`;
  `numerics`–`physics`, `numerics`–`post`, `mesh`–`physics`, `mesh`–`post`, `api`–`mesh`. No pair crosses
  D8's lanes.
- Two files build an error of both lanes without catching both. `tests/tier1/test_project.py` builds
  `density/radii.py`'s inside a walk and reads no word of it. `tests/tier1/test_cli.py` asserts `"structure"`
  in the standard error of `geometry/region.py`'s refusal of a structure's region, and `"SICN"` or `"gamma"` in
  `mesh/quality.py`'s: it is lane B's, and lane A's text keeps the word `structure`.
- Tier 2's readers above fall in one lane each, or in a lane and the serial item.
- A lane reads about 7,500 lines of functions that raise, in 54 files (A) and 70 (B). The commit hook's Tier 1
  takes about 2.5 minutes alone.

### Out of scope

- The workbench's own words, `gui/`: Phase 8's polish pass (REV-269; §8.2.53 BC7).
- A text an artefact, a record or a plan stores: it moves a hash, and no package is planned to move one.
