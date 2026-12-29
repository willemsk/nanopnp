# WP8.31 — The library of models

**Status: delivered, 22 December 2026.** Drafted on 21 December 2026 at `6ea06be` and finished the same day at `fa6c082` by
Fable 5.2 at high, for the package's signals, the drafting helper resumed with the author's answers; its review's
findings fixed at `928ac93` by a fresh helper, Fable 5.2 at high, the plan then over its word caps as ruled
(RUL-8.31-4). Lanes: serial (D11). Inherits the Phase 8 plan's
entry, its criteria 22 and 23 and its open decision 14,
[WP8.20](wp8.20-the-frame-tightened-and-made-robust.md)'s clone, rename and delete, [WP8.22](wp8.22-undo-and-redo.md)'s
history and [WP8.27](wp8.27-continuum-and-physics-a-second-pass.md)'s parameter sets.

**Delivered.** For any model the library names its studies, sweeps, forks and pairings and what it is built on (QR-13);
`staleness` says which finished runs an edit left out of date and `impact` which it would; a model of any kind can be
forked, sent back to its source and tidied away; and a model comes from the project, the user's library or five shipped
models, with its source recorded and an update offered value by value (FR-50, FR-25, FR-32, FR-38). `nanopnp model`
gives each from the command line. VER-119 (a) to (j) holds in `tests/tier1/api/test_project_forks.py`,
`test_project_stale.py` and `test_project_library.py`; §5.3.1's and §5.3.5's NOTEs are amended. Live: every write of a
model goes through `set_values`, which on a fork drops what equals its source; `renames.yaml` is tracked by no history;
no call writes the presets, and a changed one raises its `version`; a study over `pnp-nacl` sets its own continuation.
[What the build found](../../../knowledge/07-software-stack/when-a-recorded-run-is-out-of-date.md). Open:
[REV-8.31-1](../../project/review/REV-8.31-1.md), [the review](../../code_reviews/wp8.31-2.md)'s.

Measured (claude/elegant-euler-1cbilw), against an estimate of 2 sessions, 8 to 16 agent hours and 2 touches:
1 session, 12 sub-agents, 3.4 agent hours, 6 touches; claude-fable-5-2 0.31 M out, 40 M cached, claude-opus-5-6
0.39 M out, 44 M cached, claude-sonnet-5-6 0.01 M out, 1 M cached. One build window read 11,129 words, over the
10,000-word limit.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.31 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** nanopnp gains a library of models, with no screen yet: the screens are the next package. For any
model it says which studies, sweeps and forks use it and what it is built on. A run is marked out of date when a
model it used has changed in a way that would change the run, and you can ask first which studies and finished
runs an edit would leave so. A model of any kind can be forked: the fork holds only what it changes,
follows its source, and sends its changes back once you have seen which studies they change. Unused models are
tidied in one step. As you chose, your own library lives in your nanopnp folder; three physics models and a starter
pore ship ready-made; and an offered update lists only what its source changed, keeping your own edits. Commands do
the same from a terminal.

**Cost.** About 2 sessions, 8 to 16 agent hours, and 2 more times you act: this plan's merge and the package's. No
screen changes, so no digest. Nothing new is installed.

**What could go wrong.** A model taken from outside holds its values twice in its file, as taken and as now, so it is
longer to read by hand. The starter pore is a toy geometry a new user may take for a recommended one; the guide
says so. A molecular variant now accepts any change of its values; the screens hold those fields until the next
package.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:* merge;
your three choices are in.

## Execution brief

**Scope.** The entry: FR-50 in the library and on the command line, Tier 1, with no screen (BC11); criteria 22 and
23; one package, no check left out to meet the plan's caps (RUL-8.31-4). **Depends on** nothing unmerged. **Pointers:** FR-25, FR-32, FR-38, FR-39, FR-50; QR-13; §8.2.17 S11; §8.2.39
AO3; VER-111 (a); WB-107, WB-130, WB-134 to WB-137, WB-139; RUL-P8.6-1, RUL-P8.6-2, RUL-P8.6-4; RUL-8.27-2.
**Amended with the plan:** VER-119, new, with Appendix A's FR-50 row; [the ruling record](../../../specification/history/wp8.31-the-library-of-models.md)
(RUL-8.31-1 to RUL-8.31-4); the Phase 8 plan's entry and open decision 14. **Amended with their items:** §5.3.1's NOTE
on model files (items 1, 3, 6 and 7) and §5.3.5's on the project (items 1, 2 and 5).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Who uses a model | `ProjectModels.used_by`, `built_on`, `studies_of` and `unused` read `_naming` and `built_with`, and `delete` refuses from `used_by`. A model is **in use** where a study or its sweep names it, a fork in use follows it, or a continuum model in use is built alone over it; a copy uses nothing | FR-50; QR-13; WB-137; decided by the plan |
| D2. A stale run | A run is stale where its recorded models, read now under its recorded study, give another case than its record; VER-119 (b) lists what does and does not make one stale, and no such read raises. A sweep's point is judged by its own run, a value the study or its point sets itself is the study's, and a project's parameter set counts by its text, any other input by its path. `rename` appends to the project's `renames.yaml`, which no undo rewrites | FR-50; WB-139; criterion 22; VER-111 (a); RUL-8.27-2; decided by the plan |
| D3. An edit's impact | `impact` gives the model's studies and their finished runs, a sweep's points among them, that record it or a fork of it and are not stale; with `values`, exactly the runs stale once they are set. It writes nothing | WB-139; criterion 22; decided by the plan |
| D4. A fork | A fork is `variant_of` with `linked: true` on any kind: it holds what it changes over a source that is no fork, and forking a fork makes a sibling. `set_values` on a fork writes its own value, drops one equal to the source's, and with `None` follows the source, so a caller that removes a value to mean its default writes the default there. AO3's two limits go: a molecular fork holds any value of its kind, and a source may hold `charge.edits` | FR-50 ("a model of any kind"); WB-136; §8.2.39 AO3 extended; one key reads every file since v0.6; one level leaves no cycle; decided by the plan |
| D5. Fork for a study, send back, tidy | `fork_for_study` forks a study's model and names the fork in the study. `send_back` moves the fork's values into its source; with `check` it writes nothing and returns the values, the studies of each model they change and D3's runs. `tidy` deletes the listed unused models or refuses all, naming each that a study, a sweep, or a fork or pairing of a model not listed names. Each is one call, its files staged and checked before one is replaced | WB-136, WB-137; WB-107, one write a step; criterion 22; decided by the plan |
| D6. The three sources | `Project.library` lists the project's models, the user's library and the presets, the latter two project folders with no study. `take` copies a model in through the import's `copy_model`; `save` writes its merged values whole into the user's library, made at the first save. Each brings the model's inputs and, refused, leaves every file as it was. No call writes the presets | FR-50; FR-32; §8.2.17 S11; WB-135; criterion 23; decided by the plan |
| D7. Where the user's library lives | `core/paths.py:library_root()`: `$NANOPNP_LIBRARY`, else `library/` in `config_root()`, printed by `nanopnp --env`. The setting and *Open my library* are WP8.32's | Open decision 14; ruled by the author (RUL-8.31-1) |
| D8. The presets | `data/library/` ships the physics models `epnp-ns-nacl`, `pnp-ns-nacl` and `pnp-nacl`, each NaCl at 0.15 M and zero bias, and a starter pore: the molecular model `no-structure`, which holds no value, and the continuum model `cylinder-2nm`, the quick-start's pore | Open decision 14; WB-139; ruled by the author (RUL-8.31-2) |
| D9. The recorded source and an update | A model file gains `version`, a library model's positive integer, 0 where absent, and `origin: {library, name, version, values}`, `values` the source's as taken; neither keys anything. `update` lists each value the source changed since, as taken, here and there, whatever its version; `take_update` writes those rows, so a value edited here stays unless its row is taken. An update never carries the contents of a file changed under its name; a taken row naming another input brings that file in | Open decision 14; FR-50; FR-32; WB-135; criterion 23; ruled by the author (RUL-8.31-3) |
| D10. The command line | `nanopnp model` with ten actions, each a thin call that takes `--json`; `send-back`, `tidy` and `update` print what they would change and write only with `--yes` | The entry; QR-13; open decision 11's precedent; decided by the plan |
| D11. Lanes | Serial, about 550 min: lanes A (item 5, 95 min) and B (item 7, 125 min) give about 470 min, and 80 min saved is under a quarter; items 6 and 7 read items 5 and 3 | *Does it pay* fails; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `6ea06be`, which `fa6c082` and `928ac93` leave as they were; the review's were read at `928ac93`.

**D1.**

- `api/project/models.py:ProjectModels._naming(kind, name)` lists each study, study's sweep
  (`sweeps/<study>.sweep.yaml`, by `values` and `assignments`) and variant that names a model, with the holder and key
  to rewrite; only `rename` and `delete` call it. `delete` sorts the names into studies, sweeps, linked variants and
  `built_with` pairings and refuses with "<name> is used by …"; a copy (`linked: false`) loses its `variant_of`.
  `used_by` returns those four lists as a record, and `delete` reads it.
- `ProjectModels.molecular_for(name)` gives the molecular model a continuum model is built alone over: the pairing,
  else the first study naming both, else the project's first. `own_outline(body)` says where it reads none.
- No public read names a model's studies.

**D2, D3.**

- `pipeline/run.py:input_files` records each model file a run read as `models.<kind>`, and a linked variant's parent
  as `models.<kind>.parent`, each `{path, sha256}` with the path absolute, in the manifest's `inputs.files`;
  `inputs.overrides` holds `{path: {model, study}}`; a parameter set named by a path is recorded under
  `electrolyte.parameters` or `electrolyte.corrections.<name>.model` (`pipeline/case.py:_correction_files`), an
  installed set under no role.
- `pipeline/run.py:read_run(directory)` returns the run's case, manifest and record, the case's inputs moved to the
  folder the run now stands in (`_moved_case`), so a project moved or exported reads its own inputs. A run's
  `case.yaml` is the whole resolved case without `models:`.
- `io/models.py:_resolve` builds a study's case as `_merge_all(model bodies, study)` and its view from
  `_prune(study, "", kinds)`; `_compare(first, second, "", kinds, found)` lists each differing leaf a named kind
  owns. `read_model_file(kind, path).body` is a fork's own values over its source's. The staleness read reuses
  these four on the recorded case, with no new merge rule. `overrides` holds only the leaves where the study's
  case differs from its models' (`differences`), so a value the study or a sweep's point sets at the model's own
  value is in no manifest: the study's file (`leaves(_body(…))`) and a member's record hold those paths.
- Tried on the charged tube walked to its mesh, the study overriding the concentration: the rebuilt case equals the
  record (23 ms); the model's concentration changed under the override reads no difference; its bias changed reads
  `boundary_conditions.bias_V` (0.05, 0.123), and the study's own concentration changed after that the same one
  difference. Of a two-point sweep of the bias, the point at the model's own value recorded no override.
- `io/store.py:Store.run_directory` puts a study's run at `runs/<study>/<short key>` and a walk stopped early at
  `upto-<stage>-<short key>`; `ProjectRuns.of(study)` lists both. A sweep's point, its case named
  `<study>-<point id>` (`sweep/plan.py:build_plan`), runs in `runs/<study>-<point id>/`, which `of` does not list:
  `ProjectRuns.sweeps(study)`, `sweep/collect.py:read_members` (each member's `directory` and `assignments`) and
  `ProjectRuns.member` reach it, as `api/project/scripts.py:_study` does to find a run's study. A member records no
  case file (`api/sweep.py:_run_point`). `ProjectRuns.state` reads `unsolved` where `record.artefacts` holds no
  `solve`.
- `ProjectModels.rename` rewrites every file that names the model and the project file's `built_with`, `layers`,
  `open` and `current`; a run's manifest keeps the old path, and nothing records the rename. An undo puts back each
  key of the project file its step changed (`gui/workbench/history.py:_set`; VER-111 (a), byte for byte) and each
  file of `History.tracked`, so a record kept in either is undone with the rename. `ProjectFile` forbids unknown
  keys, and `transfer.py:_write_export` copies the project file and the results file by name.
- `materials/corrections.py:own_sets(folder)` lists the project's own parameter sets, the `inputs/*.yaml` that load
  as correction files, which the history tracks alone among the inputs (WB-107, WB-130). `core/hashing.py:file_hash`
  raises on a missing file.
- `_checked_write` checks a continuum or physics model leaf by leaf, so two models that each read can be refused
  together by `validate_mapping`.
- Under the registered model `poisson`, the study holding `numerics.continuation: none` and `outputs: [fields]`, the
  charged tube's first solve takes 1.4 s and each next 0.2 s, and a two-point sweep 1.3 s.

**D4, D5.**

- `io/models.py:_variant_of` refuses `variant_of` on a continuum or physics model; `_read_model_file` refuses a
  linked variant that holds a leaf other than `VARIANT_PATH` (`charge.edits`), a parent that is a variant (which
  ends a cycle) and a parent that holds `charge.edits`, and merges the variant over its parent with `_merge`; without
  `exposes:` a linked variant exposes what its parent does. `ModelFile` carries `variant_of` and `parent`.
- `ProjectModels.set_values` refuses any path but `charge.edits` on a linked variant, and `charge.edits` on the parent
  of one; `save_variant(parent, name, edits, copy=False)` is the one maker of a variant; `derive` writes a full copy
  of the merged body with no `variant_of`. `_checked_write` stages a file beside its place, reads it as a study
  would and replaces the old one.
- `api/project/problems.py:changes` already lists a variant's differences from its parent for any kind.
- `tests/tier1/api/test_project.py:test_fr38_a_linked_variant_follows_its_parent_and_a_copy_does_not` asserts the two
  refusals D4 ends; `test_ver110_b_…` asserts `delete`'s words, which stay.
- `gui/workbench/suites/molecular.py` refuses a write to a linked variant's tools itself (`LINKED_HELD`) and holds
  their fields; its `_put_edits` writes an emptied list as `None`. The screens read a model's merged body
  (`gui/web/builds.py:_read_body`), and `MolecularModel.parent` reads `variant_of` through `read_model_file`.
- Three raw reads of a model's file (`_body`) in `api/project/` miss what a fork reads from its source:
  `physics_case`'s `own_outline`; `choose_physics`, which deletes a value it refuses and which
  `gui/web/physics.py:PhysicsModel.choose` calls; and the `exposes` of `derive` and `save_variant`'s copy.
  `problems.reset`, `_naming`, `ProjectFolder.bodies` and `transfer.py`'s copies act on the file's own keys, as a
  fork needs. The schema's default for `charge.edits` is `[]`.
- `ProjectStudies.set_value(name, "models.<kind>", model)` writes the study through `_checked_study`, staged and read
  as a case.
- `charge/protonation.py` writes its own `variant_of` record from the case's `charge.edits` and reads no model file,
  so FR-38's record of a variant is unchanged.

**D6 to D9.**

- `api/project/transfer.py:_Importer.copy_model(file)` copies a model file into the project with its inputs
  (`rebase`, through `ProjectInputs.add`, which refuses a different file of an input's name) and a linked variant's
  parent with it; `model_name` reuses an identical file and else takes `<name>-2`. The clean-up of a refused
  import, each file written, each input copied and the index, is `import_case`'s own, around the importer.
- `Project.open(folder)` writes the project file only where `ProjectFolder.index()` found a file the index lacks;
  `Project.create` makes the folders in a missing or empty folder.
- `core/paths.py:config_root()` is `$NANOPNP_CONFIG`, else the platform's user folder, which holds the settings,
  themes and recent projects; `DATA_DIR` is the wheel's `nanopnp/data` (`pyproject.toml` force-includes `data/`),
  else the checkout's `data/`. `cli/workbench.py:_env` prints each location.
- `io/models.py:HEADER_KEYS` is `("schema", "name", "exposes", "variant_of")`; no header key enters the merge, a
  hash or a key, and `METADATA_KEYS` keeps them out of `Project.changes`.
- The schema's default for each `electrolyte.corrections.<name>.model` is `none`, for `physics.model` `epnp-ns`, and
  for `physics.solid_permittivities` empty; `physics/registry.py` registers `epnp-ns`, `pnp-ns`, `pnp`, `pb`,
  `pb-linear` and `poisson`; `data/corrections/` ships `willems2020_nacl` alone. `ProjectModels.choose_physics`
  writes what a registered model needs changed. A physics preset names no input file.
- `Project.import_case` of `examples/01-quickstart/quickstart.case.yaml` writes a molecular model holding `schema`
  and `name` alone and a continuum model holding `geometry.pore`, `geometry.membrane`, `geometry.reservoir` and
  `numerics.mesh: {maxh_nm: 4, wall_h_nm: 0.35}`; `ProjectStudies.new` pairs the three.
- `api/project/transfer.py:_export_plan` copies each indexed item's file, rewriting only the input paths
  `rewrite_inputs` knows, so a header key goes with its file.

**D10 and the record.**

- `cli/parser.py` registers each command module's `register(subparsers)`; `cli/workbench.py:_register_project` holds
  `nanopnp project`'s actions, each handler opening the project and printing through `_emit(payload, lines,
  as_json=)`. The command-line reference is generated from the parser.
- `core/public.py:PUBLIC` and `cli/reference.py:API_SECTIONS` list each public class of `api/project/`, the latter
  under *Projects*. `api/` already imports `io`, `core` and `pipeline`, so `docs/project/modularity-layering.yaml`
  gains no edge.
- VER-118 is the last identifier of `specification/07-verification/02-tier-1.md`. Appendix A's FR-50 row reads "None
  yet".
- The package names no library API new to the code: PyYAML, Pydantic and the standard library, as the modules it
  changes use them.

### Implementation details

**The calls** (`ProjectModels`, then `ProjectRuns`, then `ProjectLibrary`, new in `api/project/library.py`):

| Call | Returns |
|---|---|
| `used_by(kind, name)`; `built_on(kind, name)`; `studies_of(kind, name)`; `unused()` | `ModelUsers`; `BuiltOn`; the studies naming the model or a fork of it, by a sweep too; each `(kind, name)` not in use |
| `impact(kind, name, values=None)` | `Impact` |
| `fork(kind, source, name, values=None)`; `fork_for_study(study, kind, name)` | The fork's file |
| `send_back(kind, name, *, check=False)`; `tidy(models)` | `SentBack`; None |
| `staleness(run)`; `stale(study)` | `Staleness`; the study's finished runs that are stale, its sweeps' points among them |
| `models(source=None)` | A tuple of `LibraryModel` |
| `take(source, kind, name)` | The name taken: an identical file reused, a different one of its name stored as `<name>-2` |
| `save(kind, name, *, as_name=None, replace=False)` | The library's file; a taken name is refused without `replace`, which writes the next `version`; the project's model takes the saved one as its `origin` |
| `update(kind, name)`; `take_update(kind, name, paths=None)` | `Update`, or None where the model has no origin, its source is gone or nothing changed; None |

**The records** (frozen dataclasses, each with `summary()` as plain data, beside the class that returns them):

| Record | Fields |
|---|---|
| `ModelUsers` | `studies`, `sweeps` (each the study whose sweep names the model), `forks`, `pairings` (continuum models), each a tuple of names; `any` |
| `BuiltOn` | `source` (the model a fork follows), `copy_of`, `molecular` (None where the model draws its own outline or is no continuum model), `origin` |
| `Staleness` | `changes`, a tuple of `(kind, model, path, recorded, now)`; `sets`, the changed or missing parameter sets' paths; `missing`, each `<kind>/<name>` the project no longer holds; `stale`, true where any is non-empty |
| `Impact` | `studies`; `runs`, the folders, relative to the project, of runs whose record names a solve |
| `SentBack` | `values`, a tuple of `(path, source's value, fork's value)`; `studies`; `runs` |
| `Origin` | The header's `origin`, key for key |
| `LibraryModel` | `source` (`project`, `user` or `presets`), `kind`, `name`, `version` (None for a project's own), `origin`, `newer` (true where `update` lists a row) |
| `Update` | `version`, the source's now; `rows`, a tuple of `(path, taken, here, there)`, one for each path where `there` differs from `taken` |

**Item 1, the project's `renames.yaml`:** a list of `{kind, from, to}` beside the project file, which `rename`
appends to, the export copies and no history tracks. `ProjectFolder.now_named(kind, name)` gives the held model a
recorded name stands for: the name where held; else the first held name reached along the kind's renames from
`from` to `to`; else the nearest reached along them in either direction; else None.

**Item 1, a model file's header:**

```yaml
schema: nanopnp/physics-model/v0.8
name: nacl-1m
version: 2                      # a library model's own
variant_of: {model: epnp-ns-nacl.yaml, linked: true}   # a fork
origin:                         # written by take and save
  library: presets              # or user
  name: epnp-ns-nacl
  version: 1                    # 0 where the source carried none
  values: {electrolyte: {…}, boundary_conditions: {…}, physics: {…}}
```

`version` and `origin` join `HEADER_KEYS`, and `ModelFile` carries both. A `version` that is no positive integer and
an `origin` of another form are refused naming the file, as `variant_of` is. `values` is the source's
`read_model_file(kind, path, rebase=False).body`, each input path written as the project's copy names it.

**Item 3, a fork read and written:** `_read_model_file` merges any linked variant over its source and keeps one
refusal, a source that is itself linked. `fork` of a fork reads the fork's own body and its `variant_of.model`, and
writes both under the new name. `set_values` compares a fork's value with the source's by `_compare` on the two
merged bodies. `save_variant` calls `fork` with `charge.edits`, or `derive` with `copy`. `choose_physics` reads the
merged body and writes through `set_values`, on a fork giving each value it would remove its schema default.
`physics_case` reads `own_outline` from the merged body; `derive` and `save_variant`'s copy take the exposed list
as `set_exposed` finds it. `suites/molecular.py:_put_edits` writes an emptied list as `[]` on a linked variant.

> **Outcome — a fork's value compared leaf by leaf.** `set_values` drops a leaf that is the source's or, where the
> source holds none, the schema's default, unless the source lacks an optional block the leaf would switch on (`charge`,
> for the pH). A block set whole writes the default of each value of the source it leaves out, which the merge would
> else bring back, and refuses where one has no default. A copied variant keeps its `variant_of`, by a helper `derive`
> shares.

**Item 5, the staleness read** (`ProjectRuns.staleness`):

1. `read_run(run)`; `kinds` are the `models.<kind>` roles of `manifest.inputs["files"]`. With none, the run is
   current.
2. Find each recorded model: `now_named(kind, the stem of its recorded path)`. One not found goes to `missing`; one
   that no longer reads is a change at its file, the reader's sentence as `now`. Either leaves `kinds`, so the
   study keeps its recorded values.
3. Fast path: where step 2 found every model, each file's `file_hash` is the recorded one, each fork's source's is
   the recorded `.parent`'s (neither side holding one counts as equal) and step 6 finds nothing, return an empty
   record.
4. `study = _prune(dump of the recorded case, "", kinds)`, then the recorded case's value, put with `_put`, at each
   path a kind of `kinds` owns among `inputs.overrides`, the leaves of the run's study file as written now and, for
   a sweep's member, its record's `assignments`.
5. `now = validate_mapping(_merge_all(bodies in MODEL_KINDS order, study))`, each body `read_model_file(kind,
   path).body`; `_compare(recorded dump, now dump, "", kinds, found)` gives `changes`, each path's kind from
   `owner_of`. A refused merge is one change: the refusal's first case path and, as `now`, its sentence.
6. `sets`: each role beginning `electrolyte.` whose file, at its place under this project as `read_run` moved it,
   is gone or has another `file_hash` than recorded.

`ProjectRuns` takes `scripts.py:_study`'s walk, which gives a run's study and, for a sweep's point, its member;
`stale` and `impact` list a study's runs by `of` and by the members of each of `sweeps`. `impact(…, values=)` runs
steps 4 and 5 with the model's body edited in memory as `set_values` would edit it.

> **Outcome — the shared charge block, and a study that has since changed its models.** `charge` is the one optional
> block that models share. Of a study's recorded values in it the defaults are left out, and the block's coming or going
> counts as a change even where each value in it is its default, which `_compare` passes over. `impact` reads every
> study's runs, so a run whose study has since named another model counts, as `staleness` reads it. A refusal of the
> models together may name no case path; its change is then named after the first model whose file changed.

**Item 6, send back:** the studies returned are `studies_of` each model, the source or another fork of it, whose
merged body differs once the values are in the source. The source and the fork are staged, both checked, then both
replaced.

**Item 7, the presets** are `data/library/`: `nanopnp-project.yaml` indexing every file, `models/molecular/no-structure.yaml`,
`models/continuum/cylinder-2nm.yaml` and `models/physics/<name>.yaml`, each `version: 1`. `cylinder-2nm` holds the
quick-start's `geometry` and `numerics.mesh`. `epnp-ns-nacl` holds NaCl's two species, `concentration_M: 0.15`,
`parameters: willems2020_nacl`, the five property corrections' `model: willems2020_nacl`, `steric: {model:
borukhov}`, `bias_V: 0.0`, `physics.model: epnp-ns` and `solid_permittivities: {protein: 20.0, membrane: 3.2}`, with
a comment citing PHY-20. The other two are that file with each correction's `model` set to `none`, then after
`choose_physics(name, "pnp-ns")` and `"pnp"`, written once in a scratch project and committed. `ProjectLibrary`
opens the presets and the user's library with `Project.open`, the latter only where its project file exists; `save`
makes it with `Project.create`.

**Item 7, whole or not at all:** `take`, `save` and `take_update` run inside `import_case`'s clean-up, made a
context manager in `transfer.py`, and bring each input in through `_Importer.rebase`: `save` into the library's
`inputs/`, `take_update` for a taken row that names an input the project lacks.

> **Outcome — a PNP study sets its own continuation.** `pnp` admits `numerics.continuation: none` alone and the key is
> the study's, so a study over `pnp-nacl` is refused at its run until it sets the key; the guide says so. The version an
> origin records moves only once every row is taken. `Project.create`'s and `open`'s folder work moved to `folder.py`,
> which the library opens the other two sources by without writing them. The records join the public names with
> `ProjectLibrary`.

**Item 9, the commands** (`cli/models.py`, new, registered in `cli/parser.py`), each `nanopnp model <action> PROJECT`
and then:

| Action and arguments | Calls |
|---|---|
| `list [--source project\|user\|presets] [--unused]` | `library.models`, `models.used_by`, `models.unused` |
| `users KIND NAME` | `used_by`, `built_on`, `impact` |
| `stale [STUDY]` | `runs.stale`, `runs.staleness` |
| `fork KIND SOURCE NAME [--study STUDY]` | `fork`, or `fork_for_study` |
| `send-back KIND NAME [--yes]` | `send_back(check=not yes)` |
| `tidy [--yes]` | `unused`, `tidy` |
| `take KIND NAME --from user\|presets` | `library.take` |
| `save KIND NAME [--as NAME] [--replace]` | `library.save` |
| `updates` | `library.models`, those `newer` |
| `update KIND NAME [--yes]` | `library.update`, `library.take_update` |

> **Outcome — `fork --study` checks its source.** The study says which model is forked, so `SOURCE` given with
> `--study` is refused where the study does not name it. `list` shows a project's model with its users, and a library's
> with its version.

### Work items

- [x] 1. `io/models.py` (`HEADER_KEYS`, `ModelFile.version` and `origin`, their refusals), `io/project.py:RENAMES_FILENAME`, `api/project/folder.py` (`note_rename`, `now_named`), `api/project/models.py:rename`, `api/project/transfer.py:_write_export`, `core/paths.py:library_root`; §5.3.1's NOTE for the two keys and §5.3.5's for `renames.yaml` and the library's place (D2, D7, D9); done when `tests/tier1/api/test_models.py` and `tests/tier1/api/test_project.py` pass. **Executor:** main
- [x] 2. `api/project/models.py`: `ModelUsers`, `BuiltOn`, `used_by`, `built_on`, `studies_of`, `unused`, `tidy`, `delete` over `used_by`; §5.3.5's NOTE (D1, D5); done when VER-119 (a) and (f) in `tests/tier1/api/test_project_forks.py` and `tests/tier1/api/test_project.py` pass. **Executor:** main
- [x] 3. `io/models.py:_variant_of` and `_read_model_file`; `api/project/models.py`: `set_values`, `fork`, `fork_for_study`, `save_variant` over `fork`, and `choose_physics`, `physics_case` and `derive` on a fork; `gui/workbench/suites/molecular.py:_put_edits`; the two refusals of `test_fr38_a_linked_variant_follows_its_parent_and_a_copy_does_not` become writes; §5.3.1's NOTE and Appendix A's FR-38 row (D4, D5); done when VER-119 (d) and (j) in `tests/tier1/api/test_project_forks.py`, `tests/tier1/api/test_project.py`, `tests/tier1/api/test_models.py` and `tests/tier1/gui/test_gui_molecular_side.py` pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `api/project/runs.py`: `Staleness`, `staleness`, `stale`, with `api/project/scripts.py:_study`'s walk moved in; `api/project/models.py`: `Impact`, `impact`; §5.3.5's NOTE (D2, D3); done when VER-119 (b) and (c) in `tests/tier1/api/test_project_stale.py` and `tests/tier1/gui/test_gui_history.py` pass. **Executor:** main
- [x] 6. `api/project/models.py`: `SentBack`, `send_back`; §5.3.1's NOTE (D5); done when VER-119 (e) in `tests/tier1/api/test_project_forks.py` passes. **Executor:** main
- [x] 7. `api/project/library.py`, `api/project/transfer.py` (`import_case`'s clean-up shared), `Project.library` in `api/project/__init__.py`, `core/public.py:PUBLIC` with `nanopnp/__init__.py`, `cli/reference.py:API_SECTIONS`, `data/library/`; §5.3.1's NOTE (D6, D8, D9); done when VER-119 (g), (h) and (i) in `tests/tier1/api/test_project_library.py` and `tests/tier1/api/test_public_api.py` pass. **Executor:** main
- [x] 8. Compaction checkpoint. **Executor:** main
- [x] 9. `cli/models.py`, `cli/parser.py`, `cli/workbench.py:_env` and `_environment`; the command table's row in `docs/guide/running.md` (D7, D10); done when `tests/tier1/cli/test_cli.py` passes and `uv run just docs` builds. **Executor:** main
- [x] 10. `changelog.d/wp8.31.md`; a section *A project's library of models* in `docs/guide/python.md`, which says the starter pore is a toy geometry; a note in `knowledge/07-software-stack/` with its `knowledge/log.d/` entry; done when the code and review say so. **Executor:** main

### Verification

Each test builds its project in `tmp_path` as `tests/tier1/api/test_project.py:_named_project` does, and solves the
finished runs VER-119's opening lists under `poisson`; the two `gui` files use their `bench`.
`monkeypatch.setenv("NANOPNP_LIBRARY", …)` names the user's library. The oracles are hand-written lists, files'
bytes and stage keys (`test_project.py:_keys`), with no tolerance. Each file runs as `uv run pytest <file>`.

| Test file | Tier | Identifiers |
|---|---|---|
| `tests/tier1/api/test_project_forks.py` | 1 | VER-119 (a), (d), (e), (f), (j) |
| `tests/tier1/api/test_project_stale.py` | 1 | VER-119 (b), (c) |
| `tests/tier1/api/test_project_library.py` | 1 | VER-119 (g), (h), (i) |
| `tests/tier1/gui/test_gui_history.py` | 1 | VER-119 (b), the history's undo of a rename |
| `tests/tier1/gui/test_gui_molecular_side.py` | 1 | VER-119 (j), a fork's last edit removed |
| `tests/tier1/cli/test_cli.py` | 1 | One smoke test of `nanopnp model`'s actions (N1) |

### Out of scope

- Every screen, the stale mark and the setting for the library's folder: WP8.32.
- A source in another project, which WB-136 names: the project's re-plan after Phase 8's close.
- A structure, profile or mesh whose contents changed under its name, which D2 and D9 read by its path: the
  project's re-plan.
- A title or description of a model beyond its name: WP8.32's table (open decision 15).
- A run recorded under a name that another model has since taken, which reads against that model: the project's
  re-plan.

### Open questions

None.
