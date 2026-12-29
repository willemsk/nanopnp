# WP7.14 — The refusals reworded

**Status: delivered, 5 December 2026.**
Every refusal and warning outside `gui/`, the validation tools' among them, the command line's own refusals, its
`help=` and `description=` texts and `EXIT_MEANINGS` are whole sentences in FR-35's plain style, a clause's code only
in a bracket that closes its sentence (RUL-7.14-1, RUL-7.14-2). VER-88 (e), `validation/errors.py:text_findings`,
counts sentence length, semicolons, modal verbs, the capital, the full stop and a code used as a word, at each
text's file and line, on every push (RUL-7.14-3; `tests/tier1/test_error_base.py`). It found 1,981 breaks before the
rewording and none after; `STYLE_EXEMPT` keeps two rows, `io/expressions.py:_admit`'s fragments. `post/fields.py`
adds `VectorFieldError`. No class, exit code, case path, field or stored text moved. REV-254 is `fixed`; the suites'
words are REV-269's. Built in two lanes of 35 and 39 minutes.
Live: a new message outside `gui/` passes VER-88 (e) or is a `STYLE_EXEMPT` row with its reason; `gui/` is left out
until Phase 8's polish pass.
Planned on 5 December 2026, on `747058a`, under `/np-carry`: drafted by Fable 5.2 at high effort, finished on the
author's rulings by Opus 5.5 at high effort. It inherits WP7.02's error base, its fields and VER-88's reader, and
WP5.18's reworded texts of `pipeline/`, `io/` and the project.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** Every message the program gives outside the workbench is rewritten in short, plain sentences:
what is wrong, with the value and where it is; the rule behind it; and what to do. This holds for refusals of a
case, the numerical checks, the warnings, the comparison and benchmark tools, and the command line's own messages
and help. Today about 1,100 messages are long chains of clauses, and most help lines are fragments. A message
keeps the code of the rule behind it, in brackets at the end of a sentence. From now on a check on every push
counts sentence length, chained clauses, vague verbs, and the capital and full stop of each message, and fails a
change that adds a message outside them. No result, exit status or stored file moves.

**Cost.** One carried session, about seven agent hours with the build in two parallel halves, ten without; your
touches are the three answers given, this plan's merge and the package's merge.

**What could go wrong.** A script that reads the words of a message breaks: the change notes say so, and the
exit statuses and error kinds it can read stay. A rewording could lose the value or the remedy: the review
reads each group against the old text. A test could be loosened to pass: none is, and the review checks each
changed pattern.

**Your call.** You chose the help text too, codes kept in brackets, and the check on every push. Now: this plan's
merge.

## Execution brief

**Scope.** The words of every refusal, gate diagnostic and warning the library, its tools and the command line
give, and the command line's help text, in the plain style of FR-35's NOTE, each keeping its rule, its value, its
place and its remedy; VER-88 (e) holds the counted rules. No class, exit code, field, stored text, key or number
moves; the tests that read a text follow its new words, none loosened.

**Dependencies.** WP7.02, merged; WP7.13, merged at `747058a`. No other stream is open.

**Pointers.** FR-35 and its NOTE; QR-12 and its two NOTEs; IF-02's exit-code NOTE; VER-88; VER-70; VER-45; VER-62;
§7.1; §8.2.13 N1; §8.2.50 AZ3; §8.2.67 BQ1; WB-42; REV-254; REV-269; RUL-7.14-1 to RUL-7.14-3; RUL-p722-1 to
RUL-p722-3.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What is reworded | Every text a `raise` gives outside `gui/`, where it is built: at the raise, in an error class's template, in a helper, in a Pydantic validator; the `validation/` tools' among them. The command line's refusals (`parser.error`, `_refuse`, `ArgumentTypeError`, `main`'s two lines), each warning or error a stage logs, `cli/`'s `help=` and `description=` strings and `EXIT_MEANINGS`, as whole sentences. Not reworded: progress lines; a raise of `BUILTIN_RAISES`; another library's words; a stored text (D5); `gui/` | The phase entry; REV-254. Ruled by the author (RUL-7.14-1) |
| D2. The style | Whole sentences in this order: what is wrong, with the value at its case path or the gate, its quantity, value, limit and place; the rule in a sentence or two; the remedy last, an imperative naming a setting the run reads, a file or a command, none where the code knows none. VER-88 (e)'s counted rules, then the judged ones of FR-35's NOTE, which review holds. The exact rules are *Implementation details*, item 1 | FR-35's NOTE; QR-12's NOTE on the remedy; WP5.18's `pipeline/checks.py` order. Decided by the plan |
| D3. A clause's identifier | The rule in words, then its identifier or section number in a bracket that ends the sentence, `(PHY-18).`, never a word of it | Ruled by the author (RUL-7.14-2) |
| D4. The check | VER-88 (e): `validation/errors.py:text_findings` reads each text of D1 the syntax trees hold literally and fails on a counted break at its file and line. `STYLE_EXEMPT` lists a text that must break one, with its reason, a stale row failing; `STYLE_LEFT_OUT` leaves `gui/` out until Phase 8's polish pass. A text a helper returns is review's | §8.2.67 BQ1. Ruled by the author (RUL-7.14-3) |
| D5. What does not move | Each raise keeps its class, exit code, `case_paths` and `file`; a gate class its fields. A text an artefact, a record or a plan stores stays: its hash moves with its words. A test that reads a text follows the new words, its pattern as narrow; none is deleted or loosened. No run is solved again; VER-62 holds | §8.2.50 AZ3; the phase's verification row. Decided by the plan |
| D6. A reader of a sentence | None left in the library. `post/fields.py:_carried` tells a vector's refusal by a new subclass of `UnknownNameError`, `VectorFieldError`, that `_held` raises. `io/case.py:_problem_lines` keeps its layout, which `io/models.py:_located` reads; Pydantic's words in it stay | REV-254's cause. Decided by the plan |
| D7. The records | FR-35's NOTE says the texts follow it but the workbench's; REV-254 `fixed`, the suites' words REV-269's; `changelog.d/wp7.14.md` under **Changed**, for a script that reads a message's words or the help text | §8.2.13 N1. Decided by the plan |
| D8. Lanes | Lanes A (items 4 to 7) and B (items 8 to 11) after items 1 and 2, joined A then B. A: `structure/`, `density/`, `symmetry/`, `geometry/`, `plot/`, `sweep/`, `charge/`, `materials/`, `validation/`. B: `mesh/`, `numerics/`, `physics/`, `solve/`, `post/`, `api/`, `cli/` | Serial about 630 minutes, lanes about 420 (*Implementation details*); every point of *Can it be split* holds (Grounding D8). Ruled by the author (RUL-p722-1) and decided by the plan |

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
- *Added at the finish.* `cli/` holds 144 literal `help=` strings and one built in `cli/running.py`, and 8 literal
  `description=` strings of its subcommands and one built in `cli/parser.py`: 144 end without a full stop, 143
  start in lower case, 25 hold a semicolon. `cli/reference.py:render_cli_reference` renders them and
  `render_exit_codes` renders `EXIT_MEANINGS` into `docs/_generated/`, which git ignores; no test reads their words,
  `tests/tier1/test_cli.py` running `--help` for its exit alone. `cli/common.py:_refuse(args, message)` calls
  `args.parser.error(message)`. The 25 log calls pass lazy `%s` arguments.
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
- *Added at the finish.* `sweep/` is in no pair above; its 41 raises move to lane A, against the `cli/` help text
  in lane B. `validation/errors.py` is lane A's file, item 7's; a row of its exemption table is written at item 13.
- A lane reads about 7,500 lines of functions that raise, in 54 files (A) and 70 (B). The commit hook's Tier 1
  takes about 2.5 minutes alone.

### Implementation details

**Item 1, the reader.** In `validation/errors.py`, `text_findings(root=None, sources=None, *, exempt=None) ->
RaiseFindings`, beside `case_path_findings`, on `_index_of` and `_raises`; `exempt` defaults to `STYLE_EXEMPT`.
Outside `STYLE_LEFT_OUT = ("gui/",)` it reads:

- a `raise` of a call, its first positional argument;
- in a package error class's `__init__`, the first argument of `super().__init__`;
- `<x>.error(...)`'s first argument and `_refuse(...)`'s second;
- a call of an attribute `warning`, `error`, `exception` or `critical`, and `warnings.warn`, its first argument;
- in a module under `cli/`, each `help=` and `description=` keyword;
- each value of `EXIT_MEANINGS`;
- *added at the ship (REV-7.14-1)*: at a call of one of the package's error classes, each keyword `criterion`,
  `measured`, `threshold`, `where`, `gate`, `quantity`, `detail` or `location`, a fragment of the class's template,
  for the `semicolon`, `modal` and `code` rules alone.

An argument is read where it is a string constant, an f-string or a `+` of them; otherwise it is not read. A
formatted value, `%s` and `%(name)s` become the token `{}`, one word. A text splits into lines at `\n`; a line
into sentences after `.`, `?` or `!` followed by a space or the line's end; words split on white space. Each
finding's `what` starts with its rule:

- `length`: a sentence over 25 words;
- `semicolon`: a `;` in the literal text;
- `modal`: a word `may`, `might`, `should`, `shall`, `could` or `would`, in any case;
- `capital`: a first word that does not start upper-case, is not `{}` and holds none of `._/-`, `` ` ``, a digit
  or `nanopnp`;
- `stop`: a text whose last character is not `.` and whose last word is not `{}`;
- `code`: `(FR|QR|CON|PHY|NUM|VER|VAL|IF|WB|ADR|RSK|OPN|REV)-\d+`, `section \d` or `§` outside a bracket closed
  directly before the sentence's `.` or the text's end.

`STYLE_EXEMPT: dict[str, str]` is keyed `<path>:<function>: <rule>`, as `BUILTIN_RAISES`; a row matching no
finding is stale. In `tests/tier1/test_error_base.py`, extend the synthetic `SOURCES` with `cli/commands.py` and
`texts.py`: one breaking text per rule and per reading site, one text that passes each rule, a listed break and a
stale row.

**Each group (items 2, 4 to 11).**

1. List its texts:
   `uv run python -c "from pathlib import Path; from nanopnp.validation.errors import text_findings as t;
   [print(f) for f in t(Path('src/nanopnp')).violations if f.path.startswith(('<pkg>/', ...))]"`.
2. Reword each at its builder, by D2 and D3, the helpers and templates of Grounding D1 among them. Keep the value,
   the case path as the case writes it, the gate's quantity, limit and place, and the remedy. Pass `case_paths` where
   a remedy now names a case path (VER-88 (d)).
3. Commit; the hook's Tier 1 names each failing test. Rewrite its `match=` or assertion to the new words, as
   narrow, never deleting one.
4. Grep `tests/tier2` to `tests/tier4` and `tests/tier1/test_gui_screens.py`, which no commit runs, for each old
   phrase, and follow it.
5. A break a text must keep: name `<key>: <reason>` in the item's commit body and, in a lane, its reply, for
   item 13.

Item 2 also rewords `EXIT_MEANINGS` and `docs/guide/extensions.md`'s quoted refusal. Item 10 adds
`VectorFieldError(UnknownNameError)` to `post/fields.py`, with a docstring and no exit code of its own; `_held`
raises it and `_carried` catches it by class. Item 11 rewords `cli/__init__.py:main`'s two lines and each `help=`
and `description=` as a sentence (`The lumen radius, in nm. The default is %(default)s.`). Item 5 keeps the word
`structure` in `geometry/region.py`'s refusal, which `tests/tier1/test_cli.py` reads.

**Lanes.**

| Lane | Items | Writes | Tests |
|---|---|---|---|
| A | 4 to 7 | `src/nanopnp/` `structure/`, `density/`, `symmetry/`, `geometry/`, `plot/`, `sweep/`, `charge/`, `materials/`, `validation/`; the test files reading their texts; `tests/tier2/test_mms.py`, `tests/tier2/test_clamp_logging.py` | the commit hook's Tier 1 |
| B | 8 to 11 | `src/nanopnp/` `mesh/`, `numerics/`, `physics/`, `solve/`, `post/`, `api/`, `cli/`; the test files reading their texts, `tests/tier1/test_cli.py` among them; `tests/tier2/test_reproducibility.py`, `test_stabilised_mode.py`, `test_axis_quadrature.py`, `test_coupled_gates.py`, `test_sweep.py` | the commit hook's Tier 1 |

Minutes: item 1 50, item 2 45, lane A 217 and B 228, each with four commit gates at 4 alone or 7 beside the other
lane, items 13 and 14 55. Serial 627; lanes 150 + 256 + 15 = 421.

**Items 13 and 14.** Add `test_ver88_every_message_of_the_package_holds_the_counted_rules`, as the three
package tests: no violation, no stale row, each reason non-empty. Write the replies' rows into `STYLE_EXEMPT`.
FR-35's NOTE: "REV-254 lists … polish pass" becomes "The workbench's own words follow it with Phase 8's polish
pass", its citations kept. REV-254: `status: fixed`, a line naming WP7.14. REV-269: the suites' words of REV-254,
a line. `changelog.d/wp7.14.md`, **Changed**: the words of messages and help moved; read the exit status and the
class.

### Work items

- [x] 1. `validation/errors.py`, `tests/tier1/test_error_base.py`: `text_findings`, `STYLE_EXEMPT`,
  `STYLE_LEFT_OUT` and the synthetic cases (D2, D4); done when `tests/tier1/test_error_base.py` passes.
  **Executor:** main
- [x] 2. `src/nanopnp/core/`, `io/`, `pipeline/`, `docs/guide/extensions.md` and their tests (D1 to D3, D5);
  done when `text_findings` lists nothing on them but item 13's rows, and the commit hook's Tier 1,
  `tests/tier1/test_error_base.py` among it, passes.
  **Executor:** main
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. `structure/`, `density/`, `symmetry/` and their tests (D1 to D3, D5); done as item 2. **Executor:**
  np-builder, lane A
- [x] 5. `geometry/`, `plot/`, `sweep/` and their tests (D1 to D3, D5); done as item 2. **Executor:** np-builder,
  lane A
- [x] 6. `charge/`, `materials/` and their tests, `tests/tier2/test_clamp_logging.py` (D1 to D3, D5); done as
  item 2. **Executor:** np-builder, lane A
- [x] 7. `validation/` and its tests, `tests/tier2/test_mms.py` (D1 to D3, D5); done as item 2. **Executor:**
  np-builder, lane A
- [x] 8. `mesh/`, `numerics/` and their tests, two Tier 2 files of the lanes' table (D1 to D3, D5); done as item 2.
  **Executor:** np-builder, lane B
- [x] 9. `physics/`, `solve/` and their tests, `tests/tier2/test_stabilised_mode.py` (D1 to D3, D5); done as
  item 2. **Executor:** np-builder, lane B
- [x] 10. `post/` and its tests, `VectorFieldError` (D1 to D3, D5, D6); done as item 2. **Executor:**
  np-builder, lane B
- [x] 11. `api/`, `cli/` and their tests, the help text, `tests/tier2/test_reproducibility.py` and
  `test_sweep.py` (D1 to D3, D5); done as item 2. **Executor:** np-builder, lane B
- [x] 12. Join lanes A and B (D8); done when both lanes' commits are on the branch and it lands. **Executor:**
  main
- [x] 13. `validation/errors.py`, `tests/tier1/test_error_base.py`: `STYLE_EXEMPT`'s rows and (e) on
  `src/nanopnp` (D4); done when `tests/tier1/test_error_base.py` passes and the land's push gate passes.
  **Executor:** main
- [x] 14. FR-35's NOTE, REV-254, REV-269, `changelog.d/wp7.14.md` (D7); done when the code and review say so.
  **Executor:** main

  > **Outcome — the review fixed seven findings, refuted two parts, and the author pulled in the two it left.** It fixed the
  > fragments that still held a semicolon, a modal verb or a requirement code used as a word (the profile and probe
  > refusals, the two gate texts of `region.py` and `shapes.py`, the `why` reasons of `io/switches.py`), the charge
  > gate's template, whose bracket no longer ended its sentence, 49 texts that ended on a value with no full stop,
  > the changelog's templates and `text_findings`'s `listed` parameter. It refuted reading `BUILTIN_RAISES` raises and
  > narrowing the `stop` rule, which move D1, D4 and VER-88 (e). The author pulled in REV-7.14-1 (VER-88 (e) reads the
  > gate classes' keyword texts for the semicolon, modal and code rules) and REV-7.14-2 (the stage 4, 5 and 6 gate
  > templates split into the measured value and the limit); both are `fixed`. A medium-effort review of that diff fixed
  > two texts of 26 and 27 words (`c3d6dec7`) ([report](../../code_reviews/wp7.14.md), [second](../../code_reviews/wp7.14-2.md)).
  > Measured cost: 3.7 agent hours for the carry so far (plan, implement, review, the pull-in and its review), against the
  > estimate of about seven; 17 sub-agents and 6 touches; the ship's own session is not yet counted.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance and its source |
|---|---|---|---|---|
| `tests/tier1/test_error_base.py` | 1 | VER-88 (e) | `text_findings` on the synthetic package: one assertion per rule (`length`, `semicolon`, `modal`, `capital`, `stop`, `code`) at its file, function and line; one per reading site (raise, template, `parser.error`, `_refuse`, a log call, `help=`, `EXIT_MEANINGS`); one per fragment rule (`semicolon`, `modal`, `code`) in an error class's keyword text; a passing text, and a passing fragment, found by none; a listed break passes and a stale row is found. On `src/nanopnp`: no violation, no stale row, each reason non-empty. `uv run pytest tests/tier1/test_error_base.py` | Exact (RUL-7.14-3) |
| Each test that reads a text | 1, 2 | VER-62 among them | The new words, each pattern as narrow as before; no number moves. The land's push gate | Unchanged (D5) |

### Out of scope

- The workbench's own words, `gui/`: Phase 8's polish pass (REV-269; §8.2.53 BC7).
- A text an artefact, a record or a plan stores: it moves a hash, and no package is planned to move one.
- The judged rules of D2, and a text a helper returns, which (e) does not read: the ship's review.

### Open questions

None.
