# Code review wp7.03: the run record and the quantity catalogue

2026-12-02 · PR #689, head `d9fbc58` on base `b1ef032` · scope: the package's diff, `git diff b1ef032...d9fbc58`
(39 files), against the plan
[`docs/plans/phase-7/wp7.03-the-run-record-and-the-quantity-catalogue.md`](../plans/phase-7/wp7.03-the-run-record-and-the-quantity-catalogue.md),
VER-89, VER-90, FR-25, IF-02's NOTE on reading, §8.2.50 AZ5, §5.3.2's NOTE on the store's clean-up, §5.3.3's NOTE on
the run record, §5.3.5, RUL-7.03-1 and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the
session's `/code-review` hunt (7 findings) as input · status: completed.

Tests run: `test_run_record`, `test_project`, `test_run`, `test_analysis`, `test_error_base`, `test_layering`,
`test_quantities`, `test_reproduce_diagnostics`, `test_artefact_hook` and `test_study_runs`, all in `tests/tier1`,
98 passed after the fixes. No `gate.sh run`, `--nightly`, walk, benchmark or sweep. Line numbers are the reviewed
head's.

## Findings

1 to 7 are the hunt's, in its order; 8 is this review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/project.py:335`; `src/nanopnp/gui/web/analysis_tools.py:450`, `:886` | Axis 2 (D3; RUL-7.03-1; §5.3.5: a comparison naming a refused run is "a problem at `runs`, never a refusal to open"). `Project.run_state` now reads through `read_record`, which raises for a `nanopnp/run/v0.5` record (and `MissingFileError` for none, where `_json_object` gave "unsolved"). A sweep member stays listed whatever its run's record (the plan's Out of scope), and a comparison can name a refused run; the explorer's `model.state(...)` and the comparison's both ran in the UI callback uncaught. Confirmed | Fixed (`4621e7c`): both sites catch `NanopnpError`; the explorer says the reader's sentence and draws no tile, the comparison adds "The first run does not read: …" to its lacking lines. `run_state` lists `MissingFileError` among its raises |
| 2 | Important | `src/nanopnp/io/runs.py:138` | Axis 2 (D2: `held_record` gives `None` where the reader refuses). `read_record` turned only `JSONDecodeError` and `UnicodeDecodeError` into `RunRecordError`: an `OSError` of `read_text`, a `ValueError` of `float.fromhex` on a bad `{"__f__": …}`, and an `OverflowError` of one too large escaped `held_record`, so one damaged record broke `Project.runs`, `kept_artefacts` and every reader that lists. Before, `_json_object` and `study._record` caught `(OSError, ValueError)`. Confirmed | Fixed (`4621e7c`): `OSError` is "the file does not read", `ValueError` and `OverflowError` "not JSON in the canonical encoding", each a `RunRecordError` with the file. The clean-up keeps what such a record named exactly as before the package: nothing |
| 3 | Important | `src/nanopnp/pipeline/run.py:385` | Axis 2 (D1; the extension door's `Extractor` returns `Mapping[str, Canonicalisable]`). `RunRecord.quantities` and `field_norms` are Pydantic `JsonValue`, which refuses a tuple, a NumPy integer or `float32` scalar and an array, all of which `canonical` wrote. Measured: each raises a raw `ValidationError` at `result.write()`, after the solve. The shipped extractors return lists and floats (`_force` passes `list(_shell(...))`), so no shipped run is reached; an extension's is. Confirmed | Fixed (`4621e7c`): `record()` passes both through `decode_floats(json.loads(canonical(...)))`, what the file held before the package; an unsupported leaf is `canonical`'s `CanonicalisationError`, as before. `record()` now equals what `read_record` gives back |
| 4 | Important | `changelog.d/wp7.03.md` | Axis 1 (`.claude/rules/python.md`: a break of a public name goes into the changelog; §8.2.6 F4). `StageRecord.schema` is `schema_` and keyword-built, `ArtefactRef` is new, and `RUN_SCHEMA` and `RUN_RECORD_FILENAME` leave `nanopnp.io.manifest`, where the `v0.7` changelog placed them; the note listed none. On a Pydantic model `record.schema` gives Pydantic's deprecated method, not an error. Confirmed. The hunt's read-only `schema` property is not added: it would override `BaseModel.schema`, a classmethod, with a property of another type | Fixed (`4621e7c`): a **Changed** (code) entry lists the two models, `schema_`, the keyword construction and the move, with `nanopnp.pipeline.run`'s re-exports |
| 5 | Nit | `src/nanopnp/api/project.py:300` | Listing parses and validates each record, and the Study pane and `AnalysisModel.choices` read it again | Refuted: measured, `read_record` of a 5.4 kB record with twelve stages takes 0.11 ms, so a refresh of the Study pane's twelve rows costs about 4 ms and a study of a thousand runs about 0.1 s per listing. RUL-7.03-1 requires the listing to read the schema, and the second reads are what `_record` and `record_row` did before |
| 6 | Nit | `src/nanopnp/io/runs.py:106` | Axis 2 (§5.3.3's NOTE: the refusal names the schema found and the one read). The sentence said "converts no earlier record" also for a newer schema. Confirmed for that half. The other half, "declares schema None" for a record with none, is kept: VER-89 (a) asks the sentence to name the schema found, and its test reads `repr(None)` | Fixed (`4621e7c`): "This version reads 'nanopnp/run/v0.8' alone and converts no record of another schema". The plan's D2 quotes the old words; it is delivered and not edited |
| 7 | Nit | `src/nanopnp/validation/modularity.py:1733` | Axis 1 (VER-89 (c): the name is used only to test, list or name the file). Any f-string use passed, so `Path(f"{d}/{RUN_RECORD_FILENAME}").read_text()` opened the record unseen; a `glob` argument passes whatever is done with the paths it yields. Confirmed | Fixed (`4621e7c`) for the f-string: it passes only where no `/`, `Path`, `PurePath` or `open` makes it a path, and the synthetic package adds `joined`, found at its function. The glob's yield is not followed, by the plan's item 4 and the clause's "list"; the docstring now says so |
| 8 | Nit | `docs/plans/phase-7/wp7.03-handoff.md` (`a0c8737`), item 7's Decided | Axis 2 (D7: no shipped key's unit, label or row changes; VER-90 (c)). `qoi_rows` and `field_unit` now recognise every catalogue suffix. Read against the writers: `post/qoi.py`, `post/forces.py` and `post/stage.py` write `_V`, `_A`, `_S`, `_N`, `_m3_s` and `_nm` and suffix-free keys; the species of `currents_A` are inner keys with no underscore, so `K` (potassium) inherits `_A` and never reads as kelvin; the solved fields are `phi_V`, `u_m_s`, `p_Pa`, `c_<s>_mol_m3` and `rho_fixed_C_m3`. Each new conversion is pint's (VER-90 (b)): `_mol_m3` to M by 10⁻³, `_m_s` to µm/s by 10⁶, the rest as written | Accepted, no change: no shipped key moves, and an extension's key with one of the new suffixes now shows its unit where it showed none |

The fix commit is `4621e7c` (`fix: close the review gaps in WP7.03's run record, its readers and its guard`); this
report is its own commit. No test is outside the test scope, so none is dropped: `test_run_record.py` is VER-89's
guard, `test_quantities.py` VER-90's conversions, and `test_project.py`'s new test the store's clean-up, which
removes data (RUL-7.03-1).

## Checked and found true

- **The one reader (AZ5; D2).** `read_record` compares `schema` before it validates, converts nothing, and passes
  `file`; `extra="forbid"` refuses an unknown key; `write_record` writes `canonical(document()) + b"\n"` atomically,
  so the bytes on disk keep v0.7's keys but `schema`. NaN survives: `float.hex` gives `nan` and `float.fromhex`
  reads it.
- **The readers moved (D3, D4, D5).** Every reader of Grounding reads typed fields; `reproduce` on a folder with
  no record exits 3 through `MissingFileError` (D8). `kept_artefacts` names nothing for a refused record, a sweep
  member's solve stays kept from its member file, and `_export_runs` walks `Project.runs`. `_inspect` lists a
  record of another schema key by key and refuses two run directories through `Session.read`. VER-89 (c) finds no
  other use in `src/nanopnp`.
- **The catalogue (D7; VER-90).** `unit_of` takes the longest suffix a key ends in, and no suffix of the table ends
  another, so the order decides nothing; `shown` gives `(symbol, 1.0)` where the display unit is the symbol (`_nm`, `_M`,
  `_Pa`, `_C_m3`), as `qoi_rows` showed `_nm` before. `SUFFIX_UNITS` keeps its keys and order; `comsol`'s four
  units read `V`, `mol/m^3`, `m/s` and `Pa`; `record_row` keeps the bias, the current and the conductance with
  their pint names. `io` imports `core` alone (VER-61).
- **Constraints.** No `gmsh` import on the default path (CON-10); `physics/` gains nothing (QR-13); no form, flux,
  boundary condition, gate or tolerance changes; `Registrar.API_VERSION` stays, as no door's record changes.

## Not assessed

- The thirteen stored walks, which the ship compares after the package; no stored number can move.
- The workbench's screens in a browser: findings 1's two messages are read from the code, not seen drawn.
