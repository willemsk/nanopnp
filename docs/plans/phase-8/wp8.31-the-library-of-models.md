# WP8.31 — The library of models

**Status: draft, its decisions not yet ruled.** Drafted on 21 December 2026 by Fable 5.2 at high, for the package's
signals. Lanes: where they pay, by the author (D11). Inherits the Phase 8 plan's entry, its criteria 22 and 23, its
open decision 14, [WP8.20](wp8.20-the-frame-tightened-and-made-robust.md)'s clone, rename and delete,
[WP8.22](wp8.22-undo-and-redo.md)'s history and [WP8.27](wp8.27-continuum-and-physics-a-second-pass.md)'s parameter
sets.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.31 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

**Scope.** The entry: FR-50 in the library and on the command line, Tier 1, with no screen (BC11); criteria 22 and
23. **Depends on** nothing unmerged. **Pointers:** FR-25, FR-32, FR-38, FR-39, FR-50; QR-13; §5.3.1's NOTE on model
files; §5.3.5's NOTE on the project; §8.2.17 S11; §8.2.39 AO3; WB-107, WB-130, WB-134 to WB-137, WB-139; RUL-P8.6-1,
RUL-P8.6-2, RUL-P8.6-4; RUL-8.27-2. **Amended with the plan:** VER-119, new, (a) to (j), with Appendix A's FR-50 row.
**Amended with their items:** §5.3.1's NOTE on model files and §5.3.5's on the project.

### Decisions

Eleven rows: the entry holds six capabilities, each with its own choice, and open decision 14 adds three for the
author. The calls' signatures and the records are in *Implementation details*.

| Decision | Choice | Why/source |
|---|---|---|
| D1. Who uses a model | `ProjectModels.used_by`, `built_on`, `studies_of` and `unused` are public reads over `_naming` and `built_with`; `delete` refuses from `used_by`. A model is **in use** where a study or its sweep names it, a fork in use follows it, or a continuum model in use is built alone over it; a copy uses nothing | FR-50; QR-13; WB-137; decided by the plan |
| D2. A stale run | A run is stale where the models it recorded, read now under its own recorded study, give another case than its record (`ProjectRuns.staleness`), so a value under the study's override, a study's own value, a swapped model, `exposes:` and a rename make none stale, and a sweep's point is judged by its own run. A recorded parameter set of the project whose text changed and a recorded model now gone make it stale; any other input counts by its path. The project file gains `renamed`, written by `rename` | FR-50; WB-139; criterion 22; RUL-8.27-2's line between a parameter set and any other input; decided by the plan |
| D3. An edit's impact | `ProjectModels.impact(kind, name, values=None)` gives D1's studies and their finished runs, a record naming a solve, that record the model or a fork of it and are not stale. With `values` it gives exactly the runs D2 reads stale once they are set, and writes nothing | WB-139; criterion 22; decided by the plan |
| D4. A fork | A fork is `variant_of` with `linked: true` on a model of any kind: it holds the values it changes over a source beside it that is no fork. Forking a fork makes a sibling on the same source. `set_values` on a fork writes its own value, drops one equal to the source's, and with `None` follows the source. AO3's two limits go: a molecular fork holds any value of its kind, and a source may hold `charge.edits`, which a fork setting its own replaces whole. `save_variant` and the key `variant_of` stay | FR-50 ("a model of any kind"); WB-136; §8.2.39 AO3 extended; one key reads every file since v0.6; one level leaves no cycle; decided by the plan |
| D5. Fork for a study, send back, tidy | `fork_for_study` forks the model a study names and names the fork in the study. `send_back` writes each value the fork holds into its source and removes it from the fork; with `check` it writes nothing and returns the values, each study naming a model whose values the write changes, and D3's runs. `tidy` deletes the listed unused models, a fork before its source, or refuses all, naming each that is in use. Each stages every file, checks it as its reader does, then replaces them, in one call | WB-136, WB-137, WB-139; WB-107, one write a step; criterion 22; decided by the plan |
| D6. The three sources | `Project.library` (`api/project/library.py:ProjectLibrary`, new) lists the project's models, the user's library and the presets. The latter two are project folders holding models, their inputs and no study, read through `Project.open`. `take` copies a model in with its inputs through the import's `copy_model`; `save` writes a project model's merged values whole into the user's library with its inputs, creating the library at the first save. No call writes the presets | FR-50; FR-32; §8.2.17 S11; WB-135; criterion 23; decided by the plan |
| D7. Where the user's library lives | **The author's, open.** Recommended: `core/paths.py:library_root()`, `$NANOPNP_LIBRARY`, else `library/` in the user's folder (`config_root()`), printed by `nanopnp --env`; the setting and *Open my library* are WP8.32's | Open decision 14; RUL-P8.6-4 |
| D8. The presets | **The author's, open.** Recommended: three physics models in `data/library/models/physics/`, `epnp-ns-nacl`, `pnp-ns-nacl` and `pnp-nacl`, each NaCl at 0.15 M and zero bias, as board D draws | Open decision 14; RUL-P8.6-4; WB-139 |
| D9. The recorded source and an update | A model file gains two header keys that key nothing: `version`, a library model's positive integer, and `origin: {library, name, version, values}`, which `take` and `save` write. **The author's, open.** Recommended: `values` holds the source's values as taken, `update` lists each value the source changed since, as taken, here and there, and `take_update` writes those rows, so a value edited here stays unless its row is taken. An update carries values, never a file's contents | Open decision 14; FR-50; WB-135, WB-139; criterion 23 |
| D10. The command line | `nanopnp model` with `list`, `users`, `stale`, `fork`, `send-back`, `tidy`, `take`, `save`, `updates` and `update`, each a thin call taking `--json`; `send-back`, `tidy` and `update` print what they would change and write only with `--yes` | The entry; QR-13; open decision 11's precedent; decided by the plan |
| D11. Lanes | Written with the work items | Ruled by the author (RUL-p722-1) |

### Grounding

Facts at `6ea06be`.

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
  these four on the recorded case, with no new merge rule.
- Tried at this commit on the charged tube walked to its mesh, with the study overriding the concentration: the
  rebuilt case equals the record (no difference, 23 ms); the physics model's concentration changed under the override
  reads no difference; its bias changed reads `boundary_conditions.bias_V` (0.05, 0.123); the study's own
  concentration changed after that reads the same one difference.
- `io/store.py:Store.run_directory` puts a study's run at `runs/<study>/<short key>` and a walk stopped early at
  `upto-<stage>-<short key>`; a sweep's member names its run folder, which `ProjectRuns.member` reads as the
  project's own. `ProjectRuns.of(study)` lists both; `ProjectRuns.state` reads `unsolved` where
  `record.artefacts` holds no `solve`.
- `ProjectModels.rename` rewrites every file that names the model and the project file's `built_with`, `layers`,
  `open` and `current`; a run's manifest keeps the old path, and nothing records the rename.
  `io/project.py:ProjectFile` forbids unknown keys and writes `built_with` and `layers` when empty.
- `materials/corrections.py:own_sets(folder)` lists the project's own parameter sets, the `inputs/*.yaml` that load
  as correction files, which the history tracks alone among the inputs (WB-107, WB-130).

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
- `gui/workbench/suites/molecular.py` refuses a write to a linked variant's tools itself, with `LINKED_HELD`, before
  it calls the library, and holds their fields, so no screen changes; `gui/web/molecular.py:MolecularModel.parent`
  reads `variant_of` through `read_model_file`.
- `ProjectStudies.set_value(name, "models.<kind>", model)` writes the study through `_checked_study`, staged and read
  as a case.
- `charge/protonation.py` writes its own `variant_of` record from the case's `charge.edits` and reads no model file,
  so FR-38's record of a variant is unchanged.

**D6 to D9.**

- `api/project/transfer.py:_Importer.copy_model(file)` copies a model file into the project with its inputs
  (`rebase`, through `ProjectInputs.add`) and a linked variant's parent with it; `model_name` reuses an identical
  file and else takes `<name>-2`.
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

Drafted with the decisions; the items that follow them are written once the author has ruled D7 to D9.

**The calls** (`ProjectModels`, then `ProjectRuns`, then `ProjectLibrary`):

| Call | Returns |
|---|---|
| `used_by(kind, name)`; `built_on(kind, name)`; `studies_of(kind, name)`; `unused()` | `ModelUsers`; `BuiltOn`; the studies naming the model or a fork of it, by a sweep too; each `(kind, name)` not in use |
| `impact(kind, name, values=None)` | `Impact` |
| `fork(kind, source, name, values=None)`; `fork_for_study(study, kind, name)` | The fork's file |
| `send_back(kind, name, *, check=False)`; `tidy(models)` | `SentBack`; None |
| `staleness(run)`; `stale(study)` | `Staleness`; the study's finished runs that are stale |
| `models(source=None)` | A tuple of `LibraryModel` |
| `take(source, kind, name)` | The name taken: an identical file reused, a different one of its name stored as `<name>-2` |
| `save(kind, name, *, as_name=None, replace=False)` | The library's file; a taken name is refused without `replace`, which writes the next `version` |
| `update(kind, name)`; `take_update(kind, name, paths=None)` | `Update`, or None where the model has no origin, its source is gone or nothing changed; None |

**The records** (frozen dataclasses, each with `summary()` as plain data, beside the class that returns them):

| Record | Fields |
|---|---|
| `ModelUsers` | `studies`, `sweeps` (each the study whose sweep names the model), `forks`, `pairings` (continuum models), each a tuple of names; `any` |
| `BuiltOn` | `source` (the model a fork follows), `copy_of`, `molecular` (None where the model draws its own outline or is no continuum model), `origin` |
| `Staleness` | `changes`, a tuple of `(kind, model, path, recorded, now)`; `sets`, the changed parameter sets' paths; `missing`, each `<kind>/<name>` the project no longer holds; `stale`, true where any is non-empty |
| `Impact` | `studies`; `runs`, run folders relative to the project |
| `SentBack` | `values`, a tuple of `(path, source's value, fork's value)`; `studies`; `runs` |
| `Origin` | `library` (`user` or `presets`), `name`, `version`, `values` |
| `LibraryModel` | `source` (`project`, `user` or `presets`), `kind`, `name`, `version` (None for a project's own), `origin`, `newer` |
| `Update` | `version`, the source's now; `rows`, a tuple of `(path, taken, here, there)` |

**The staleness read** (`ProjectRuns.staleness`):

1. `read_run(run)`; `kinds` are the `models.<kind>` roles of `manifest.inputs["files"]`. With none, the run is
   current.
2. Find each recorded model: the stem of its recorded path, mapped through the project file's `renamed` until no key
   matches, at `folder.path(kind, name)`. A missing file goes to `missing`.
3. Fast path: where each found file's `file_hash` is the recorded one, each fork's source's is the recorded
   `.parent`'s (neither side holding one counts as equal) and step 6 finds nothing, return an empty record.
4. `study = _prune(dump of the recorded case, "", kinds)`, then the recorded case's value at each path of
   `inputs.overrides`, put with `_put`.
5. `now = validate_mapping(_merge_all(bodies in MODEL_KINDS order, study))`, each body `read_model_file(kind,
   path).body`; `_compare(recorded dump, now dump, "", kinds, found)` gives `changes`, each path's kind from
   `owner_of`. A model that no longer reads is a change at its file, with the reader's sentence as `now`.
6. `sets`: each role beginning `electrolyte.` whose file, at its place under this project as `read_run` moved it,
   has another `file_hash` than recorded.

`impact(…, values=)` runs steps 4 and 5 with the model's body edited in memory as `set_values` would edit it.

**The project file's `renamed`:** `dict[str, str]`, `<kind>/<old name>` to the new name, empty by default. `rename`
adds its pair and re-points each value equal to the old name; `ProjectFolder.free_name` passing for a name that is a
key removes that key, since the name is taken afresh.

**A model file's header:**

```yaml
schema: nanopnp/physics-model/v0.8
name: nacl-1m
version: 2                      # a library model's own; a project's model carries none
variant_of: {model: epnp-ns-nacl.yaml, linked: true}   # a fork of the model beside it
origin:                         # written by take and save
  library: presets              # or user
  name: epnp-ns-nacl
  version: 1
  values: {electrolyte: {…}, boundary_conditions: {…}, physics: {…}}
```

`version` and `origin` join `HEADER_KEYS`; a `version` that is no positive integer and an `origin` of another form
are refused naming the file, as `variant_of` is.

**The presets** are `data/library/`: `nanopnp-project.yaml` indexing every file, and `models/physics/<name>.yaml`,
each `version: 1`. `epnp-ns-nacl` holds NaCl's two species, `concentration_M: 0.15`, `parameters:
willems2020_nacl`, the five property corrections' `model: willems2020_nacl` and `steric: {model: borukhov}`,
`bias_V: 0.0`, `physics.model: epnp-ns` and `solid_permittivities: {protein: 20.0, membrane: 3.2}`, with a comment
citing PHY-20. The other two are that file after `ProjectModels.choose_physics(name, "pnp-ns")` and `"pnp"`, each
property correction's `model` set to `none` first, written once in a scratch project and committed.

**The commands** (`cli/models.py`, new, registered in `cli/parser.py`):

| Command | Calls |
|---|---|
| `nanopnp model list PROJECT [--source project\|user\|presets] [--unused]` | `library.models`, `models.used_by`, `models.unused` |
| `nanopnp model users PROJECT KIND NAME` | `used_by`, `built_on`, `impact` |
| `nanopnp model stale PROJECT [STUDY]` | `runs.stale`, `runs.staleness` |
| `nanopnp model fork PROJECT KIND SOURCE NAME [--study STUDY]` | `fork`, or `fork_for_study` |
| `nanopnp model send-back PROJECT KIND NAME [--yes]` | `send_back(check=not yes)` |
| `nanopnp model tidy PROJECT [--yes]` | `unused`, `tidy` |
| `nanopnp model take PROJECT KIND NAME --from user\|presets` | `library.take` |
| `nanopnp model save PROJECT KIND NAME [--as NAME] [--replace]` | `library.save` |
| `nanopnp model updates PROJECT` | `library.models`, those `newer` |
| `nanopnp model update PROJECT KIND NAME [--yes]` | `library.update`, `library.take_update` |

### Work items

A sketch for the writer of the items, in dependency order; not yet the checklist.

1. The header keys `version` and `origin`, `ModelFile`'s fields, the records, `library_root()` and the project
   file's `renamed`, with §5.3.1's and §5.3.5's NOTEs (D2, D7, D9): the seam both later groups read.
2. `used_by`, `built_on`, `studies_of`, `unused`; `delete` over `used_by` (D1).
3. Forks of every kind: `_variant_of`, `_read_model_file`, `set_values`, `fork`; the FR-38 test's two refusals
   become writes (D4).
4. `fork_for_study`, `send_back`, `tidy` (D5).
5. `staleness`, `stale`, `impact` (D2, D3).
6. `ProjectLibrary`: `models`, `take`, `save`, `update`, `take_update`; the presets' folder (D6, D8, D9).
7. `nanopnp model` and `nanopnp --env`'s line (D10).
8. The records: Appendix A's FR-50 row, the changelog fragment, the guide's page on projects, the knowledge note.

Items 5 and 6 read item 1 alone and write disjoint files (`api/project/runs.py` against
`api/project/library.py`, `core/paths.py` and `data/library/`), so they are the candidate lanes.

### Verification

VER-119's points, each one test of `tests/tier1/api/test_project_library.py` on a project built in `tmp_path` from
`validation.charged_tube.write_charged_tube` (as `tests/tier1/api/test_project.py:_named_project` builds one), its
runs walked by `project.session().run(case, upto="mesh")` and one solved for (c):

| Point | Claim | Oracle |
|---|---|---|
| (a) | *Used by* names exactly each model's studies, sweeps, forks and pairings, and `delete` refuses on each | Lists written by hand in the test |
| (b) | A run reads stale exactly where a recorded model gives another case: a model's value, a parameter set's text and a deleted model do; a value under an override, a study's own value, a swap, `exposes:`, a rename and a project moved do not; a sweep over models judges each point by its own member | Each case asserted apart, with the path named |
| (c) | `impact(values=)` names exactly the runs that read stale after `set_values` | The two lists equal |
| (d) | A study naming a fork of each kind keys as the study naming the fork's merged body written whole, and follows its source at the next read | Stage keys equal, as `test_project.py:_keys` reads them |
| (e) | `send_back` writes the values it names into the source and no other file's values; `check` writes nothing | Bytes before and after; the source's differences are the named paths |
| (f) | `tidy` deletes no model a study, sweep, fork or pairing names, and refuses whole | Bytes of the folder after a refusal |
| (g) | A model taken from the user's library or a preset keys the same with that library removed, and an export holds it | Stage keys; the exported project reads back |
| (h) | An update lists each value the source changed, taking writes exactly those, ignoring writes nothing | Rows by hand; bytes |
| (i) | No call writes a preset, opening the presets writes nothing, and each preset runs in a study | The tree's bytes; each preset's `(version, values)` against a table in the test |
| (j) | A fork of a fork follows the common source, and a value set equal to the source's leaves the fork's file without it | The files' mappings |

`tests/tier1/cli/test_cli.py` gains one smoke test of `nanopnp model`'s actions on such a project (N1).

### Out of scope

- Every screen: the tree, the map, the Library, the chooser, the stale mark and the setting for the library's
  folder are WP8.32's.
- A source in another project (WB-136 names it): the origin's `library` takes `user` and `presets` alone.
- A structure, profile or mesh whose contents changed under its name: D2 and D9 read such an input by its path.
- A title or description of a model beyond its name: WP8.32's table decides its columns (open decision 15).

### Open questions

D7, D8 and D9, put to the author with this draft.
