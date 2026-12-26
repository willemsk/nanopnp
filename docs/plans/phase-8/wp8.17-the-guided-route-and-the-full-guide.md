# WP8.17 — The guided route and the full guide

**Status: delivered, 26 December 2026.** Written by Opus 5.6 at xhigh, for speed: the author's pick over the
recommended Fable 5.2 at high (RUL-p927-1, RUL-p927-2). One helper drafted and finished it, resumed twice with the
author's answers; a fresh helper on Fable 5.2 at high, the author's pick, fixed the eleven findings of its review
([the report](../../code_reviews/wp8.17.md)), and one on Sonnet 5.6 at high, the author's pick, brought it in line with
the standing rule on a part's review (RUL-p1078-1). Lanes where they pay and a stack of linked pull requests are the
author's answers before planning (RUL-p722-1; RUL-p986-1). It inherits the Phase 8 plan's entry, its criteria 10, 11 and
12, WB-139, and the review items REV-240 (the safeguards), REV-241 (the PQR), REV-242 (point 2), REV-249, REV-8.08-1 and
REV-8.08-3. Its rulings are
[RUL-8.17-1 to RUL-8.17-9](../../../specification/history/wp8.17-the-guided-route-and-the-full-guide.md).

**Delivered.** An empty project starts from a structure (FR-36; WB-151): `Project.first_study` makes the study and its
three models at once, and the guided route leads through eight steps, each read from the project, to a conductance. Every
empty table, plot, map and molecule holds the button of its next action. A PQR file starts a model (WB-152), a study is
deleted with its runs kept until a clean-up (WB-153), a new physics model holds the published corrections (WB-154), and
a copy brought into another project forgets its parent (WB-155). The guide has a page for each suite and one for the
route. VER-126 (a) to (q) hold in the files under *Verification*, and the states meet every mark of criterion 4
([the audit](../../design/audit/wp8.17.json); [the criteria](../../design/audit/wp8.17-criteria.md)). The author kept
all 16 cards of the digest ([the record](../../design/reviews/2026-12-26-route.md)). Parts 1 and 2 are reviewed
([part 1's report](../../code_reviews/wp8.17-2.md); [part 2's](../../code_reviews/wp8.17-3.md)), and so is part 3
([its report](../../code_reviews/wp8.17-4.md)), which left
[REV-8.17-1](../../project/review/REV-8.17-1.md) to [REV-8.17-3](../../project/review/REV-8.17-3.md) open. Every review
item that the package inherits is fixed. Live: what the [phase plan](phase-8-the-workbench-rebuilt.md)'s entry lists.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.17 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** A new user is led from an empty project to a conductance. They drop a structure, choose or fetch
one, or take an example pore, and a first study is made at once. The route then lights one
control at a time, says what to do, and can be left at any step. Every empty screen has one button that leads to what
is missing. A file of atoms with charges can start a model. A study can be deleted, and its runs stay until you clean
them up. A new physics model starts with the published corrections on. The guide gets a page for each suite and one
for the route.

**Cost.** About 3 sessions, 12 to 18 agent hours and about 6 more times you act, judged from the last packages'
measured 7 to 12 hours. Three linked pull requests. The install grows by 0.55 MB; no new dependency.

**What could go wrong.** A later change of a screen could leave the route pointing at nothing; a test walks the whole
route to catch this. The example pore takes over two minutes to prepare and tens of minutes to solve, and the route
says so. The clean-up of a deleted study's runs cannot be undone; it always asks, and tests check that it spares every
other run. A blank physics model made earlier will show changed values that it did not show before.

**Your call.** None is open: you ruled on the route's start, the charge files, a study's deletion, new physics models,
copied models, and reviewing each part once tested, as every stack now does. Merging this plan approves it.

## Execution brief

The package leads a new user from a clean project to a conductance (FR-36, QR-10), and writes the guide that the route
points into (AW3). A structure dropped on an empty project makes a first study at once (WB-139), a layer over the
workbench then lights the next control, and every empty or unbuilt state names its next action. Below that it settles
what the workbench makes and deletes: a new physics model, a model from a PQR file, a study and its stored results, and
a copy brought in from another project. The shell gains no physics: what a step needs, and whether it is done, is read
from the library (QR-13).

It depends on nothing unmerged: WP8.16 merged as `v0.9.0-alpha.28`. The composer's page of the guide is WP8.18's.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What the route starts from | The user's own structure, dropped, chosen or fetched, or *Use the example pore*, one ring of the deposited ClyA structure 2WCD (chains A to L), which the install then ships | The design document's step 1 loads 2WCD, which the install does not hold, and QR-10's user "loads a structure"; FR-36, WB-08; ruled by the author (RUL-8.17-2; WB-151) |
| D2. The first study | One library call, `Project.first_study`, takes a structure file on a project with no model and no study. It copies the file into the inputs and writes a molecular model with the point group C*n* of its *n* protein chains, a continuum model of the defaults, the shipped *ePNP-NS, NaCl* preset, and a study of the three. The study and the first two models are named after the file, by a rule that gives every file a name, and the physics model keeps the preset's name. A refusal writes nothing. The drop on the empty project, *Choose a file…* and the fetch by PDB ID all call it, as one step of Undo, and the page then opens Prepare structure. Where *Fetch structures by PDB ID* is off, the field links to that setting | WB-139, WB-126, WB-109, WB-107; QR-13; decided by the plan |
| D3. The route | A layer over the workbench, never a dialog: it dims the window round one control, leaves every control usable, and draws a card beside the lit one with *Back*, *Next* and *Leave the route*. Its steps are the design document's, except that the first study has already paired the models, so step 6 only starts the run. The server reads each step's target, state and refusal from the project, so the route opens at the first step not done, after a reload or a restart too, and a bias set earlier skips no step before it; only whether a tab shows it is the tab's own. The salt box holds the preset's 0.15 M, which *Next* accepts. The bias step refuses the preset's 0 V, because no conductance is defined there. The mesh keeps the reference size, and the card of step 6 says that such a run can take tens of minutes | FR-36, QR-10, WB-08, WB-139; `docs/design/workbench.md`, *The guided route*, whose steps 4 and 6 the building item amends; WCAG 2.2's 2.4.11 (focus not obscured); decided by the plan |
| D4. An empty or unbuilt state | Each such state says what is missing and holds one button that leads to the control that supplies it: a build tool, a field, *New study…* or the first study. Forms, tables, plots, maps and the molecule take the button from one server function, so a new state cannot leave it out | The phase entry ("an empty or unbuilt state with its next action in every suite"); WB-52, WB-75; decided by the plan |
| D5. A PQR file | A PQR file dropped on, or chosen for, a new molecular model starts a model of its charges and radii. Such a model opens on View, since an item's row opens its first tool whose form is not held (amends WB-75). The workbench says that its study needs an idealised pore or an outline file, since a PQR file gives no outline, and the first study of D2 refuses a PQR file with the same words. Another PQR file makes another model | WB-126 ("A new model that reads a PQR file stays the guided route's"); REV-241, REV-8.08-1; ruled by the author (RUL-8.17-3; WB-152) |
| D6. Deleting a study, and the stored results | *Delete…* on a study removes its file and its sweep's definition, after a dialog that says how many runs stay; Undo brings both back, after the clean-up too, then without its runs. The project file lists each study that is gone while runs of its own are kept, whether *Delete…*, an undo of its creation or a redo of its deletion took it, and Analysis shows those runs under *Study x, deleted*. A run is a study's own where its record names the study's file, and a sweep where it varies that file. They stay on the disk until *Remove the runs of deleted studies…* in *Settings › Runs and storage › The store*, which removes the listed studies' own alone, so never a run made outside a study, one of a study's name included, always asks, and cannot be undone. The three removals that cannot be undone stand together there. A study whose run waits or runs is not deleted, and a new or cloned study cannot take a listed name | REV-240 ("kind of like the danger zone in GitHub"); WB-107, WB-110; ruled by the author (RUL-8.17-4; WB-153) |
| D7. A new physics model's corrections | A new physics model is written with the validated corrections, read from the library's validated defaults; its salt and bias stay the user's. A correction that the model's equations read and its file leaves unset is listed and marked as changed, since the run takes it as off. *Reset* on a correction writes the validated value, in a model and through a study; a fork's own value goes back to its source's, as every value of a fork does | REV-249; FR-25; QR-13; ruled by the author (RUL-8.17-5; WB-154); *Reset* decided by the plan |
| D8. A copy brought in from another project | A full copy that an import or the Library brings in drops the name of the model it was copied from, unless that model is a file of this project | REV-242's point 2; §5.3.1; ruled by the author (RUL-8.17-6; WB-155) |
| D9. What the server holds of a model | Every state held by a model's or a study's name (staged edits, drafts, looks, picks, ticks, dismissed warnings) is forgotten where the workbench creates or deletes that item, and follows a rename. Each suite registers its own, the Library too, and a test creates, renames and deletes an item against each | REV-8.08-3; decided by the plan |
| D10. The guide | `docs/guide/workbench.md` stays at its address as the overview: installing, starting, the window, the project, settings, undo. Its suite sections move to pages of their own under `docs/guide/workbench/`, beside a page for the route, and each heading that moves leaves a line and a link, so that every present anchor still leads somewhere. Each page has a current picture, the Library's among them, which has none today | AW3; criterion 12; VER-45; decided by the plan |
| D11. Delivery | A stack of three parts, bottom to top: part 1 (items 1 to 8: new models and safe deletion), part 2 (items 9 to 16: the first study, the next actions and the route), part 3 (ten items: 17 to 21 for the guide, the measures, the records and the digest, and the author's additions, 22 to 26, all built before item 20 closes: what is held for a folder where another project is made, three faults that the reviews found, and the writes of a tab whose connection was lost). Each part is reviewed as `stack.md`'s *Reviewing each part as it is built* says (RUL-p1078-1), and what the review of a part below the top leaves open goes to the author once per review (RUL-p1078-2) | Each part passes the gate alone and reads apart; ruled by the author (RUL-p986-1; RUL-8.17-1, superseded by RUL-p1078-1, in the author's words: "Additionally, the plan should review each PR part once its CI turns green.") |
| D12. Lanes | Serial | About 860 minutes serial against 795 with the one candidate split, inside part 2: the route (items 13 and 14, 155 minutes) beside the next actions (item 11, 80). The 65 saved are under a quarter of the build, 215, and the split fails *Disjoint files*, since both change the recorded answers that the page's tests read. Ruled by the author (RUL-p722-1) and decided by the plan |
| D13. The digest | One digest, in the top part: the start, the first study, each step's card, the deletion's dialogs, a PQR model, and one empty state a suite | §8.4.4; RUL-P8.3-5; decided by the plan |

### Grounding

Checked at `8a9b894`; the facts that the review's fixes added at `d14687c`, whose code is the same.

**D1.**

- `pyproject.toml` ships `data/` in the wheel, and its only structure is `data/structures/2wcd-a-18-26.pdb`, nine
  residues, which `core/paths.py:structure_file` finds. The whole entry is a test file,
  `tests/data/structures/2wcd.pdb.gz` (2.4 MB; wwPDB data, CC0).
- The entry's asymmetric unit holds two dodecamers, chains A to L and M to X, so `suites/molecular.py:_first_group`
  would write C24 for the whole file. The ATOM records of chains A to L alone are 26,844 lines, 550 kB compressed.
- The deposited file is refused at stage 1 (`SymmetryGateError`, the axis over 10° from *z*) until
  `structure/orient.py:prepared_pore`, Prepare's *Save prepared structure*, has aligned it.
- Timed on two threads from a clean project, over the browser suite's cut of the entry (`.claude/scripts/gui/pore.py:cut`,
  residues 100 to 130) with a 30 nm reservoir and a mesh size scale of 5: prepared 0.1 s, protonated 2.2 s, meshed
  0.6 s (13.9 s at the default sizes), charge 1.2 s, solved 18 s at 50 mV with a finite conductance. At 0 V the solve
  ends and `conductance_nS` is None. Example 07 takes about 5 minutes with a mesh four times as coarse, and its page
  says tens of minutes at full resolution.
- The whole ring, chains A to L at every default size, on two threads: prepared and walked to its charge in 136 s, of
  which the protonation took 78 s and the stages from the density to the mesh 50 s. It needs no value but the source and
  the point group.
- `structure_file` takes a file's whole name, `.pdb.gz` too, and `data/structures/` ships in the wheel and the sdist.

**D2.**

- `api/project/`: `ProjectInputs.add`, `.fetch` and `.path_for`; `ProjectModels.new` and `.set_values`, which writes the
  source and the point group together; `ProjectLibrary.take("presets", "physics", "epnp-ns-nacl")`; and
  `ProjectStudies.new`. Called in this order they gave the runs above. The preset holds every validated correction,
  0.15 M and a bias of 0 V.
- `_first_group` returns C*n* of `structure/orient.py:protein_chains`, and refuses a file with no protein chain. It
  belongs to the suite today; the library call needs it, so it moves beside `protein_chains`.
- `api/project/transfer.py:importing`, over `inputs.py:staging`, is the change that takes back every file it wrote when
  an error ends it; `_Importer.copy_model` copies a library's model inside it, and `ProjectFolder.put_item` writes an
  item. `ProjectModels.new` and `ProjectStudies.new` each make a change of their own.
- `gui/workbench/history.py:tracked` covers the item folders, so one recorded write is one step of Undo.
- `io/project.py:ITEM_NAME` admits letters, digits, `.`, `_` and `-`, a letter or a digit first, and 64 characters at
  most; `ProjectFolder.free_name` refuses any other name. A file's stem may break each of the three.
- A new project opens on `study:project-map` (`web/src/main.tsx`), whose empty text is `web/plugins/study/map.ts:NONE`;
  `web/src/frame/ViewArea.tsx:NothingYet` stands in for a suite with no view. Only the empty molecule takes a drop
  (`web/plugins/views/molecule/view.ts`), sent with `workbench.server.upload` to the write that
  `suites/molecular.py:drop` names. `suites/molecular.py:_fetch` reads the setting `fetch_structures`, off by default.

**D3.**

- `ViewArea.tsx:StartPage` holds a *Guided route* block that reads "Later phase… designed, not built yet." No other
  code of the route exists. The boards are `docs/design/mockups/a/00-guided-route.html` and
  `docs/design/concepts/c4-guided-routes.html`.
- A control is found by its hook in the page: `data-field="<case path>"`, `data-action="<id>"` (`save-prepared`, `build`,
  `run`), `data-tool`, `data-item`. `web/src/frame/commands.ts:showField` shows a field's suite, tool and form, unfolds
  its table and focuses it, waiting up to 10 s; `showItem` and `showTool` do so for the others.
- `web/src/frame/App.tsx:App` draws the frame's layers (`Notices`, `Palette`, `Settings`, `Help`, `Dialogs`) as
  siblings of its panes; the route's layer goes beside them. The frame's dialogs are React Aria `ModalOverlay`s, which
  hold the pointer and the focus and so do not fit a layer that leaves the controls usable.
- `post/qoi.py:conductance` refuses a zero bias. `io/case.py:Electrolyte.concentration_M` and
  `BoundaryConditions.bias_V` are plain numbers with no bound; the salt's range is the parameter file's
  `concentration_validity_M` (`materials/models.py:validity_range`), and an exposed value may carry a narrower one.
- `gui/web/study.py:preflight` returns, from kept answers, which stages a run of the study would build and which it
  would reuse, or why a stage refuses it. A stage that a build has stored is among those reused. It does not run stage
  1's orientation check, which a build does. A salt changed to 0.2 or 1 M reuses the mesh; one of 8 M builds it again.
- `io/case.py` refuses a salt that is not above zero as it is written; one above 5.3 M, the end of the shipped set's
  range, runs with its corrections held at that end.
- A value's mark comes from `Project.changes`; `gui/web/changes.py` serves it and the forms draw it (WB-28).

**D4.**

- A note's button is `forms.py:Action`, with `command` and `args` or a `field`; `suites/served.py:to_field` makes the
  link to a refused value. `FormNote`, a table's row and a section take actions. `FormTable.empty` and a view's notes
  are plain text: `views/map/view.ts` and `views/table/view.ts` draw the first note where nothing is drawn, and
  `views/plot/view.ts` joins them all.
- A plot's and a map's scene already carry `commands` (`scenes.py:SceneCommand`), which the view's strip draws as icons
  and runs through `workbench.commands.execute`; an icon is not a next action, so each scene gains a field of its own.
- The states that name no action, or name one without a button: Molecular's `EMPTY_MOLECULE`, `EMPTY_ELSEWHERE`,
  `UNBUILT_RMSD`, `UNBUILT_CURVE` and "Not built: …"; Meso's "Not built yet.", "Build the outline first." and
  `gui/web/meso.py:NO_DENSITY`; Continuum's four in `suites/continuum.py` and `gui/web/plane.py`'s `_unbuilt` texts;
  Physics' `plane.py:UNBUILT_REGION` and `UNMESHED`; Study's `NO_RUN` and `NO_SWEEP`; Analysis's notes on a
  run not picked; the Library's matrix and the map without a study; and the project tree's "No study yet."
  (`Rail.tsx:Foot`).

**D5.**

- `ProjectModels.set_values` writes `inputs.pqr.path` with `inputs.pqr.format: pqr` on a model with no structure. A study
  over a default continuum model is then written, and its check refuses it, since nothing gives an outline to mesh; over
  the shipped idealised pore `cylinder-2nm` it resolves.
- A model with a structure and a PQR file runs too: the structure gives the outline and the PQR file the charges and
  radii. The cut above ran to its charge with its own PQR file in 9 s. §5.3.1's NOTE on `inputs.pqr` asks for the same
  atoms, and refuses `charge.ph`, `charge.forcefield` and `charge.titration` set away from their defaults beside it.
- `suites/molecular.py:drop` accepts `STRUCTURE_SUFFIXES`, and returns None for a PQR model; `_Form` holds every form of
  such a model but View's with `PQR_HELD`. `Rail.tsx`'s `show` opens the tool last shown for the item, else its first
  row, and `commands.ts:shownTool` the tool chosen, else the first. `forms.py:ToolState`, which the page reads for each
  row (`RowStates.tsx:useToolStates`), says whether a tool's part is built and not whether its form is held, so it gains
  that; the page keeps the last states read in the module, where `shownTool`, which cannot wait for a read, finds them.
- A file reaches the model by the field's browser, by *From this computer…* and the drop (`_take`), each through
  `_named`, `_writable`, `_first_group` and `_source`. `STRUCTURE_SUFFIXES` (`gui/web/molecular.py`) names the suffixes
  that all of them take.

**D6.**

- `ProjectStudies` has `new` and `clone`, and neither a deletion nor a rename. A study is
  `studies/<name>.yaml`, its sweep's definition `sweeps/<name>.sweep.yaml` (`folder.py:sweep_file`); both are tracked by
  the history. Its runs are `runs/<name>/`, its sweeps' results `sweeps/<sweep>-<digest>/` with their points under
  `runs/`; neither is tracked, so no Undo restores them.
- `ProjectRuns.of` lists `runs/<name>/` without asking whether the study exists, so a new study of a deleted one's name
  would show its runs as its own. A folder of `runs/` named after no study is not proof of a deleted one: a sweep's
  points lie in folders of their own names, and a case run from Python or a sweep of another case leaves runs there too.
  So the list is kept, in a key of `io/project.py:ProjectFile`, written only where it holds a name; a name listed whose
  runs are gone is passed over.
- A study's run is walked from `Case.load` of the study's file (`ProjectStudies.case`, `gui/web/study.py:request`), so
  its manifest's `inputs.files.case` names `studies/<name>.yaml` (`pipeline/run.py:input_files`). A case made by
  `Case.with_` or in memory records no `case` file, and `Store.run_directory` puts its run in `runs/<its name>/` all the
  same. `ProjectRuns.sweeps` gives a study the sweeps whose plan's base is its file and, by `_swept_study`, a sweep of
  another case that carries its name. `_swept_study` reads the base by its last two parts, since a project moved by hand
  keeps its records' old paths.
- `history.py:History._check` refuses a step, and empties the history, where a key of the project file outside
  `WINDOW_KEYS` no longer holds what the step left; `step_of` leaves `schema` out of a step's keys. `History._set` writes
  a step's files and keys itself and calls no deletion of the library, so the undo of *New study* or of a first study,
  and the redo of a deletion, take a study's file away without `ProjectStudies.delete`. A run changes no tracked file and
  is no step, so a study's creation is still the last step once it has run. `_apply` refuses a step that removes an item
  whose queue entry has not ended, and a run's entry is its study's (`gui/web/runs.py`).
- `io/store.py:Store.cleaning` takes the store's gate with a blocking lock on a handle of its own (`_open_gate`), so a
  second `cleaning()` inside it waits for ever. `Store.evict` and `Store.remove` each take `cleaning()`; `Store._remove`
  takes no lock.
- `ProjectStorage.kept` walks all of `runs/` and `sweeps/`, so the store keeps the results of a deleted study's runs
  until its records go.
- `frame.py:delete_model` with `check=` and `commands.ts:deleteModel` give the pattern: the write is checked, then a
  dialog with *Cancel* focused asks whatever the setting says. `window.py:close_item` takes an item off the open ones.
  `held.py:refuse_busy` refuses while an entry of the queue holds the item, in words written for a model.
- `suites/analysis.py:runs` and `_data_nodes` walk the project's studies, so a deleted study's runs would leave the
  tree while the groups that name them still draw, under their folders' names. `api/project/results.py:_newest`, which
  the shown run follows, walks the studies too, so a deleted study's run is no longer the newest. `_data_nodes` already
  lists an entry whose run is lost.
- `web/src/frame/Settings.tsx:StoreBlock` holds *Remove the unused results…* and *Remove every result…*, both always
  asked and neither undone (`frame.py:UNRECORDED`); a removed result is solved again when a run needs it, a run's record
  is not.

**D7.**

- `ProjectModels.new` writes the schema, the name and the exposed list. A correction's schema default is `none`, and
  `io/defaults.py:_VALIDATED_DEFAULTS` holds `willems2020_nacl` for five and `borukhov` for the steric one. A new model
  therefore solves classical transport; `mapping_changes` reads only the values a file sets, so nothing is marked, while
  `deviations` lists all six in the run's manifest.
- With the six written, the model reads no change and no problem, and takes its salt and bias one at a time.
- Not every model reads all six: `physics/registry.py:declaration(name).unread` lists the density's and the viscosity's
  for `pnp`, and all six for `pnp-ns`, `pb`, `pb-linear` and `poisson`. A model that sets one it does not read away from
  its schema default is refused, and `ProjectModels.choose_physics` removes it.
- *No corrections* (`suites/physics.py:_preset`) removes the keys rather than writing `none`, so today it leaves no mark.
- `api/project/problems.py:reset` removes the key. On a correction set to `none` the mark then goes and the run still
  has the correction off, so *Reset* today turns a marked departure into an unmarked one. A form's *Reset* does the same
  through `served.py:write_value` and `ProjectModels.set_values(resets=)`, whose defaults `_edited` reads from the schema.
- On a fork the two differ. `reset` through a study, where the value is a model's and that model is a fork, calls
  `set_values(defaults=(path,))`, by which the fork holds the schema's default itself; on a model's own item it removes
  the key, and refuses where the file sets none. In `_edited`, `resets` takes a fork's own value away, so that it follows
  its source, and gives a fork that reads the value from its source the schema's default only where the source sets one.
  A fork's changes are its differences from its source (`problems.py:changes`), so a correction that the source leaves
  unset is marked on the source. `suites/physics.py` offers *Reset* on a field only where the model holds the value
  (`resets=own is not None`), and takes its marks from `Project.changes`.
- `gui/web/changes.py` leaves a physics model's values out of a study's list, so a study repeats none of the new marks.
- `web/tests/answers/` holds answers recorded over a model that `gui/web/states.py:share` makes with `models.new`; they
  are recorded again with `uv run just web-answers`.

**D8.**

- `api/project/transfer.py:_Importer.copy_model` rewrites `variant_of` for a linked variant and carries a copy's as it
  is, through both `Project.import_case` and `ProjectLibrary.take`; `ProjectProblems.changes` then compares the copy
  with whatever model of that name the new project holds. `ProjectModels._remove` drops `variant_of` from the copies of
  a deleted parent. A library's copy keeps its `origin`.
- `_Importer.model_name` reuses a model file whose text is the same, so a case imported again into the project it came
  from must keep the name, or each import would add a second copy.

**D9.**

- `gui/workbench/held.py:move_model` moves or forgets the staged edits, the drafts, the chosen parameter set and the
  *Retry* at a rename, a deletion and a tidy, and `history.py:forget` does so for an undone creation. `frame.py:new_model`
  and `clone_model` call neither, and `new_study` and `clone_study` forget nothing.
- `move_model`, which takes the queue, is called by `frame.py:rename_model` and `delete_model` and by
  `suites/library.py:tidy`; `history.py:forget` by `History._forget`, under `_set`, and by `follow.py:Follow._named`, for a
  file that another program removed. Each of the five can reach the `Opened`.
- `suites/library.py:_Shown` holds, by project and tab, the model picked, the study that *Use* names and the rows
  unticked, each by an item's name. `tidy` clears the first and the last for the models it deletes; no other deletion
  does.
- Not reached by `move_model` either: `suites/molecular.py`'s `looks`, `edits` and `dismissed`; `suites/continuum.py`'s
  `domain`, `part`, `colour`, `bands`, `element`, `edgeless` and `probes`; `suites/meso.py`'s `kept`;
  `suites/physics.py`'s `shown_in`, `picked` and `meshed`, whose key starts with the browser tab and whose `shown_in`
  names a study; and
  `suites/study.py`'s `kept`, by study. `suites/analysis.py`'s are keyed by a run's folder or a results group, so they
  end with D6's removal of a deleted study's runs.

**D10.**

- `docs/guide/workbench.md` has 761 lines and 9,152 words under 21 headings; `mkdocs.yml` lists it once. Links into it
  come from `docs/index.md`, `docs/getting-started.md` (one to `#the-console`) and two changelogs. MkDocs serves
  `guide/workbench.md` and the folder `guide/workbench/` side by side; a file `guide/workbench/index.md` would clash.
- `docs/guide/img/` holds one picture for each suite but the Library, light, 1440 × 900. They show the state
  `charged-tube` before the project tree by study (WB-132), and `README.md`, which shows two of them, calls one a ClyA
  pore. `.claude/scripts/gui/render_workbench.py --kit <out> --states <file> --state-ids <ids> --shots` shoots a states
  file's states at that size.
- `.claude/scripts/user_docs_lint.py` reads `docs/guide/*.md` at any depth.

**D11.**

- `.github/workflows/ci.yml` sets its mode from the event: `draft` for a draft's push, `pr` for a ready pull request or a
  dispatch with `early`; the results are `draft result`, `CI result` and `early result`. WP8.16's early runs took 7 to
  12 minutes.

### Implementation details

**Item 1.** `io/defaults.py:VALIDATED_CORRECTIONS` maps the six `electrolyte.corrections.<name>.model` paths of
`SWITCH_PATHS` to their values in `_VALIDATED_DEFAULTS`; no coefficient and no name is written a second time.
`ProjectModels.new("physics", …)` puts them in the body, so a fork and a clone are as today.
`api/project/problems.py:changes` adds, for a physics model with no source or parent file beside it, one `Change` of
value `none` for each of the six that the file leaves unset and `declaration(<its model>).unread` does not list; its
model is `physics.model` of `read_model_file`'s body, else the schema's default. *Reset* of one of the six that the
model reads, by `ProjectModels._edited`'s `resets` (a form) and by `problems.py:reset`:

| Where | Result |
|---|---|
| A model that is no fork, a full copy too: `resets`, and `reset` on the model or through a study | The validated value is written, whether or not the file set the path; `reset` calls `set_values(kind, name, {path: value})` |
| A fork that holds a value of its own: `resets`, and `reset` on the fork | As today: the value goes, and the fork follows its source |
| A fork that reads the value from its source: `resets` | The fork holds the validated value itself, also where its source leaves the path unset |
| A fork, through a study: `reset` | `set_values(kind, fork, {path: value})` in place of `defaults=(path,)`. The fork holds the value unless its source holds the same, the source is not written, and the study reads the validated value |
| A study's own override: `reset` | As today: the override goes, and the study reads its model's value |

`defaults=` keeps the schema's value, which `choose_physics` and *No corrections* need, and a correction that the model
does not read is reset as today. `suites/physics.py` sets a field's `resets` where the model holds the value or
`Project.changes` lists the path, so that the mark of an unset correction has its *Reset* in the form.

**Item 2.** `gui/web/molecular.py` gains `PQR_SUFFIX = ".pqr"`. `_named`, the field's `accepts` and `drop()` take it
while the model has neither a structure nor a PQR file. `_take` and `_write` then call `charge/pqr.py:read_pqr` before
the file is copied, and write `inputs.pqr.path` and `inputs.pqr.format` in one `set_values`. `ToolState` gains `held:
bool = False`, served by Molecular's `states`; the page's `shownTool` and `show` take the first tool not held, and the
first where no state is read yet. The write answers `{select, tool}`; the host follows `select` today, and the form and
the molecule's drop then follow both. A PQR file given to a model with a structure is refused: "This model reads a
structure. Make a new model for a PQR file."

> **Outcome — `held` is sent only where it is true.** `ToolState.held` is `bool | None = None`, so the answer of a tool
> that is not held keeps its keys.

**Item 4.** `Opened.follows(kind, moved)` registers `moved(root, name, new)`, `new` None to forget, for a model's kind
or `study`. Each suite registers its dictionaries, and the Library its `_Shown`, so `tidy` clears nothing by hand.
`held.py:move_model` takes the `Opened` in place of the queue, and a study's kind too, and calls every one. Its callers
are `frame.py`'s `new_model`, `clone_model`, `rename_model`, `delete_model`, `new_study` and `clone_study`,
`suites/library.py:tidy`, and `history.py:forget`, to which `History._set` and `follow.py:Follow._named` pass the
`Opened`. Item 6 adds `delete_study`, and item 9 `first_study`, for each of the four items that it makes.

**Items 5 and 6.** `ProjectFile.deleted: list[str]` is written only where it holds a name, under
`nanopnp/project/v0.9`, as `layers` was added. It holds a name while that name is no study and a run or a sweep of the
study's own is kept.

| Call | Does |
|---|---|
| `ProjectRuns.kept_of(name) -> DeletedStudy` | The name with its `runs` and `sweeps`, whether or not the study exists: the runs of `of(name)` whose manifest's `case` file, and the sweeps of `sweeps(name)` whose plan's base, end in `studies/<name>.yaml`, each read by its last two parts as `_swept_study` reads a base; and those sweeps' points, among the runs |
| `ProjectStudies.delete(name, *, check=False) -> DeletedStudy` | Returns `kept_of(name)`; without `check`, takes the study's file, `folder.sweep_file(name)` and its open item away in one change, and lists the name where a folder is kept |
| `ProjectStudies.relist(gone=()) -> None` | Takes off the list each name that is a study again, and lists each name of `gone` that is no study and whose `kept_of` holds a folder; writes the project file only where the list changes |
| `ProjectRuns.deleted() -> tuple[DeletedStudy, ...]` | `kept_of` each listed name that is no study and holds a folder |
| `Store.evict_only(digests) -> tuple[StaleEntry, ...]`, new | Removes the entries of `_entries()` with those digests through `_remove`. It takes no lock, and its docstring says that the caller holds `cleaning()` |
| `ProjectStorage.clear_deleted(holding=) -> tuple[StaleEntry, ...]` | Inside one `Store.cleaning()`: reads `kept(holding)`; removes each listed study's run folders, less any that a sweep which stays names, then its sweep folders and a `runs/<name>/` left empty; takes the names off the list; reads `kept(holding)` again, and gives `evict_only` the digests no longer named. It calls neither `evict` nor `remove`, which take the lock again |

A run in `runs/<name>/` that names no study's file, and a sweep of another case that carries the name, stay where they
are and in no list; a later study of that name shows them as its own, as a study of the name does today.

The history keeps the list out of its steps. `History.step_of` leaves the key `deleted` out as it leaves `schema`, so
`_check` and `_set` neither compare nor write it from a step, and a clean-up between a deletion and its undo empties no
history. `History._set`, after `project.reload()`, calls `project.studies.relist(gone)` with the studies whose file the
step took away, at an undo and at a redo.

`free_name`'s callers `new` and `clone`, `import_case` and `first_study` refuse a name of `deleted()`: "The runs of the
deleted study x are still kept. Restore the study from the Edit menu, remove its runs in Settings, or choose another
name." The frame's writes are `delete-study {study, check}` and `clear-deleted`, the second in `UNRECORDED`; `StoreView`
gains the deleted studies' count, runs and size. The dialog reads *Delete the study x?*, "Its file and its sweep's
setup are removed. Its 12 runs stay until you remove them in Settings › Runs and storage.", the count that of
`kept_of`'s runs. *Remove the runs of deleted studies…* opens its dialog with `always: true`, as the two removals beside
it in `Settings.tsx:StoreBlock` do. `AnalysisSide.runs` and `_data_nodes` walk the studies and then `deleted()`, whose
*Open Runs* is held: "The study x is deleted."

> **Outcome — what the clean-up spares, and its button.** `clear_deleted` also keeps a run that another study's sweep
> names, and still frees the deleted study's name (§5.3.5). `Project.results.problems` lists no entry that names a kept
> run of a deleted study; one that follows such a study's newest run is still listed. *Remove the runs of deleted
> studies…* is never disabled, since a disabled button would lose the focus that returns to it: with nothing to remove,
> its question says so.

**Item 9.** `api/project/first.py:first_study(project, structure, *, name=None) -> str`, called by
`Project.first_study`. It stages the structure and the preset's inputs, then inside `importing`: the inputs placed, the
molecular body with `structure.source.path` and `structure.symmetry.point_group`, the continuum body of
`ProjectModels.new`, the preset by `copy_model(origin="presets")`, and the study, checked by `Case.load` before the
change ends. The name is the file's name less a final `.gz` and then its last suffix, each character that no item name
admits written `-`, its leading characters that are no letter or digit taken off, and the rest cut to 64 characters;
where nothing is left, it is `structure`.
`structure/orient.py:chain_group(file)` is `_first_group`'s body. The frame's write `first-study` takes one of `file` (an
upload), `path`, `pdb_id` and `example: true`, which passes `core/paths.py:structure_file("clya-2wcd.pdb.gz")`. The
example is `data/structures/clya-2wcd.pdb.gz`: two `REMARK` lines naming the
entry, its licence and the chains, then `.claude/scripts/gui/pore.py:cut(None)`, compressed with `mtime=0`; its source is
said in `tests/data/structures/README.md`.

**Item 10.** While a project holds no model and no study, the view area shows one panel, `FirstStudy.tsx`, in place of
its views in every suite. The start page's *Guided route* runs `app:new-project` and then `app:route`.

> **Outcome — the panel leaves the Library and a plugin's suite as they are.** An empty project makes its first model,
> or takes a shipped one, in the Library's views, and a plugin's suite shows the plugin's own items, so the panel stands
> in the six other suites. The component test reads a recorded folder of its own, `project/empty-project`.

**Item 11.** `suites/served.py:to_tool(item, tool)` stands beside `to_field`. `FormTable`, and in `scenes.py` the map's
head, `PlotScene`, `TableScene` and `MoleculeScene`, gain `next: Action | None`, drawn as a button under the empty
sentence by one function of `web/plugins/views/chrome.ts`. The four commands are `app:show-tool`, `app:show-field`,
`app:new-study` and `app:first-study`, new.

| State | Its action |
|---|---|
| No structure | The structure file's field |
| An unbuilt ensemble, protonation, density, outline, charge, region or mesh | The tool that builds it, under the item that owns it |
| No study, in the tree, the map, the matrix, Analysis | *New study…*, or the first study's panel on an empty project |
| No run | *Runs* of the study |
| No sweep | Sweep's axis field |

> **Outcome — what the button does where its tool is shown already.** `to_tool`'s command carries `focus: "action"`, on
> which `app:show-tool` focuses the form's main action, as *Build density*; both commands unfold a folded properties
> pane. A map that draws lines before its stage is built, as Region's, holds the button too, under its first note. A
> form's table whose own tool builds it holds none, as the form's footer holds that build. The empty states that ask for
> nothing, as a PQR model's *Nothing to build.*, are listed in `test_gui_scenes.py:NOTHING_MISSING`, each with its
> reason. The scenes' Python argument is `leads_to`, since `next` is a builtin that their builders call.

**Items 13 and 14.** `gui/web/route.py:route(project, queue, study) -> RouteView`, read as `frame/route`. Its steps:

| Step | Lit control | Done when | *Next* is refused while |
|---|---|---|---|
| 1 Structure | The first study's panel; then Prepare's *Save prepared structure*, or *Build ensemble* where the file passes the check | `preflight` reuses `structure` | No study; stage 1 not built, with its refusal |
| 2 Charges | Protonation's *Build* | It reuses `protonation` | Not built |
| 3 Mesh | Mesh's *Build mesh* | It reuses `mesh` | Not built |
| 4 Salt | `electrolyte.concentration_M` | Step 5 is | Unset, or outside 0 < c ≤ the set's `validity_range`, or the exposed range |
| 5 Bias | `boundary_conditions.bias_V` in Study setup | It is not 0 | Unset or 0 |
| 6 Run | *Run study* | A run of the study waits, runs or has finished as the study stands | The study is blocked |
| 7 Queue | The panel's *Queue* | That run has finished | It has not ended, or it failed, with its cause and its link |
| 8 Conductance | Analysis's *Quantities* | The last step | Never: *Finish* closes it |

Step 4 counts as done where step 5 is, as its row says, and steps 1 to 3 where step 6 is, since a run that waits, runs
or stands went through them. No other step is done by a later one: a study with a bias set and nothing built opens at
step 1. The study is the tab's open one, else the project's first. The read's
topics are the frame's project, queue and file topics. `Route.tsx` holds the tab's step with `state.set`, finds the
control by its hook after `showTool` or `showField`, and draws a ring whose shadow dims the rest, both with
`pointer-events: none`. The card is a `role="dialog"` without `aria-modal`, placed on the side with room, or at the
foot under 720 px; *Show it* focuses the lit control, and Escape in the card leaves the route. The layer stands under the
menus and dialogs, and moves without animation under `prefers-reduced-motion`.

> **Outcome — what a step reads (item 13).** The library's new `Project.runs.standing` (§5.3.5) says whether a run
> stands, since a run is not stale where its study's own bias moved. *Next* on step 6 is also refused while no run has
> started. A failed or stopped run that the queue still lists leaves the route at step 7, with its cause, where the
> store holds steps 1 to 3; it may have ended before any stage, so otherwise the route stands at the first of them
> that is not built. A molecular model that names no structure lights the structure file's field, or counts as done
> where the continuum model gives the pore. A salt from 5.3 M up moves the mesh's key, so a refused salt comes before
> the mesh it would size: the route stands at step 4. A stage that the study does not walk, as one whose result a file
> gives, counts as done. In a project of models without a study, step 1 lights *New study…*. `route` also takes the
> look and the store's count of clean-ups.

> **Outcome — the layer on the screen (item 14).** The tab keeps with `state.set` that it shows the route, and of which
> project, not the step: a reload opens at the server's first step not done. The card stands at the window's foot or
> head under 768 px, where the regions stand in one column, and not under 720 px. Where a lit field, form or tab has no
> room beside the card, its box or its tab's name alone is lit. From 768 to 960 px the drawer's button is lit first, and
> the layer stands over the open drawer. *Next* never moves by itself. A model from a PQR file builds nothing, so steps
> 1 and 2 count as done and light the field that the file sets (`route.py`). *Guided route* on the start page opens
> *New project…* first, and the route goes on in the project made.

> **Outcome — the route walked (item 15).** (k) runs on a server of its own over an empty project and sends what each
> step's lit control sends, 40 s on one core. It found one fault: a build that ended while the route was read gave one
> answer that called the step *not built*; `route.py` now asks what builds once a read, before the plan. (o) goes on
> through both presses of step 1, so that the reload opens at step 2. `tests/ci_tests.txt` also gains (i)'s walk (9 s)
> and (j) (19 s with its state `shared`), added by hand: the whole list is recorded on four idle cores.

**Item 22.** Added at the review of part 1 (its finding 11; RUL-8.17-7). `held.py:forget_project(opened, root)` is
called where the workbench makes a project: `frame.py:_created`, for *New project* and *My library*, and
`suites/library.py:_save`, whose first save makes the library. It calls `Opened.forget`, which stops and drops the
folder's queue, drops its history and its delayed calls, has the follower, the staleness watch, the console and the
notebook server forget it, counts one more clean-up, since `preflight` keeps its answers by that count, and calls each
suite's `Opened.forgets`; and then what `gui/web` holds by the folder: builds, drafts, outline edits, chosen models and
drawings; and last what a plugin's holders hold. `Opened.vacate` runs before the project is made, and waits for the
earlier one's solves to end. The console keeps its count of lines, because a page takes only the lines past the last it shows.

**Items 23 to 25.** Added after part 2's review (RUL-8.17-8). *23:* `CodeControl` tells what is typed from a reference
set with the text, as `TypedControl` does since `7abde82`. *24:* the readers' bare exceptions become
`StructureInputError` in `load_universe`, which every caller uses, so `orient.py:UNREADABLE` goes. *25:* the third fault
was run on `463edaf` over a server of the state `shared`: with the open project's folder emptied and a project made in
it, the tab did not reload, kept `study/charged-tube` selected, and saved the earlier project's arrangement into the new
project's file. The server marks each project that it makes with a value of its own, `ProjectView.made`, sent only where
the server made the project open; the page reloads where the mark is another than the one it laid out, and a tab's kept
place and route count only under the mark that they were kept with. A server that restarts sends no mark, which reloads
nothing.

**Item 26.** Added at the build of item 20 (RUL-8.17-9). The browser test (q) was run first on `7517338`: with the
event stream cut, a temperature typed in the tab went into the new project's model of the same name. The page sends
the mark that it laid out, or `none`, in the header `X-Nanopnp-Made` of every write, a plugin's too, and
`app.py:_replaced` refuses a write that names the held project's folder under another mark. It asks under the lock that
orders the writes, before the write is called or recorded. The frame's notice then holds *Reload*, as for a tab that
shows another folder's project.

**Item 20.** The kit found no fault in the new states.

> **Outcome — what the measures found (item 20).** Two faults, both fixed. The route dimmed the page by a quarter, so
> text on a selected row fell to 4.1:1 and a box's edge to 2.5:1 in the dark theme, while every control stays in use;
> the kit reads each colour as set and did not see it. The dimming is now 12 %, which a test holds (VER-126 (l)). And
> after the shown study was deleted, *Study* kept a blank view area; the project map now opens there (VER-126 (n)). The
> 1.07:1 of a fold button in Molecular's state `new-model` is the pointer's hover fill, drawn the same at `9b80261`:
> since this package the state's own click leaves the pointer there. The state now presses its button by Enter, as three
> others do since WP8.16. The frame's keys gained the route's four actions.

**Item 17.** `docs/guide/workbench/` holds `route.md`, `library.md`, `physics.md`, `continuum.md`, `molecular.md`,
`meso.md`, `study.md`, `analysis.md` and `python.md` (Python beside the workbench, the console). Each present heading of
`docs/guide/workbench.md` that moves stays there with its anchor, one sentence and a link.

> **Outcome — the pictures (item 18).** They were shot from plain servers, light at 1440 × 900, since the kit's servers
> show the gallery's own suite. Molecular's, Meso's, Continuum's and Physics' come from `pore.py`'s project of ClyA with
> the shipped ePNP-NS preset and one study, so the README's mesh is ClyA's and keeps its caption; Study's and Analysis's
> from `solved.py`, the Library's from the state `shared`, and the route's from an empty project and the example pore.
> `docs/getting-started.md` names the route as the browser's way to a first run.

### Work items

Part 1.

- [x] 1. `io/defaults.py`, `api/project/models.py`, `api/project/problems.py`, `suites/physics.py`, the recorded
  answers of `project/shared` and `library/shared`, §5.3.5 on a new model, `Project.changes` and `Project.reset` (D7);
  done when VER-126 (b) in `tests/tier1/api/test_models.py` and `tests/tier1/gui/test_gui_physics_side.py`,
  `tests/tier1/api/test_project.py`, `tests/tier1/gui/test_gui_answers.py` and `web/tests/suites/library.test.ts` pass.
  **Executor:** main
- [x] 2. `suites/molecular.py`, `gui/web/molecular.py`, `forms.py:ToolState`, both `workbench-api.d.ts`,
  `RowStates.tsx`, `Rail.tsx`, `commands.ts`, `Form.tsx`, `views/molecule/view.ts`, `docs/guide/plugins.md` (D5); done
  when VER-126 (f) in `tests/tier1/gui/test_gui_molecular_side.py`, (n)'s row in `web/tests/frame/project.test.ts`,
  `test_gui_answers.py`, `web/tests/suites/molecular.test.ts` and `tests/gui/suites/test_gui_molecular.py` pass.
  **Executor:** main
- [x] 3. `api/project/transfer.py:_Importer.copy_model`, §5.3.1's NOTE on model files (D8); done when VER-126 (c) in
  `tests/tier1/api/test_project_library.py` and `tests/tier1/api/test_project.py` passes. **Executor:** main
- [x] 4. `gui/workbench/opened.py`, `held.py`, `history.py`, `follow.py`, `frame.py`, and the six suites that hold a
  value by name, `suites/{molecular,continuum,meso,physics,study,library}.py` (D9); done when VER-126 (h), for a model
  made, cloned, renamed, deleted, tidied, undone and removed by another program and for a study made and cloned, in
  `tests/tier1/gui/test_gui_frame_side.py`, `test_gui_history.py`, `test_gui_library_side.py` and `test_gui_follow.py`
  pass. **Executor:** main
- [x] 5. `io/project.py`, `io/store.py:evict_only`, `api/project/{studies,runs,storage,transfer}.py`, §5.3.5 on a
  study's deletion (D6); done when VER-126 (d) and (e) in `tests/tier1/api/test_project_deleted.py`, new, and
  `tests/tier1/api/test_store.py` pass. **Executor:** main
- [x] 6. `gui/workbench/frame.py`, `history.py`, `suites/analysis.py`, `web/src/frame/{commands,store}.ts`, `Rail.tsx`,
  `Settings.tsx`, `web/tests/writes.json`, two states of `frame.states.json` (D6); done when VER-126 (g) but its first
  study, and (h) for a study deleted, in `tests/tier1/gui/test_gui_frame_side.py`, `test_gui_history.py` and
  `test_gui_analysis_side.py`, (n)'s deletion in `web/tests/frame/project.test.ts`, (n)'s clean-up in
  `web/tests/frame/settings.test.ts`, and `tests/gui/frame/test_gui_tree.py` pass. **Executor:** main
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. Close part 1 (D11); done when it lands and its pull request is open. **Executor:** main

Part 2.

- [x] 9. `api/project/first.py`, `api/project/__init__.py`, `structure/orient.py`, `suites/molecular.py:_first_group`,
  `frame.py`'s write, `data/structures/clya-2wcd.pdb.gz`, §5.3.5 on the first study (D1, D2); done
  when VER-126 (a) in `tests/tier1/api/test_project_first.py`, new, (g)'s first study and (h) for the items that it
  makes in `test_gui_frame_side.py` and `test_gui_history.py`, and `test_gui_molecular_side.py` pass.
  **Executor:** main
- [x] 10. `web/src/frame/FirstStudy.tsx`, new, `ViewArea.tsx`, `commands.ts`, `store.ts`, `writes.json`, the start's and
  the empty project's states of `frame.states.json` (D1, D2); done when VER-126 (n)'s first study, the example pore's
  button with it, in `web/tests/frame/first.empty.test.ts`, new, and
  `tests/gui/states/test_gui_states_empty_refused.py` pass. **Executor:** main
- [x] 11. `suites/served.py`, `forms.py`, `scenes.py`, the seven suites, `gui/web/{plane,meso,library}.py`,
  `web/src/scenes.d.ts`, `FormTable.tsx`, `Rail.tsx`, `views/{chrome.ts,map,plot,table,molecule}`, `study/map.ts`,
  `library/matrix.ts`, `docs/guide/plugins.md` (D4); done when VER-126 (j) in `tests/tier1/gui/test_gui_scenes.py`, (m)
  in `web/tests/views/{map,plot,table,molecule}.test.ts`, `test_gui_answers.py`, `web/tests/suites/` and
  `tests/gui/states/` pass. **Executor:** main
- [x] 12. Compaction checkpoint. **Executor:** main
- [x] 13. `gui/web/route.py`, new, `frame.py`'s read `route` (D3); done when VER-126 (i) in
  `tests/tier1/gui/test_gui_route.py`, new, passes. **Executor:** main
- [x] 14. `web/src/frame/Route.tsx`, new, `App.tsx`, `ViewArea.tsx`, `TitleBar.tsx`'s Help menu, `commands.ts`,
  `frame.css`, a state a step in `frame.states.json`, `docs/design/workbench.md`'s *The guided route*, its steps 4 and 6
  (D3); done when VER-126 (l) in `web/tests/frame/route.test.ts`, new, and `tests/gui/frame/test_gui_frame.py` pass.
  **Executor:** main
- [x] 15. The route walked, FR-36's row of the traceability matrix, `tests/ci_tests.txt` (D3); done when VER-126 (k) in
  `tests/tier1/gui/test_gui_route.py`, marked `ci`, and (o) in `tests/gui/frame/test_gui_first_study.py`, new, pass.
  **Executor:** main
- [x] 16. Close part 2 (D11); done when it lands and its pull request is open. **Executor:** main

Part 3. Items 22 to 26 are the author's additions (RUL-8.17-7 to RUL-8.17-9). Item 22 is built first, and items 23 to
26 after the checkpoint, before item 20 closes.

- [x] 22. `gui/workbench/{held,opened,frame,follow,outdated,console,notebooks}.py`, `gui/web/{builds,continuum,meso,
  molecular,physics}.py`, the seven suites, §5.3.5 (D9; RUL-8.17-7); done when VER-126 (p) in
  `tests/tier1/gui/test_gui_frame_side.py` and `test_gui_library_side.py` passes. **Executor:** main
- [x] 17. `docs/guide/workbench.md`, `docs/guide/workbench/` but the route's page, `mkdocs.yml`, `docs/guide/index.md`
  (D10); done when `uv run just docs` and `uv run .claude/scripts/links.py --anchors` pass. **Executor:** main
- [x] 18. `docs/guide/workbench/route.md`, the eight pictures of `docs/guide/img/`, the README's two alternative texts,
  `docs/getting-started.md`'s link to the route (D10); done when `uv run just docs` passes. **Executor:** main
- [x] 19. Compaction checkpoint. **Executor:** main
- [x] 23. `web/src/frame/Form.tsx:CodeControl` (finding 13 of [part 2's review](../../code_reviews/wp8.17-3.md);
  RUL-8.17-8); done when VER-102 (r) in `web/tests/frame/robust.test.ts` passes for the code box and fails without the
  change. **Executor:** main
- [x] 24. `structure/read.py:load_universe`, `structure/orient.py`, `gui/web/route.py`, §5.2's NOTE on stage 1 (finding
  15 of the same review; RUL-8.17-8); done when VER-48 in `tests/tier1/structure/test_structure_stage.py` refuses each
  damaged file in words, and `tests/tier1/api/test_project_first.py` passes. **Executor:** main
- [x] 25. `gui/workbench/{opened,frame}.py`, `web/src/main.tsx`, `web/src/frame/{store,places,commands}.ts`, §5.3.5
  (RUL-8.17-8, over RUL-8.17-7); done when VER-126 (p) in `tests/tier1/gui/test_gui_frame_side.py` and (q) in
  `tests/gui/frame/test_gui_first_study.py` pass. **Executor:** main
- [x] 26. `gui/workbench/app.py`, `suites/served.py`, `web/src/platform/server.ts`, `web/src/frame/store.ts`,
  `docs/guide/plugins.md`, §5.3.5 (RUL-8.17-9); done when VER-126 (p) in `tests/tier1/gui/test_gui_plugin_side.py` and
  (q) in `tests/gui/frame/test_gui_first_study.py` pass, the second failing without the change. **Executor:** main
- [x] 20. The kit's marks K1, K2, `cut`, `words`, K3 and K11 over the new states, in `docs/design/audit/wp8.17.json`,
  with the walk of WCAG 2.2's criteria that the route's layer meets; the review items of the status line closed;
  `changelog.d/wp8.17.md`; the phase plan's entry and this plan's Outcomes (D13); done when the code and review say so.
  **Executor:** main
- [x] 21. The digest (`/np-gui publish`) (D13); done when its marks are collected. **Executor:** main

### Verification

VER-126's row lists each assertion. Each file runs as `uv run pytest <file>` or `uv run just web-test <file>`, a browser
file with `NANOPNP_REQUIRE_BROWSER=1`. No assertion has a tolerance: each compares files, names or a stored value.

| Test file | Tier | Identifiers | How it gets its object, and its oracle |
|---|---|---|---|
| `tests/tier1/api/test_models.py`, `tests/tier1/gui/test_gui_physics_side.py` | 1 | VER-126 (b) | A model of `new`, and one written with each registered model's name; `VALIDATED_CORRECTIONS` and `declaration(name).unread`; for *Reset*, a model, a full copy, a fork of a new model, a fork of a model whose file sets `none`, a fork of one that leaves the path unset, and a study over each, by `fork` and `ProjectStudies.new`; the file read from disk and the study's resolved case; the form's write on the state `charged-tube` |
| `tests/tier1/api/test_project_library.py`, `test_project.py` | 1 | VER-126 (c) | A copy by `save_variant(copy=True)` in one project, taken and imported into a second that holds another model of the parent's name; the file read from disk, and the resolved case's hash |
| `tests/tier1/api/test_project_deleted.py`, new | 1 | VER-126 (d), (e) | A project built in the test whose run records, manifests, sweep plans and store entries are written by one helper of the file, one set for each kind that must stay: a study's run names `studies/<name>.yaml` as its `case` file, and the case that is no study's names none. The folders listed before and after; the clean-up run on the project's own store, whose `cleaning()` takes the gate; a walk's lock held by a second `Store` |
| `tests/tier1/api/test_project_first.py`, new | 1 | VER-126 (a) | `pore.py:cut((100, 130))`, also copied under each of the three file names; the tube of `tests/conftest.py:write_tube_pdb` with its residues renamed to water; a PQR file written by hand; the shipped example by `structure_file`, read with `gzip` and by `chain_group`, and given to `first_study`, which builds nothing; the project folder's bytes before and after |
| `tests/tier1/gui/test_gui_molecular_side.py` | 1 | VER-126 (f) | The state `pore` with an empty model; a PQR file written by hand, whole and broken |
| `tests/tier1/gui/test_gui_frame_side.py`, `test_gui_history.py`, `test_gui_analysis_side.py`, `test_gui_library_side.py`, `test_gui_follow.py` | 1 | VER-126 (g), (h) | The state `shared`, a queue entry that waits, and a run of its study written by `test_project_deleted.py`'s helper; the files' bytes, the project file's list and the history's steps after each write, undo and redo; the `first-study` write with `example` on an empty project; every callback that `Opened.follows` holds, so a suite that keeps a value and registers none is found by the walk of each side's dictionaries, the Library's `_Shown` among them |
| `tests/tier1/gui/test_gui_frame_side.py`, `test_gui_library_side.py`, `test_gui_plugin_side.py` | 1 | VER-126 (p) | The state `charged-tube` and a second project, each filled in every place that `tests/gui/gui_named.py` finds by its walk; the first folder removed and made again from the state's case file |
| `tests/tier1/gui/test_gui_scenes.py` | 1 | VER-126 (j) | The states `empty` and `shared`, and a first study unbuilt; every served form and scene of the seven suites, walked by the tools' list |
| `tests/tier1/gui/test_gui_route.py`, new | 1 | VER-126 (i), (k) | A project walked by the server's writes over the cut of 2WCD, the store's entries for (i) those of `pore.py:build`, and for the bias set with nothing built the deposited cut with one write of the bias; for (k) a mesh of size scale 5 in a reservoir of 30 nm, about 25 s in all, marked `ci`; the run record's `conductance_S` |
| `web/tests/frame/{route,first.empty,project,settings}.test.ts` | component | VER-126 (l), (n) | Recorded answers of `project/charged-tube`, `panes/empty` and `project/shared`; the route's answer changed by step in the test; the elements at the lit control's corners by `document.elementFromPoint`; the third removal in the test of the two that stand, with the setting `confirm` off |
| `web/tests/views/{map,plot,table,molecule}.test.ts` | component | VER-126 (m) | Each view's recorded scene emptied in the test and given a `next` |
| `tests/gui/frame/test_gui_first_study.py`, new | browser | VER-126 (o), (q) | A server of its own on an empty project, and one of the state `charged-tube` whose folder the test empties; the files read from disk |
| `docs/` built strictly | none | VER-45 | `uv run just docs` |

(e)'s *no other run* has one assertion for each kind that must stay: another study's run, its sweep's point, a run of a
case that is no study's and a sweep of another case, both under the deleted study's name, and a stored entry that
nothing uses. D6's *always asks* is (n)'s: the third removal asks with the confirmations off and sends nothing before
the answer, as *Delete…* does. (h)'s *every* is the walk of each side's dictionaries. (j)'s *every* is the walk of the
tools, with its listed exceptions.

> **Outcome — the cost, against the In brief's estimate.** It was about 3 sessions, 12 to 18 agent hours and about 6
> more times the author acts. Up to part 3's last land, by `usage.py --summary`, the package took 3 sessions, 27
> sub-agents, 10.9 agent hours and 13 touches (claude-fable-5-2 0.09 M out, 14 M cached; claude-opus-5-6 1.42 M out,
> 265 M cached; claude-sonnet-5-6 0.11 M out, 7 M cached). Six first windows of `/np-implement` read over the
> 10,000-word limit: 23,799, 23,205, 19,724, 13,216, 12,566 and 11,292 words.

### Out of scope

- The composer's page of the guide and its chips: WP8.18.
- A PQR file as the charges of a model that has a structure, in the workbench: the author's, by a later ruling
  (RUL-8.17-3 took the other way); the library does it.
- A study renamed, and a study or a run deleted from the command line: the author's, on request.
- A run deleted alone, or a project deleted: the author's, on request.
- QR-10's observation, a person who runs the route unaided: v1.0's release candidate (`SPECIFICATION.md` §3).
- A digest by a person with a screen reader: the author's.

### Open questions

None blocks the build.
