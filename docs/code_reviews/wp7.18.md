# Code review wp7.18: a field's name in the physics model

2026-12-02 · PR #700, head `424ddec` (`ef1cac6` plus the hand-off note) on base `3fd835a` · scope: the package's diff,
`git diff 3fd835a...424ddec` (114 files), against the plan
[`docs/plans/phase-7/wp7.18-a-fields-name-in-the-physics-model.md`](../plans/phase-7/wp7.18-a-fields-name-in-the-physics-model.md),
FR-32, FR-39, QR-13, VER-47, VER-71, VER-92, VER-93, IF-03, §5.3.1's NOTE on `physics.names` and its rule that a
refused edit writes nothing, RUL-7.18-1, RUL-7.18-2 and §8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high
effort, with the session's `/code-review` hunt (9 findings) as input · status: completed.

Tests run: `test_names`, `test_definitions`, `test_physics_model`, `test_project`, `test_sweep_plan`,
`test_case_schema`, `test_models` and `test_gui_screens`, all in `tests/tier1`: 104 passed, 146 skipped, after the
fixes. The skipped tests are `test_gui_screens`' browser tests: this container has no Chromium. The commit hook ran
Tier 1 at each commit. No `gate.sh run`, `--nightly`, benchmark or sweep. Line numbers are from the reviewed head.

## Findings

1 to 9 are the hunt's findings, in its order; 10 and 11 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/post/definitions.py:473`, `src/nanopnp/io/case.py:522` | Axis 2 (§5.3.1's NOTE on `physics.names`: a reserved name is refused at resolution; D3: a clash must not leave a run that no formula reads). `NAME` accepts a Python keyword. `parse` uses `ast.parse`, so `in` or `lambda` is a syntax error and `None` a refused constant. A field renamed `lambda` resolved, solved, and could then be read by no formula. Confirmed. Soft keywords (`match`, `type`) parse as names and are not affected | Fixed (`f8bec16`): `field_names` refuses `keyword.iskeyword(name)` as reserved, so resolution refuses it and names `physics.names`. The schema check is left alone, because the NOTE gives reserved names to resolution. The check is in `field_names` only, so a user's own definition named `lambda` is still accepted as before. VER-93 (c) gains `{phi: lambda}`. The NOTE now says that a keyword is reserved |
| 2 | Important | `src/nanopnp/pipeline/checks.py:1231`, `src/nanopnp/post/definitions.py:689` | Axis 2 (D3's reason: a run no formula reads). Resolution checks names against fields, `r`, `z` and the library. It does not check them against the symbols of the record's numbers. `names: {phi: bias}` resolves and solves. After that, `for_fields` refuses `bias_V` against the field `bias`, so `RunData.definitions()` raises on every call. Confirmed by reading. The §5.3.1 NOTE's list of refusals does not include a number, so the code does what the clause says | Left to the author. The fix moves the clause and needs one of two things. One is a key list for each output: an output's extractor picks its keys (`current_A`, `conductance_S`, `eof_m3_s`, …), the record adds `bias_V` and others, and an installed output can add more. The other is a rule that a renamed field hides a number. *Recommendation:* give `register_output` the keys each output writes, and reserve at resolution the symbols of the keys the case's `outputs` can write, beside `r`, `z` and the library. Add "or a number of the record" to the NOTE |
| 3 | Nit | `src/nanopnp/gui/web/physics_tools.py:746` | Axis 2 (D7: an unused key is a row with a remove control). When the shown study is refused for any other reason, the fields are unknown and `library` is empty. Every entry of the table was then drawn as "Not a field of this model", with its box disabled and a Remove button, so one click deleted a valid name. Confirmed | Fixed (`f8bec16`): while no fields are listed, each entry of the table is drawn as "Not listed while the study cannot run". Its box is enabled and it has the usual Reset |
| 4 | Nit | `src/nanopnp/gui/web/physics_tools.py:788` | Axis 2 (D7: a clash is the case's refusal, shown at its field). `rename` set `controls["physics.names"]` to the last box typed in. A clash found at resolution was then flagged on that box, which could be an unrelated row. Its "Go to physics.names" button looked for `field-physics-names`, which no element had. `physics.names` was not in `FIELDS`, so a card in another Physics tool offered no route to the table. Confirmed | Fixed (`f8bec16`): `rename` writes through `put` and shows a write's own refusal on the box that was typed in. No row stands in for the whole table any more. `FIELDS` has a `physics.names` entry labelled "Variable names", so the card routes through `tool_of` to the tool. The table is wrapped in an anchor named `field-physics-names`, so Go to focuses its first box |
| 5 | Nit | `src/nanopnp/gui/web/physics_tools.py:782` | Axis 2 (§5.3.1: a refused edit writes nothing, and the pane shows what the file holds). After a refused name, the invalid text and its error stayed in the box. A later write in another row then wrote the file without that name, and the refused box still showed it in red. Confirmed | Fixed (`f8bec16`): after a successful write, every other row is set back to the file's table and its error is cleared. A refused write leaves its error on the row that was typed in until the next write |
| 6 | Nit | `src/nanopnp/io/models.py:791`, `src/nanopnp/api/project.py:1374` | Axis 2 (§5.3.1's NOTE on the identifier: adding a key moves the version). `Project.set_value` wrote `physics.names` into a file that kept its `physics-model/v0.6` header. A v0.7 install would then refuse `names` as an unknown key, not as a newer format. Confirmed | Fixed (`f8bec16`): `_checked_write` writes a model file whose header is an earlier identifier under the current one. `_checked_study` does the same for a study through `current`. Accepting `names` under a `v0.6` header when reading is unchanged: the NOTE reads such a file "as its upgrade" |
| 7 | Nit | `src/nanopnp/post/definitions.py:463`, `src/nanopnp/pipeline/checks.py:1234` | Axis 2. With an empty table, resolution now refuses fields that clash under the library's own names, such as an installed model's field called `exp`, and the message dropped the remedy. The NOTE makes this refusal normative: "two of the fields the model stores … SHALL be refused" at resolution, with no exception for an empty table. Earlier only a formula over the run was refused, and the changelog did not say so. Confirmed | Fixed (`f8bec16`): the hint is given wherever the table can resolve the clash, an empty table included. It is not given for two keys of one library name, such as `c_Na` from `Na` and `Na+`, because the table renames those as one. `changelog.d/wp7.18.md` says that such a case is now refused at resolution |
| 8 | Nit | `src/nanopnp/sweep/plan.py:219` | Axis 2 (D9: nothing a user must change; the changelog lists the format's move). The v0.8 identifier moves every case's hash, so a sweep plan made before the upgrade is refused against an unchanged base case. The message said the case was different. The refusal is right, because a plan keyed on the old hash cannot vouch for its members. The wording and the changelog were not. Confirmed | Fixed (`f8bec16`): the refusal says that the case was edited, or that a release keying cases differently made the plan. The changelog says to re-plan such a sweep |
| 9 | Nit | `src/nanopnp/post/definitions.py:657` | Axis 2 (RUL-7.05-1). The claim is that a key held by both the whole-domain set and the fluid set is merged silently. | Refuted: `SolutionFields.__post_init__` (`src/nanopnp/post/fields.py:153`) refuses "the field … is held by both sets" when the object is built, and the reader turns that into a refusal naming the file. `for_fields` cannot receive such a pair |
| 10 | Nit | `tests/tier1/test_physics_model.py:152` | Axis 1 (§8.2.13 N1; `CLAUDE.md`, *Testing*). The new test `test_fr39_a_name_typed_in_variable_names_is_the_studys_table_and_a_clash_writes_nothing` has two halves. The first repeats what the suite's existing FR-39 test already checks through the new `EDITS` entry `("physics.names", {"phi": "V"})`: a value set through the suite is the study's resolved value. The second tests a schema refusal, which is not a numerical or physical gate. FR-39's traceability row names only the first claim. Confirmed | Test dropped (`890243b`, `test: drop tests outside the test scope`). The `EDITS` entry keeps FR-39's row true. The plan's *Verification* row still lists "a clash writes nothing", as delivered |
| 11 | Doubt | `tests/tier1/test_names.py:202`, `tests/tier1/test_case_schema.py:383` | Axis 1 (§7.1's NOTE on the test scope: a refusal is tested only where it is a numerical or physical gate). VER-93 (c) tests that the schema refuses `{phi: 1x}` and `{phi: V, p: V}`. The new VER-47 test checks that other identifiers are refused. Both are input refusals, but VER-93's text, born in this package's plan, and VER-47's text name them. The resolution refusals of (c) catch the clash that D3 exists for. The swap and unused cases catch a silent misread. Removing the two schema cases would mean amending VER-93 | Left to the author. *Recommendation:* keep the tests as VER-93 and VER-47 now require them. At the next amendment of VER-93, drop "a value that is no name and two keys of one value by the schema" from (c), and drop the two schema cases with it |

The drop commit is `890243b`. The fix commit is `f8bec16` (`fix: close the review gaps in the fields' names and the
Variable names tool`). This report is its own commit. Every other new test is in scope:

- VER-93 (a), (e) and (g) test cache keys, the store and case resolution.
- VER-93 (b), (c)'s swap and (f) test whether a formula reads the right array, the silent failure that the package
  could introduce.
- VER-93 (d) holds the fields that the resolution check lists equal to what the fields file stores.
- The VER-71 change classifies the new leaf.
- The swept `v0.6` → `v0.8` identifiers change no assertion.

## Checked and found true

- **The table keys nothing (D4; RUL-P7.2-1).** `CaseArtefact` deletes `physics.names` after the dump. The field is
  always present because its default is `{}`. Stages 11 and 12 key on that hash, and the report keys on hashes alone.
  `_run_key` adds the table only where it is not empty, so a case without one keeps its folder. VER-93 (g) recomputes
  that key by the earlier formula. `_run_key` has one caller.
- **The names (D2, D3; §3.1's NOTE).**
  - `symbol(key, names)` looks up the library's stem, so a vector's components and a current density's size follow
    the name.
  - `field_names` reserves `r`, `z`, `F`, `speed` and `space_charge`. It offers a scalar its name, a vector its two
    components, and a density its size as well.
  - A number of the record keeps `symbol(key)`.
  - `_library` writes `speed` and `space_charge` from the names returned, in m/s and C/m³. The space charge is
    `F·Σ zᵢ cᵢ` with each `cᵢ` under its model name, the sign carried by `(zᵢ)`.
  - `unused` compares the table's keys with the library's stems, so a swap is read swapped, as (c) shows against the
    unswapped arrays.
- **The fields listed before a run.** `field_keys` matches `fields_of`. It lists each non-`number` field by
  `attribute_name`, gives 2 components to `vector_h1`, and adds a density for each species only where
  `solves_transport`. That is `current_densities`' own condition, and VER-93 (d) checks it with flow and without.
- **The format (D5; G6).** `current()` turns `v0.6` into `v0.8` before the retired check and before validation, so
  `v0.5` is still refused with its migration and any other identifier is still refused, naming both. A study's
  `models:` path tests `current(schema)`. A physics model file under `v0.6` is accepted; the other two kinds stay at
  `v0.6`.
- **A leaf's constraints.** `field_at` passes the field's metadata, such as `AfterValidator`, `Gt` or
  `allow_inf_nan`, to the leaf's check as `Annotated[annotation, *metadata]`. It resets the metadata when it walks
  into a mapping's entry, so `solid_permittivities.<solid>` keeps its own entry type.
- **Constraints.**
  - `physics/` is unchanged (QR-13). The shell calls `field_names` and computes no name.
  - The new edges, `pipeline → post`, `post → physics` and `gui → pipeline`, are rows already.
  - `post/export.field_keys` imports no backend.
  - No form, flux, measure, quadrature or tolerance changes.
  - `Registrar.API_VERSION` stays, since no door or record moves.

## Not assessed

- The Variable names tool in a browser: this container has no Chromium, so `test_gui_screens`' browser tests and the
  `names-*` render shots were not run. Findings 3 to 5 were checked by reading `write`, `card`, `tool_of` and
  `go_to`. They should be seen drawn at the land.
- The Tier 2 files that the sweep edited (`test_named_models`, `test_pipeline_2wcd`, …), which the land runs.
