# WP8.08 — Molecular

**Status: a draft, not started; one decision waits for the author's marks on a choice panel.** Drafted and
grounded at `4630be2` on 10 December 2026 by Fable 5.2 at high effort; the rulings RUL-8.08-1 and RUL-8.08-2
recorded, D10 grounded again and D9's choice panel drawn at `3b4bf92` by Opus 5.5 at high effort. Serial, by the
author. Inherits the Phase 8 plan's entry,
[WP8.07's builds in the frame](wp8.07-continuum.md), [WP8.06's served form](wp8.06-physics.md), [WP8.05's
views](wp8.05-the-shared-views.md) and [the design document](../../design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** Molecular is the third suite in the new workbench. Select a molecular model in the project tree
and six tools stand under it: Prepare structure, Ensemble, Protonation, Charge edit, View and Exposed values, each
row showing whether its part is built. The molecule is drawn once and kept as you move between the tools. You pick
a residue by clicking it, or by keys from a list. As you ruled, the titratable groups stand in a table beside the
molecule, with a filter, where today three windows open over it. A structure file is taken from the
workbench's computer or from yours. When one of the structure's seven checks stops a build, as a file
that lies tilted stops every first one, the workbench says it in plain words with what to change. Today's workbench keeps Molecular, one flag away.

**Cost.** One carried session, 9 to 14 agent hours, and about six times you act: three questions, the choice
panel's marks, this plan's merge, the digest's cards and the package's merge. No new download.

**What could go wrong.** The table of a whole pore holds about a thousand rows and may draw slowly; the measures
time it. A click on a thin cartoon may miss its residue; the list always reaches it. Without a graphics card the
molecule turns slowly, as today.

**Your call.** Mark the choice panel: View setting the charge colours beside the 3D background (A), or the
background alone with the colours in the settings window (B). *Recommendation:* A, since the window covers the
view whose colours it changes. Then this plan is finished for your merge.

## Execution brief

**Scope.** The Phase 8 plan's WP8.08 entry: Molecular's move, with REV-241's points the polish pass held and
Molecular's part of REV-262. **Depends on** nothing unmerged. **Pointers:** ADR-004's *Plugins*; IF-09, FR-31,
FR-34; QR-13, QR-16; §5.3.5; WB-24, WB-30, WB-39, WB-40, WB-48, WB-75 to WB-79, WB-89; RUL-P8.3-1, RUL-P8.3-4,
RUL-P8.3-5; criteria 3, 4, 6 and 8 (K1 to K4, K11, C3, P1). **To amend at the finish, with the rulings:** VER-106,
new, and Appendix A; VER-102 (m); VER-103 (l), (m); ADR-004's *Plugins*; the design document's Molecular rows and a
row per ruling; the record `specification/history/wp8.08-molecular.md`.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One logic, two shells | What `_MolecularPane` decides without NiceGUI moves to `gui/web/molecular.py`; both shells call it | RUL-P8.3-1; WP8.07's D2; decided by the plan |
| D2. The tools and their rows | Six served tools under a molecular model. Prepare and Ensemble show the ensemble's state, Protonation and Charge edit the protonation's. A model that reads a PQR builds nothing: those four rows say so and their values are held. A linked variant's three first forms are held, as its parent's | WB-39 to WB-41; RUL-8.06-1; decided by the plan |
| D3. Two molecule views | Prepare opens *Orientation*, side on with the axis and the leaflets. The other four share *Structure*, whose look the server holds by project and model. A pick or a look that keeps the structure reads no file again | WB-40; mark P1; decided by the plan |
| D4. Picking a residue | A click in the molecule writes the residue's key; the scene names the residues drawn selected, every chain's copy in Charge edit. No camera move. *Find a residue* is a text box, as `GLU 57`, `57` or `A:57` | WB-24; QR-16; decided by the plan |
| D5. The residue lists | *Titratable groups* is a table view beside the molecule, with a filter; a row picks its residue and a pick marks its rows. The unapplied states and the warnings fold open in the form. No window opens over the view | WB-24, WB-90; ruled by the author, RUL-8.08-1 |
| D6. A structure file | A new field kind, `file`: *Browse…* over the frame's folder browser, and *From this computer…*, the system's picker, sent inside the write, at most 64 MB. Either is copied into the project's inputs. The trajectory stays a typed path | WB-40, "Both"; ADR-004's five routes; decided by the plan |
| D7. Prepare | As today: tilt, azimuth, the *cis* end, the registration residues and the centre are held by the server until *Save prepared structure*, which writes the file, names it in the model and starts *Build ensemble*. Chains are a text box and a folded table of the file's chains | WB-40; REV-243 is WP8.14's; decided by the plan |
| D8. Charge edit | As today: edits on a model that is no variant are staged by the server until *Save as variant*, a section of the form. A write may answer with the item to select | §8.2.19 U6; §8.2.31 AG9 to AG11; decided by the plan |
| D9. The settings and the view | **The author's, open.** Recommended: View's form sets *Background* and *Charge colours*, the user's two settings; the settings window stays as ruled. The author asked to compare both by eye first: the choice panel `docs/design/choices/07-molecular-view.html`, round 1 of the digest `molecular` | WB-30, WB-39; REV-241; the ruling at the panel's marks |
| D10. A stopped build | Each of the structure's seven checks is said in the workbench's words, with its numbers, what to change and a link to the value; the channel's drift, no named check, keeps the library's message | WB-89, WB-91; ruled by the author, RUL-8.08-2 |
| D11. Exposed values | As Physics' and Continuum's; an edit's value is labelled *Charge change of edit 1* | RUL-8.06-2, RUL-8.06-3; decided by the plan |
| D12. REV-241's other points | Each is checked on Molecular's screens and recorded met or fixed; five glossary terms are added and marked on their fields. The PQR point stays WP8.17's | RUL-P8.3-4; decided by the plan |
| D13. Verification, the fixture, the digest | The clauses named above. One project, built by a kept script from the repository's 2WCD file: residues 100 to 130 for the tests, the whole chains for the measures and the digest, as WP8.06's D13 | Criteria 3, 4, 6, 8; RUL-P8.3-5; decided by the plan |
| D14. Lanes | Serial | Ruled by the author at the plan's start (RUL-p722-1) |

### Grounding

Facts at `4630be2`.

**D1.**

- `gui/web/tools.py:_MolecularPane`, about 870 lines, imports NiceGUI. These touch no element: `parent`, `variant`,
  `inputs`, `source`, `record`, `raw_source`, `choices`, `edits`, `in_place`, `charged`, `readout`'s rows,
  `warnings`, `membrane_warning`, and the module's `_draft` with `_DRAFTS`, `_CHAINS`, `_angles_of`,
  `_registration`, `_unapplied`, `_unapplied_keys`, `_warnings`, `_edit_text`, `EDIT_KINDS`, `EDIT_STATES`
  (`charged`, `neutral`), `STRUCTURE_SUFFIXES`, `OVERLAY_MOST` and `LINKED_NOTE`.
- `gui/web/molecular.py:MolecularModel` holds `membrane()`, `pqr()` and `has_structure()`; `molview.py` imports no
  NiceGUI and holds `scene`, `structure_text`, `annotation`, `residues`, `titration_states`, `frame_count`,
  `REPRESENTATIONS` and `COLOURINGS`. No test but the classic browser's, `tests/tier1/test_gui_screens.py`, runs them.

**D2.**

- `builds.py:BUILDS` gives `prepare` and `ensemble` the stage `structure`, `protonation` and `edit` the stage
  `protonation`, `view` and `exposed` none. `BuiltModel.unbuilt` and `build_held` return None, and
  `MolecularModel` overrides neither.
- Measured on `states.boot("charged-tube")`: its molecular model reads `inputs/atoms.pqr`, `has_structure()` is
  False, and `tool_states` gives its four building tools `empty`, *not built*.
- `screens.SUITES`' Molecular: `prepare` with `structure.source.path`, `.chains`, `structure.symmetry.point_group`
  and `.axis`; `ensemble` with three fields; `protonation` with three; `edit` with `charge.edits`; `view`;
  `exposed`.
- `Project.models.set_value` validates the whole model: on a model with no `structure:` block a first
  `structure.source.path` is refused for the missing symmetry (REV-242, WP8.17's). The workbench creates no model.

**D3, D4.**

- `web/plugins/views/molecule/view.ts` draws `MoleculeScene` (`document`, `files`, `background`, `topics`): it
  loads the document again on every read, keeps the camera where the document is the same, takes a background
  only as `#rrggbb`, and has no click, no selection and no colour bar. `swapped` replaces each string of the
  document that `files` names by a blob of its address.
- `molview.scene` writes `<structure_url>&frame=<k>` for each frame and the annotation's address under
  `color_from_uri`; `side_on` a membrane draws the leaflets and opens side on. Today's `bridge.js` selects by
  `<chain>:<number><insertion code>` and moves no camera.
- `app.py:_call` answers a read with `{"value": …}` or with `Arrays`; nothing returns a text. ADR-004 lets the
  page reach the server by five routes, and a plugin adds none.
- `frame.py:look` gives `Look.positive`; `settings.py` declares `viewer_background` (`near-black`, `theme`,
  `white`) and `charge_colours`; `frame.py:FrameSide.setting` saves a user's setting and names `frame:settings`.
  `gui/web/theme.py` resolves `theme` in CSS, which the server cannot: the page's theme is the tab's.
- `commands.ts:openViews` opens each of a tool's views in the active area as tabs and brings the first forward;
  `workspace.split` splits the active view's area. `ViewRef` is `kind` and `subject`.

**D5.**

- Today *Find a residue* is a searchable list in the pane, and *Titratable groups*, *States left unapplied* and
  the warnings each open a dialog over the view, the first paged at 15 rows (`show_states`, `show_listed`).
- `views/table/view.ts` draws `TableScene` (`title`, `columns`, `rows`, `notes`, `topics`) as a plain table: no
  filter, no row to pick. Each cell goes through `sentence`.
- `titration_states(model)` gives a row per group of the first frame: `group`, `kind`, `pka`, `applied_e`,
  `expected_e`, `unapplied` and the residue's `key`.

**D6 to D8.**

- `workbench-api.d.ts:Field.kind` is `number`, `text`, `choice` or `toggle`. `Dialogs.tsx:Browse` lists a
  folder's folders, and its YAML files where `files`, from the read `frame/folders`, which returns every file's
  name. `served.ts:servedForm` drops a write's answer.
- `Project.inputs.add(path)` copies a file into `inputs/` and returns it; `inputs.path_for("molecular", file)`
  gives the model's relative path.
- `structure/orient.py`: `protein_chains(source)`; `orient_pore(source, chains=, cis_end=, registration_residues=,
  centroid_z_nm=, axis=, out=)` writes `out` and `out.with_suffix(".prepare.json")`, a `PreparationRecord`;
  `prepared_pore(source, directory=, …)` names the file by a digest and writes it once. Measured on the deposited
  2WCD: `protein_chains` 1.1 s, 24 chains; `orient_pore` on chains A to L 1.5 s, tilt 22.93°, method `covariance`.
- `fields.FIELDS` marks `structure.source.chains` as `chains`, which today's pane draws as chips that take a typed
  group, `A+B`; the schema's value is one string, `all` by default.
- `Project.models.save_variant(parent, name, edits, copy=)` writes the variant; a linked one holds `variant_of`
  and its `charge.edits` alone.

**D10.**

- `structure/axis.py:SymmetryGateError` has no `__init__` of its own, so it takes no `criterion` and no
  `numbers`; `geometry/gate.py:GeometryGateError.__init__` sets both, the numbers through `core/errors.py:numbered`.
- The structure's stage raises it at 11 places, seven named checks: `axis.py:gate_axis` the azimuthal spacing, the
  rotation angle and the orientation; `axis.py:check_z_axis` and `cavity.py:check_z_channel` the axis
  displacement; `cavity.py:_voids` the channel; `cavity.py:channel_axis` and `gate_channel` the coverage;
  `gate_channel` the convergence and the orientation; `cavity.py:refit` the drift, no named check. None has a
  `criterion` or `numbers`; `gate_axis`'s orientation names no case path.
- `checks.py:CHECKS` words stages 5 and 6 alone, by `(kind, criterion)`, and `said` returns None for any other.
  `tests/tier1/test_structure_axis.py`'s `test_ver48_gates_fire`, `test_ver48_axis_z_beyond_the_budget_is_refused`
  and `test_ver48_the_channel_axis_gates_fire` raise each named check but the channel's.

**D11, D12.**

- `served.py:Exposing(kind)` builds the form's section and the table for any kind. `exposable_paths("molecular")`
  gives `charge.edits.0.charge_change_e`, `charge.edits.0.radius_scale`, `charge.ph` and the two
  `structure.ensemble.frames` values; `fields.label_of` writes the first as *Charge change e*.
- In the rebuilt frame: `Rail.tsx` lists a suite's tools under each item and marks the row selected, and each
  group shows its count; `BottomPanel.tsx:stateOf` says *Dropped* for an entry dropped or stopped;
  `frame.css:.np-Overlay` covers the page at 25 % black; `FoldedRail` shows each kind's count and state.
  `glossary.py:GLOSSARY` has `variant` and `molecular-model`, and no term for pKa, titration, a point group, *cis*
  and *trans* or the registration residues.

**D13.**

- Measured on a project of chains A to L, residues 100 to 130, of `tests/data/structures/2wcd.pdb.gz` (2,964
  atoms, point group C12): as deposited, *Build ensemble* ends in 0.9 s, refused by the orientation gate at
  22.89° against 10°, Prepare's and Ensemble's rows `blocked`; `prepared_pore` 0.05 s; the prepared model builds
  both stages in 2.6 s, 372 residues, 180 titratable groups, net charge −24 e; a linked variant with
  `{residue: GLU 129, charge_change_e: 1}` builds in 1.2 s to −12 e.
- On the whole chains A to L (26,844 atoms): the ensemble 1.5 s, the protonation 86 s; 3,420 residues, 1,092
  groups, −60 e.
- `tests/tier1/gui_views.py:serve` starts `nanopnp gui --state <state>`; the command also takes a project's
  folder. `render_workbench.py:start` starts each of a states file's `servers` by its `state`. `kit.cjs:viewsP1`
  opens the gallery's map and molecule by the commands `measures.open` names. `gui_views.py:gallery` loads a script of
  `.claude/scripts/gui/` as a module.
- `render_shell.py` shoots today's Molecular on a project given to `server --project`.

### Implementation details

```text
src/nanopnp/gui/workbench/suites/molecular.py    web/plugins/molecular/plugin.json  index.ts
.claude/scripts/gui/pore.py  molecular.states.json
tests/tier1/gui_molecular.py  test_gui_molecular.py
```

**The interface** (item 1). In `workbench-api.d.ts` and the example's copy, `scenes.d.ts`, `forms.py`,
`scenes.py`, `interface.py` and `app.py`:

```ts
// Field.kind adds "file"; Field: accepts?: string[]; folder?: string
// a served write of a file: {field, value: <a path on the server>} or {field, file: {name, data}}, data base64
// a served write may answer {select: "<kind>/<name>"}: the host selects that item
// ViewRef: beside?: "right" | "down"
// MoleculeScene: background: "#rrggbb" | "theme"; picked?: string[];
//   bar?: {title: string; low: string; high: string; stops: string[]};
//   writes?: {pick?: string}; context?: Record<string, string>
// TableScene: keys?: (string | null)[]; picked?: string[]; filter?: boolean;
//   writes?: {pick?: string}; context?: Record<string, string>
```

`interface.Text(text, media_type)` is a read's answer that `_call` sends as it is, as it does `Arrays`.

**The host** (item 2). `Form.tsx` draws a `file` field as the file's name, *Browse…* and *From this computer…*.
*Browse…* opens a dialog over `Browse`, which gains `accepts`, listing the files whose names end in one of them,
and opens in `folder`. *From this computer…* is a hidden file input; a file over 64 MB is refused at the field:
"A file over 64 MB is not sent from this computer. Put it on the workbench's computer and browse to it."
`served.ts` selects a write's `select`. `openViews` opens a `beside` view by `workspace.split` where it is newly
opened and the dock has one area.

**The views** (item 3). The molecule loads a document only where it or its files' names differ from the one
shown; else it sets the background and the selection alone. `picked` is selected as `bridge.js:show` does; a
click on a residue sends `{...context, key}` to `writes.pick`. `theme` takes the page's `--canvas-plot` and
follows a change of theme. `bar` is drawn under the canvas, its gradient outlined at 3:1. `probe()` gains
`picked` and `loads`. The table draws a cell with no `$` as text; with `filter`, a box in its strip keeps the
rows that hold each typed word, and the line reads "n of N rows"; a row with a key is picked by a click or Enter,
sends `{...context, key}`, and a picked row is marked and scrolled into view. The gallery's molecule gains an
annotation, a bar and a pick; its table keys and a filter.

**The logic** (item 4). `gui/web/molecular.py` gains D1's list: on `MolecularModel`, `parent()`, `variant()`,
`inputs()`, `source()`, `record()`, `raw_source()`, `chains()`, `edits(staged)`, `in_place()`,
`readout(tool) -> list[tuple[str, object, str | None]]`, `warnings(tool)`, `unbuilt(tool)`, which for a PQR model
returns "reads its atoms and charges from a PQR file", and `build_held()`; and `Draft`, `draft(model)`,
`prepare_choices(model, draft, typed=)`, `estimate(model, draft)` and `save_prepared(model, draft) -> Path`,
which hold what `estimate` and `save_prepared` of the pane do. `SymmetryGateError.__init__` takes `criterion`
and `numbers` as `GeometryGateError`'s does, and each raise names them:

| Criterion | Numbers | Title; field |
|---|---|---|
| `azimuthal spacing` | `gap_deg`, `error_deg`, `nominal_deg`, `limit_deg`, `n` | *The chains are not evenly spaced round the axis*; `structure.source.chains` |
| `rotation angle` | `angle_deg`, `nominal_deg`, `error_deg`, `limit_deg`, `n` | *The chains do not turn into one another*; `structure.symmetry.point_group` |
| `orientation` | `tilt_deg`, `limit_deg` | *The structure is tilted from the z axis*, *Prepare structure* the remedy; `structure.source.path` |
| `axis displacement` | `displacement_nm`, `tilt_deg`, `offset_nm`, `budget_nm` | *The file's z axis is off the pore's axis*, the axis set to *auto*; `structure.symmetry.axis` |
| `channel` | `atoms` | *The atoms enclose no channel*; `structure.source.chains` |
| `channel coverage` | `planes_open`, `planes`, `limit` | *No channel runs the length of the structure*; `structure.source.chains` |
| `channel convergence` | `iterations`, `turn_rad`, `move_nm` | *The pore's axis could not be found*, a report asked; none |

`checks.CHECKS` gains these seven rows, the remedies as `_say` writes the region's. `label_of` names
`charge.edits.<k>.<leaf>` "<Leaf> of edit <k+1>". The glossary gains `pka`, `titration`, `point-group`,
`cis-and-trans` and `registration-residues`.

**The side** (item 5). `suites/molecular.py:MolecularSide(opened)`, each read inside `keyed_once`:

```text
reads   tools()  pane(item, tool)  states(item)  scene(model, part)  file(model, what, frame=0, by="chain", v="")
        groups(model)  exposed(model)
writes  set(root, item, tool, field=None, value=None, reset=False, action=None, file=None)
        pick(root, model, key=None)
```

It holds by project and model the look (`representation`, `colour`, `frame`, `overlay`, `clip`, `picked`,
`find`), the draft and the staged edits. A view's subject is `{source: "molecular/<read>", item, model, title}`,
the molecule's with `part`: `orientation` for Prepare, `structure` for the others; Protonation, Charge edit and
View also open `views:table` on `groups`, `beside: "right"`; Exposed values opens `views:table` on `exposed`.
`scene` calls `molview.scene` with `structure_url` and `annotation_url` the addresses of `file`,
`api/read/molecular/file?model=…&what=…&v=<stamp>`, and lists each in `files` under itself; `bar` where the
colouring is the charge and a protonation or a PQR stands. `file` returns `structure_text` or the annotation as
`Text`. The colouring opens as the charge where one stands, else the chain.

| Tool | Its form, after the notes and the build |
|---|---|
| Prepare | The file; *Chains*, text, and the table *Chains in the file*, folded, a toggle a row; point group; axis. *Orientation*: `prepare.tilt`, `prepare.azimuth`, *Estimate*, *Flip*, the *cis* end's line. *Membrane*: `prepare.registration`, `prepare.centre`, the leaflets' sentence. *Save prepared structure* beside *Build ensemble* |
| Ensemble | Its three fields; *Frame shown*, a number; *Overlay the frames* |
| Protonation | Its three fields; *Colour by*; *Find a residue*; the folded tables *States left unapplied*, a toggle a row, and the warnings, grouped by message |
| Charge edit | *Residue*, a choice a pick sets; *Edit*; *State* or a number; *Add edit*; the table *Edits*, each with *Remove*; *Save as variant*: its name, *Linked* or *Full copy*, the action held until an edit is staged; *Colour by* |
| View | *Representation*, *Colour by*, *Background*, *Charge colours*, *Cut away the front half*, *Find a residue* |

Each form ends with its `readout` as a table *Built*. The notes are the linked variant's, the PQR model's, a
build's progress, the file's problem, the stage's warnings each with *Dismiss*, and the last refusal as
Continuum's `blocked` writes it. `set` writes a case value through `Project.models`, the look and the draft to
the side, the two settings as `FrameSide.setting` does, and names `molecular:model`, the frame's file topics and
`frame:settings`.

**The fixture** (item 7). `pore.py:build(folder, residues=None) -> Path` cuts chains A to L of the repository's
2WCD file, to `residues` where given, creates a project `pore` with the models `pore`, the file as deposited with
point group C12, and `pore-prepared`, on `prepared_pore`'s file with the *cis* end `wider`, built to its
protonation. `gui_views.serve` takes a project's folder in place of a state; a states file's server may name
`{"project": "pore"}`, built once into the kit's cache.

**The measures and the digest** (items 8, 9). `molecular.states.json`, on the whole pore: each tool; Prepare
blocked by the tilt and after *Estimate*; Protonation with a residue picked and the table filtered; Charge edit
with an edit staged; View cut away; the PQR model of `charged-tube`; the file dialog; one dark; one at 2560. P1 on
*Structure*, `viewsP1` taking `measures.molecule`, a view and its steps, as `grip` gives P2's; the table's first
draw timed. At most 4 feel and 12 change cards, the *before* today's Molecular on
the same project.

### Work items

- [ ] 1. The seam: the interface's additions, `interface.Text`, `suites/molecular.py`'s names, `SIDES` (D3 to D8);
  done when `uv run just web`, `tests/tier1/test_gui_plugins.py` and `tests/tier1/test_gui_scenes.py` pass.
  **Executor:** main
- [ ] 2. The host: the `file` field and its dialog, a write's `select`, a view `beside`, the guide's page and the
  example (D5, D6, D8); done when `tests/tier1/test_gui_frame.py`, `tests/tier1/test_gui_plugins.py` and
  `uv run just docs` pass. **Executor:** main
- [ ] 3. The molecule's pick, selection, bar and theme background, the table's keys and filter, the gallery's reads
  (D3 to D5); done when `tests/tier1/test_gui_views_others.py` passes. **Executor:** main
- [ ] 4. The logic moved, the seven checks' numbers and words, the labels, the glossary (D1, D2, D10 to D12);
  done when `tests/tier1/test_structure_axis.py`, `tests/tier1/test_gui_viewmodels.py` and
  `tests/tier1/test_gui_screens.py` pass. **Executor:** main
- [ ] 5. Molecular's side and front end (D2 to D11); done when `uv run just web` and
  `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
- [ ] 6. Compaction checkpoint. **Executor:** main
- [ ] 7. The fixture, and VER-106's test (D13); done when `tests/tier1/test_gui_molecular.py` passes.
  **Executor:** main
- [ ] 8. The measures over `molecular.states.json`, each fault fixed, K4's walk, REV-241's points checked (D12,
  D13); done when `docs/design/audit/wp8.08.json` holds each mark. **Executor:** main, the walk `np-reviewer`
- [ ] 9. The records, and the digest published; done when the land's push gate passes. **Executor:** main
- [ ] 10. The verdicts collected, a fault of the move fixed, a wish a review item for WP8.16; done when each card
  has its verdict. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_structure_axis.py` | 1 | VER-48 | Each of the seven checks raised, the channel's by atoms of one plane, carries its criterion and numbers, the measured one equal to the record's, and `checks.said` words it: seven assertions | Exact |
| `tests/tier1/test_gui_frame.py` | 1 | VER-102 (m), new | As VER-102 (m) states, on the file's fixture plugin | Exact |
| `tests/tier1/test_gui_views_others.py` | 1 | VER-103 (l), (m), new | As VER-103 (l) and (m) state, on the gallery's reads | Exact |
| `tests/tier1/test_gui_molecular.py`, new | 1 | VER-106, new | As VER-106 states, on `gui_molecular.py:served`, which serves `pore.py`'s project of residues 100 to 130, and `charged-tube` as `gui_physics.py:served` does | Exact: each number shown is the text `Look.text` gives of the library's value |

Each runs as `uv run pytest <its file>`. Item 8's kept scripts, not tests (N1), measure K1 to K3, K11 and P1 as
*Implementation details* says, K4 by the walk and C3 by VER-106; a miss is fixed or put to the author
(RUL-P7.1-8).

### Out of scope

- *Open structure…* taking a PQR, a first structure on an empty model, the new-model action (REV-241, REV-242):
  WP8.17. The view following Prepare's typed values, handles on the axis, the structure's layers (REV-243,
  REV-238, REV-265): WP8.14.
- The wording of the other checks' messages (REV-8.06-1): WP8.16. Study setup's list (REV-262): WP8.10. Mol* beside
  an (r, z) map and *One subunit*: WP8.09. The marks on a graphics card: WP8.15. Today's Molecular pane removed:
  WP8.13.

### Open questions

D9 waits for the author's marks on its choice panel; the plan is finished on that ruling.

### Drafted for the finish

The finishing helper moves these into the specification and removes this section.

- **VER-106.** Molecular in the rebuilt workbench prepares, builds and edits a molecular model through served
  tools, a residue picked by keys alone, and every value it shows is the library's. In a headless Chromium, on the
  fixture project of residues 100 to 130 and on the state `charged-tube`: (a) each loads Molecular with no banner,
  each tool's row selected shows its form and draws its views, with no console error, no page error and no
  request off the origin; on `pore`, (b) *Build ensemble* ends with Prepare's and Ensemble's rows *blocked*, the
  note in the workbench's words with the tilt and its limit as the server's text, the library's message under
  *Details*, its link selecting Prepare's row and focusing the structure file; (c) *Estimate* shows the tilt of
  `orient_pore`'s record, and *Save prepared structure* writes a file into the inputs that the model's file then
  names, the build runs through the queue and both rows end *built*; on `pore-prepared`, (d) *Structure* builds
  its viewer once through Ensemble, Protonation, Charge edit and View, and *Orientation* once; (e) a residue
  found by keys alone and one clicked in the molecule are each drawn selected, and no file is read again; (f) the
  groups' table holds a row per group of `titration_states`, each number its text, a row picked by Enter selects
  its residue, a typed filter leaves the rows that hold it, and the form's net charge is the artefact's;
  (g) a pH typed stands in the file, Protonation's row reads *not built*, and after *Build molecular model*
  *built*; (h) an edit added is staged, *Save as variant* writes a linked variant that holds the edit alone, the
  tree selects it, and its built net charge differs from its parent's by twelve times the edit's change;
  (i) a file given from this computer stands in the inputs with the same bytes, and the model names it; (j) a
  value exposed stands in `exposes:` under its leaf, and in the form and the table under its field's label; on
  `charged-tube`, (k) the four building rows show no state, each with its reason, their values are held, and View
  draws the atoms. Each assertion separate; the skip as VER-105's.
- **VER-102 (m).** A `file` field takes a path chosen in the frame's browser, listing the files of its suffixes
  alone, and a file from this computer, whose bytes the write receives; a write's `select` selects its item; a
  view named `beside` opens in a second area.
- **VER-103 (l), (m).** (l) A residue clicked in the molecule is written with its key; the scene's `picked` is
  drawn selected with no file read again; the bar shows the scene's texts; a `theme` background follows the
  theme. (m) A table's row picked by a click and by Enter is written with its key and drawn picked; the filter
  leaves the rows that hold each typed word.
