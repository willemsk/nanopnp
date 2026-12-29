# WP8.14 — The structure's layers and Molecular's second pass

**Status: delivered, 20 December 2026.** Drafted at `41c4c7c` and finished on 20 December 2026 by Fable 5.2 at high; the review's
fixes by Opus 5.5 at high ([the report](../../code_reviews/wp8.14.md)). Lanes: serial (D14). Inherits the Phase 8 plan's entry, [the audit's ledger](audit-ledger.md)'s lines 4.1-1 to 4.1-7,
4.1-9 and 4.1-10, [WP8.08](wp8.08-molecular.md), [WP8.09](wp8.09-meso.md),
[WP8.21](wp8.21-the-shared-views-second-pass.md), [WP8.22](wp8.22-undo-and-redo.md) and
[WP8.23](wp8.23-the-plugin-interface-opened.md).

**Delivered.** A + on *Molecular models* makes an empty model whose first structure file, however it arrives, takes
C*n* from its chains (RUL-8.14-1, RUL-8.14-5; WB-126). Each molecular model's
*Layers*, at most eight, stand in the project file's `layers` and are drawn alike by Molecular and Meso
(RUL-8.14-4; WB-125). Prepare draws its draft through `placement`; Ensemble has a frame slider and *Frames' RMSD*;
Charge edit finds a residue by typing and foretells the net charge's change; Protonation shows the frame shown and
*Net charge against pH* (PHY-16 step 3's NOTE; criterion 18); the fetch by PDB ID is the library's, the command
line's and, switched on, the workbench's (WB-109); Charge map draws the dielectric, its width the continuum model's
(RUL-8.14-6); the permittivities take typed numbers (RUL-8.14-2). VER-116 (a) to (s) is new and VER-104 (b)
tightened; the ledger's 4.1-1 to 4.1-7, 4.1-9 and 4.1-10 are fixed. [The measures](../../design/audit/wp8.14.json)
meet K1, K2, K3, K11 and the cut mark, and round 3's cards are acted on
([the record](../../design/reviews/2026-12-20-molecular.md)). Open: REV-8.14-1 (an assembly's chains, the
project's re-plan), REV-8.14-2 (the next change of `Form.tsx`) and REV-8.14-3 (the layer list's space, the
author's).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.14 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** A plus on Molecular models makes an empty model, so a new project can take its first structure:
browse for it, drop it on the empty view, or fetch it by PDB ID once you switch that on in Settings. Compressed
structure files draw, and the trajectory has a file picker. Each model keeps one list of layers, saved in your
project as you chose, drawn alike in Molecular and Meso: each layer is a part of the
structure in a style, a colour and an opacity. Prepare shows the pore turning as you type. Ensemble gets a frame
slider and a plot of each frame's distance from the first. Charge edit finds a residue as you type and says how
the net charge will change. Protonation shows every frame and a curve of the net charge against pH. Charge map can
draw the dielectric, whose transition width the continuum model now holds, as you chose, and permittivities take
typed numbers again.

**Cost.** About 4 sessions, 17 to 29 agent hours and about 6 times you act: this plan's merge, the digest's marks
and the package's merge. Nothing new is installed.

**What could go wrong.** The package is large; review may find more. A new model's point group is a guess
from the file's chains; a wrong guess stops the build with a message. A fetch downloads the entry as deposited,
which for some pores holds only a part of the ring. A large trajectory is copied into the project. An earlier release cannot read a project this one saved.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge; your four choices are in.

## Execution brief

**Scope.** The entry; ledger lines 4.1-1 to 4.1-7, 4.1-9 and 4.1-10; criterion 18's mark for this package; the
phase's decision 11 (the fetch's command name); REV-240's variation view, REV-243, REV-265, REV-274's points 1 and
3; and the author's two additions: a + on *Molecular models* that gives an empty project its first structure (D5;
REV-242's first point, from WP8.17) and the solid permittivities' table, which refuses a typed number (D12).
**Depends on** nothing unmerged. **Pointers:** FR-32, FR-37, FR-38, FR-43; PHY-16 step 3 and its NOTE on the
averaged net charge; PHY-20; IF-02, IF-04; QR-12, QR-13, QR-16; CON-07, CON-09; ADR-004's NOTEs on the front end
rebuilt and on the desktop wrapper; §5.3.5; WB-37, WB-49, WB-52, WB-75, WB-107, WB-109, WB-110; AV3; RUL-P8.3-4,
RUL-P8.4-9, RUL-P8.4-10, RUL-P8.4-15, RUL-8.20-2, RUL-8.23-2. **Amended with the plan:** VER-116, new, and Appendix
A; WB-125 and WB-126, with WB-49's and WB-110's pointers; the phase plan's WP8.14 and WP8.17 entries and its
decision 11; REV-242; [the ruling record](../../../specification/history/wp8.14-the-structures-layers-and-moleculars-second-pass.md)
(RUL-8.14-1 to RUL-8.14-6). **Amended with their items:** §5.3.5's project NOTE (items 4 to 6) and its NOTE on a
project's settings (item 18), §5.3.1's owners (item 19), VER-104 (b) (item 14), and the design document's row of each tool an item changes.

### Decisions

Fourteen rows: the entry lists eleven capabilities and the author added two, and each needs its own choice; the
plan is over its word caps by that count, as ruled (D1).

| Decision | Choice | Why/source |
|---|---|---|
| D1. Size | One package, as the phase plan enters it, with the author's two additions. The plan holds fourteen decisions and exceeds its word caps by their count; no check is left out to meet them | RUL-P8.4-2; ruled by the author (RUL-8.14-3) |
| D2. The layer list | One ordered list of at most eight layers for each molecular model, kept in the project file's `layers`, new, by `ProjectModels.layers` and `set_layers`: a change of it is an edit the history undoes, a rename carries it, a deletion drops it and an export holds it. Molecular's *Structure* and *Orientation* and Meso's *Structure* all draw it. A layer has *Draws* (everything, one chain, the charged residues, the tool's residues, or residues named as `GLU 57, 60-64`), *Style* (cartoon, backbone, putty, ball and stick, spheres or surface), *Colour* (as the tool colours, chain, residue charge, changed residues, variation, or one colour) and *Opacity* (0.1 to 1). The list opens as one layer, everything as the cartoon the tool colours, which is what is drawn today. A section *Layers*, a row a layer with *Add layer*, *Remove* and *Reset layers*, replaces *Representation* in Molecular's View and *Structure* in each Meso tool's form. Meso's list is the one of the molecular model `MesoModel.molecular()` names, a PQR model's too; where it names none, the walk to the charge is refused, no atoms are drawn, and *Layers* is held as *Structure* is today | WB-49, WB-125; REV-265; AV3; `built_with` is the file's precedent (Grounding); ruled by the author (RUL-8.14-4) |
| D3. How a layer is drawn | Each layer is one MolViewSpec `component` of the structure with its `representation`, its colour and an `opacity`; a set of residues is a list of residue selectors. The molecule's view keeps each file it has read by its address while a scene names it, so a changed list reads no structure again, and the camera stays. A layer of the tool's residues redraws the molecule at each pick; the opening list holds none, so a pick stays a selection that reads no file. *Variation* colours each residue by `AlignedEnsemble.residue_rmsf_nm`, new: the root mean square distance of the residue's non-hydrogen atoms from their mean places over the aligned frames, on viridis from 0 to the largest, the bar's ends the server's text; it is held where the ensemble holds one frame | AV3 places the variation in the library (QR-13); the bundle's schema and `view.ts:load` (Grounding); decided by the plan |
| D4. Prepare's view follows its draft | While the draft holds a typed value, *Orientation* draws the file the preparation reads under a `transform` of the draft's rotation and shift, with the axis and the leaflets where a save would put them; a blank tilt takes the estimate. `structure/orient.py` is split into `read_pore`, the atoms read once for a file and its chains, `placement`, the axis, rotation, shift and record with no file written, and `orient_pore`, which calls both and writes as today. A draft the preparation refuses shows that message in place of the molecule. An untyped draft draws the built ensemble, as today | REV-243; §8.2.39 AO2; QR-13; decided by the plan |
| D5. A new molecular model | *Molecular models* gains the +, which asks a name and makes an empty model that opens on Prepare structure with an empty molecule. Its first structure file, whether browsed, sent, dropped or fetched, is written with its point group in one write, `ProjectModels.set_values`, new: C*n*, *n* the count of the file's protein chains, which the user then corrects with the chains. A model with neither a structure nor a PQR file is not held as a PQR model is: its file field, its upload, the drop and the fetch are free, and every other value and draft of its tools is held with *Name a structure file first.* until it has one. A new model that reads a PQR file stays WP8.17's | WB-126, amending WB-110; REV-242's first point; ruled by the author (RUL-8.14-1, RUL-8.14-5) |
| D6. Files | A `.pdb.gz`, `.ent.gz`, `.cif.gz` or `.mmcif.gz` is read and drawn, and any other `.gz` is refused at the write by `read.structure_format`. *Trajectory* is a `file` field over `read.TRAJECTORY_FORMATS`' suffixes: *Browse…* or *From this computer…*, copied into the project's inputs as the structure is. An empty molecule is a drop zone: a file dropped on it is sent as the structure file, with the share sent, and the form's two buttons stay the keyboard's way | Ledger 4.1-5 to 4.1-7; IF-04; RUL-P8.4-15; RUL-8.23-2; QR-16; decided by the plan |
| D7. The fetch | `structure/fetch.py:fetch_structure(pdb_id, directory, *, form="cif")` downloads the deposited entry, `<ID>.cif.gz` or `<ID>.pdb.gz`, from `$NANOPNP_STRUCTURE_SERVER`, by default `https://files.rcsb.org/download`, with the standard library, a 30 s limit and no new dependency, and writes it whole or not at all as `<id>.cif.gz`. An ID is four characters, a digit then three letters or digits. `ProjectInputs.fetch` puts it in `inputs/`; `nanopnp project fetch PROJECT PDB_ID [--format {cif,pdb}]` prints its path and SHA-256. Settings gains *Network* with *Fetch structures by PDB ID*, the user's, off; once on, Prepare's form holds *PDB ID* and *Fetch*, and the server's download becomes the model's structure. An unknown entry and an unreachable server are each said in plain words. A biological assembly is not fetched (REV-8.14-1) | WB-109; RUL-P8.4-10; ADR-004's NOTE; the phase's decision 11; decided by the plan |
| D8. Ensemble's frames | *Frame shown* is a slider from 1 to the frames' count, and the form names the frame's index in the file and its time where the file records one. A plot *Frames' RMSD* stands beside *Structure*: the RMSD the structure's stage recorded of each frame from the first after superposition, against the frame, a rule at the frame shown; a point clicked shows its frame. No playback | Ledger 4.1-2; QR-13; decided by the plan |
| D9. Charge edit | *Residue* is found by typing: a `choice` with `search`, new, is drawn as a box that filters its choices. `charge/edits.py:net_charge_change(table, edits)`, new, gives each frame's change of the net charge: a charge edit its value times its copies; a state edit, on each copy, the target state's charge less the charge of the state the frame holds, read from its atoms as `_check_pins` reads it; a radius edit none. The form says, for the edit in hand and beside each listed edit, the copies, the change and the net charge before and after; unbuilt, it says to build the protonation | Ledger 4.1-3; FR-38; QR-13; decided by the plan |
| D10. Protonation's frames and the curve | *Titratable groups* shows the frame shown, read through `gui/charge.py:ProtonationView.frame`, so a table with no PROPKA group lists a row a residue, with each group's pKa there and its lowest and highest over the frames; *Built* gains the chains' differences and the record's source and variant. `charge/titration.py:averaged_net_charge(table, ph, *, rounded=False)`, new, is PHY-16 step 3's NOTE. A plot *Net charge against pH*, from pH 0 to 14 in steps of 0.1: each frame's curve, their mean, lowest and highest, a rule at the case's pH with each frame's net charge marked there, and a marker for each group the curve titrates at its mean pKa. A marker clicked picks its residue, and the form's *Picked residue* links to Charge edit with that residue set. A model with no titration, or one that reads a PQR, says the charge does not vary | RUL-P8.4-9; PHY-16 step 3's NOTE; FR-43; criterion 18; ledger 4.1-4; REV-274's point 1; decided by the plan |
| D11. The dielectric on the mesh | `charge.dielectric_transition_nm` becomes the continuum model's, beside `charge.exclusion_offset_nm`: a case imported into a project puts it there, a study that sets it holds an override, and Charge map's form gains *Dielectric transition width*. Charge map's *Layer* gains *Dielectric on the mesh*: each element's mean of the solid fraction, by `ChargeRequest(quantity="chi")`, written beside the charge's file as `chi.elements.npz` and drawn on viridis from 0 to 1. The form lists the dielectric's source and each material's mean from the charge's `eps_r` record. Where the record holds no solid fraction, as at a width of 0, the layer is held, and says each material takes its constant | REV-274's point 3; PHY-20; §5.3.1's overrides; ruled by the author (RUL-8.14-6) |
| D12. Faults and wording | A read writes no state: `pane` holds no tool, and Molecular takes the `shown` write as Meso does. The solid permittivities read a typed number: `PhysicsSide._material` reads the box's text by `number_typed`. *Cut away the front half* becomes the strip's switch *Cut*; the representation is the layer list's. *Value* for *Figure*, `×` for `times`, *Expected charge, e* for *State expects, e*; a PQR model's reason is said once, in its note | Ledger 4.1-9, 4.1-10; WB-52; the permittivities ruled into the package by the author (RUL-8.14-2); decided by the plan |
| D13. Verification, the fixture, the digest | VER-116, new: the library's numbers (a) to (g), the workbench's side (h) to (p) and the browser (q) to (s); VER-104 (b) tightened. `pore.py` gains `pore-frames`, three models of the prepared file, the second and third displaced by a seeded amount, built to its protonation. One digest of the new screens | Criterion 18; RUL-P8.3-5; WP8.08's D13; decided by the plan |
| D14. Lanes | Serial | The author's answer at the plan's start (RUL-p722-1); ruled by the author |

### Grounding

Facts at `41c4c7c`; D2's project file read again at `59078b0`, after the author's ruling.

**D2, D3.**

- `gui/web/molview.py:scene` writes, for each frame, one `component` (the selector `all`, or one chain) with one
  `representation`, whose children are the colours and the cut. `REPRESENTATIONS` holds four types and
  `COLOURINGS` three. `annotation(model, colour, positive=)` returns one row a residue for `color_from_uri`.
- `suites/molecular.py:MolecularSide.looks` holds `representation` and `colour` by project and model;
  `_Form._view` draws both, and `_Form.colour` also stands in Protonation's and Charge edit's forms.
  `suites/meso.py:_Held.representation` is held by continuum model, `gui/web/meso.py:representation` resolves it
  and `colouring(model, look)` colours by the tool; `MesoModel.molecular()` names the molecular model, a PQR
  model too (the `charged-tube` state's continuum model names its PQR model), and None for a pore or mesh of the
  continuum model's own or a project with no molecular model, where `charge_case` refuses and no atoms are drawn.
- `MolecularSide.picked` gives the residues drawn selected, every chain's copy in Charge edit;
  `gui/web/meso.py:group(model, tool, key)` gives a picked residue's copies and `MesoModel.moved()` the residues
  the held edit of the outline moves.
- The bundled Mol* 5.13.1 (`web/vendor/molstar/molstar.js`) reads the representation types `cartoon`, `backbone`,
  `ball_and_stick`, `line`, `spacefill`, `carbohydrate`, `surface` and `putty`, and the nodes `opacity` and
  `transform` (`rotation`, `translation`, `matrix`). MolViewSpec's `component` takes a static selector, one
  expression or a list of them, each of `auth_asym_id`, `auth_seq_id` and `pdbx_PDB_ins_code` (Context7,
  `/molstar/mol-view-spec`, `selectors.md`).
- `web/plugins/views/molecule/view.ts:show` loads where the document, its files' names or the framing changed, and
  keeps the camera while the framing is unchanged; `load` fetches every file of the scene at each load.
  `test_ver106_e_…_with_no_file_read` holds a pick to no load.
- `structure/ensemble.py:AlignedEnsemble` holds `positions_nm` as `(frames, atoms, 3)` float32 with `element`,
  `resname`, `resid`, `icode` and `chain`, and no measure of variation. `forms.TableRow.fields` puts fields in a
  row; `FormField` has the kinds `slider` and `colour`. `gui/geometry.py:lookup_table` defaults to viridis.
- `io/project.py:ProjectFile` forbids a key it does not declare and holds `built_with`, a value a continuum
  model, which `ProjectModels.set_built_with` writes, `rename` carries and `delete` drops. `write_project` writes
  every key, an empty one too, so an earlier release refuses a file this one wrote.
- `history.py:History.snapshot` reads every key of the project file, and `step_of` keeps a change of a key
  outside `WINDOW_KEYS` (`open`, `current`, `workspace`, `settings`) as a step. `transfer.py:_write_export`
  copies the project file whole, and `follow.Follow` stamps it.

**D4.**

- `structure/orient.py:orient_pore` reads the file, finds the axis and writes the file and its record in one
  function: `moved = (x − centroid) @ _onto_z(axis).T + target`, in Å. `gui/web/molecular.py:estimate` calls it
  into a temporary folder. `prepared_pore` names its file by a digest that covers `orient.py`'s bytes, so a save
  after this package writes a new file beside the old.
- `gui/web/molecular.py:draft` holds `tilt`, `azimuth`, `cis_end`, `registration`, `centre` and `typed`.
  `MolecularSide.scene` with `part="orientation"` reads `molview.structure_text`, the built ensemble, else the
  source, and never the draft. `MolecularModel.raw_source` is the file a preparation reads.
- WP8.08's measure on the deposited 2WCD: `protein_chains` 1.1 s, `orient_pore` on chains A to L 1.5 s.

**D5.**

- `suites/__init__.py:OWN` gives the kind `molecular` no `add`, and `frame.py:FrameSide.new_model` makes only a
  kind whose `add` is `app:new-model`. `Rail.tsx:addOf` draws a + for a kind with an `add`;
  `Dialogs.tsx:ModelDialog` asks the name and writes `new-model`.
- Measured on a project made by `Project.create`: `models.new("molecular", "pore")` writes a file of `schema`,
  `name` and `exposes` (pH); `set_value` of `structure.source.path` alone is refused, *structure.symmetry: Field
  required*, and of `structure.symmetry.point_group` alone, *structure.source: Field required*. The model loads,
  with `has_structure()` false and `pqr()` None.
- `_Form.held` and `MolecularSide._unlinked` give `PQR_HELD` to every model without a structure, so the empty
  model's file field is held and its write refused. Every other Prepare write (`_chain`, `prepare.*`, a tool's field)
  passes `_unlinked`, then reaches `set_value` or the draft, and `NO_STRUCTURE` is *Name a structure file first.*
  `ProjectModels._checked_write` checks a whole body once.
- `io/case.py:Symmetry.point_group` is `C<n>` with n ≥ 1; `orient.protein_chains(source)` lists the chains.
  `structure/read.py` refuses a build whose selected chains do not number the point group's n, naming both
  case paths; the deposited 2WCD holds 24 protein chains, two rings of twelve.

**D6.**

- `gui/web/molecular.py:STRUCTURE_SUFFIXES` ends with `.gz`, so `_take` admits any; `molview.structure_text`
  returns no text for a source with `.gz`. `structure/read.py:structure_format` strips one `.gz` and refuses
  another suffix; `load_universe` reads `tests/data/structures/2wcd.cif.gz`.
- `_Form.field` makes `structure.source.path` alone a `file`; `_take` refuses any other field.
  `read.TRAJECTORY_FORMATS` holds `.dcd`, `.xtc`, `.trr`, `.nc` and `.ncdf`. `ProjectInputs.add` copies a file
  into `inputs/` and refuses another file of its name. An `interface.Upload`'s bytes are on the workbench's disk once its write is called.
- `scenes.molecule(empty=)` gives the sentence the view shows with no canvas, and `MoleculeScene.writes` holds
  `pick` and `switch`. `platform/server.ts:upload` sends a file as a part of a write with `Sending`.

**D7.**

- No module outside `gui/` opens a network address, and `gui/` opens the loopback alone. `core/paths.py`
  declares the store's, the configuration's and the reference data's `NANOPNP_` variables.
- Measured on 20 December 2026: `https://files.rcsb.org/download/1CRN.cif.gz`, `1crn.pdb.gz` and
  `1CRN-assembly1.cif.gz` answer 200 as `application/gzip`, and `0XXX.cif.gz` 404.
- Measured on 1UUN: `protein_chains` reads the deposited `.cif.gz` as chains A and B, and the assembly's as A, B,
  A-2 to B-4; `orient_pore` of the assembly writes a PDB whose chains read A, B and X, the copies lost
  (REV-8.14-1).
- `cli/workbench.py:_register_project` holds `project`'s actions, each a handler that opens the project and
  prints by `_emit`. `gui/web/settings.py:SECTIONS` holds five sections, `register(Setting(…))` declares one,
  and `frame.py` serves each setting's section title from `SECTIONS`.

**D8.**

- `structure/stage.py` records `superposition.rmsd_nm`, one a frame, each frame's C-alpha fit to the earliest,
  and `frames` with `indices`, `times_ns` and `available`. `_Form._ensemble` draws `look.frame` as a number box.
- `scenes.plot(chart, look=, topics=, picks=, pick=, context=)` sends a clicked point's key to a write;
  `chart.Chart` takes `rules`, and a `Series` `errors` and `joined`.

**D9.**

- `_Form._edit` draws `edit.residue` as a `choice` of `residue_choices()`, which `Form.tsx` draws as a `Select`.
- `charge/edits.py:_targets` gives an edit's copy on each chain, and `apply_edits` adds a charge edit's value on
  each. `charge/protonation.py:_check_pins` reads a residue's state from its atoms: `_tautomer(atoms) == "HSP"`
  for a histidine, `ACID_PATCHES[parent][0] in atoms` for a neutral acid. No function gives the change beforehand.
- A variant's protonation artefact keeps its unedited table as the payload `parent`.

**D10.**

- `molview.titration_states` reads frame 0 of `ProtonationTable`; `group_pka` is `(frames, groups)`, NaN where a
  frame has none, `unapplied` and `expected_charge_e` are `(frames, residues)`, and `q_net_e()` gives each frame's
  net charge. The header holds `ph`, `titration` and, on an edited table, `edits`, each with its `kind`.
- `charge/protonation.py:ACID_GROUPS` and `BASE_GROUPS` type the groups; `_group_state` gives an acid −1 at
  `ph >= pka` and a base +1 at `ph < pka`, the rounding the NOTE names.
- `gui/charge.py:ProtonationView.build(table, summary)` gives `frame(index)`, a row a PROPKA group or, with none,
  a row a residue, `chain_differences` and `settings`, the record's source, force field, pH, titration and
  variant as lines; nothing in the rebuilt workbench calls it.
- `Action.command` runs a command of the workbench with `args`; `app:show-tool` takes `{item, tool}`.

**D11.**

- `gui/render.py:ChargeRequest.quantity` is `charge` or `chi`, and `render_charge_elements` writes either to
  `CHARGE_ELEMENTS_FILENAME`. `gui/web/meso.py:start_render` asks for the charge alone and keeps one drawing a
  run record in `_RENDERS`; `MesoModel.elements` reads that one file. `gui/charge.py:_dielectric` words the
  summary's `eps_r` record, which is absent where the dielectric is the material split.
- `charge.dielectric_transition_nm` is the study's (§5.3.1's owners; `io/models.py:OWNERS` has no row), a model
  file refuses it, and `charge_case` layers the build layer, the molecular and the continuum model: Meso's record
  never holds a solid fraction. A study may set a model's key, which §5.3.1 reads as an override
  (`io/models.py:study_layer`, `differences`). `test_meso_charge.py:charged` writes no `charge:` block; `test_deployed.py:charged_run`
  writes `DELTA_AND_SHELL`, whose record holds `eps_r`.

**D12.**

- `MolecularSide.pane` and `set` both call `_set_look(model, tool=…)`. Meso registers `shown: "meso/shown"`,
  which `served.ts` writes for each item and tool the pane shows.
- `Form.tsx`'s number box commits its text, and `served.ts` writes it as `value`. `served.py:typed` reads a text
  by `number_typed`; `PhysicsSide._material` takes the value as it comes and refuses any that is no `int` or
  `float`, so every typed permittivity is refused. `test_ver104_b_…` types `-2` and passes on any refusal.
- `_Form.built` heads its column *Figure*, `_edit` gives a radius scale the unit `times`, and `GROUP_COLUMNS`
  holds *State expects, e*. A PQR model says its reason in the note `pqr`, in `PQR_HELD` under each field, in
  `PQR_BUILT` and in `PQR_GROUPS`. `look.clip` is a toggle of View's form, and
  `scenes.molecule(switches=, switch=)` draws a toggle at the strip's end.

**D13.**

- `tests/gui/gui_molecular.py:served(…, "pore")` serves a copy of the project `.claude/scripts/gui/pore.py`
  builds of residues 100 to 130: `pore`, `pore-prepared` and the continuum model `pore`, each of one frame.
  `gui_server.Servers._start` copies a project for `solved` and `pore` alone; `states.boot("empty")` opens no
  project. `tests/conftest.py:DEPOSITED_2WCD` is `2wcd.pdb.gz`, and `fragment_2wcd(first, last, chain=, frames=)`
  builds an `AlignedEnsemble`, and
  `tests/tier1/structure/test_meso.py:_table` a `ProtonationTable` by hand.
- WP8.08's measure on residues 100 to 130: both stages build in 2.6 s, 180 titratable groups, −24 e.
- `docs/project/modularity-layering.yaml`, which `test_layering.py` reads, holds `structure → core`,
  `api → structure`, `gui → charge` and `gui → io`: the new modules add no row. No name joins `nanopnp.PUBLIC`.

### Implementation details

Constants: 8 layers at most; opacity 0.1 to 1 by 0.05; the fetch's limit 30 s; pH 0 to 14 in steps of
0.1.

**Item 1.** `structure/orient.py`: `PoreAtoms`, a frozen dataclass of the kept protein's positions in Å, its
C-alpha positions and residue numbers, its heavy atoms' positions and the chain key, with the MDAnalysis group;
`read_pore(source, chains="all") -> PoreAtoms` is `orient_pore`'s reading and chain check;
`placement(atoms, *, cis_end, registration_residues=None, centroid_z_nm=0.0, axis=None) -> Placement` is its
estimate, sign, centroid and warning, returning `rotation` (3 × 3), `shift_A` (`target − rotation @ centroid`) and
the `PreparationRecord` less its `source`. `orient_pore` calls both, moves the atoms by `x @ rotation.T + shift_A`
and writes as today. `molecular.py:estimate` calls `placement`.

**Item 2.** `AlignedEnsemble.residue_rmsf_nm()` returns the residues as `(chain, resid, icode)` in file order and,
for each, `sqrt(mean over its non-hydrogen atoms and the frames of |x − mean over the frames|²)`, in float64;
hydrogens are `cavity.HYDROGENS`.

**Item 3.** `charge/titration.py:averaged_net_charge(table, ph, *, rounded=False) -> np.ndarray` of shape
`(frames, len(ph))`, by the NOTE: the groups left out are those of a residue the header's `edits` name with kind
`state` or `charge`, of a residue `unapplied` in the frame, and of a NaN pKa; the case's pH is the header's `ph`;
`rounded` replaces each fraction by `_group_state`'s whole charge; a table with no group, or no `ph`, returns
`q_net_e()` at every pH. `titrated_groups(table) -> list[tuple[int, float, float, float]]` gives each included
group's index and its mean, lowest and highest pKa over the frames. `charge/edits.py:net_charge_change(table,
edits) -> np.ndarray`, one value a frame, for `ResolvedEdit`s over `_targets`: `charge` adds `value × copies`;
`state` adds, for each copy and frame, `target − held`, where an acid's charged state is −1 and a histidine's +1,
neutral 0, and `held` is read as `_check_pins` reads it; `radius` adds 0.

**Item 4.** `core/paths.py`: `STRUCTURE_SERVER_VARIABLE = "NANOPNP_STRUCTURE_SERVER"` and `structure_server()`,
which `nanopnp --env` lists. `structure/fetch.py`: `FetchError(NanopnpError)`;
`fetch_structure(pdb_id, directory, *, form="cif") -> Path` checks the ID against `[0-9][A-Za-z0-9]{3}`, requests
`<server>/<ID in upper case>.<form>.gz` by `urllib.request.urlopen` with `timeout=30`, writes it to
`.<name>.<pid>.partial`, checks the gzip opens, and replaces `<id in lower case>.<form>.gz`; a file there with the
same bytes is returned, and other bytes are refused as `ProjectInputs.add` refuses them. Messages:
*The databank holds no entry 0XXX.*; *The databank did not answer: <reason>. Check the connection, or add the
file by hand.* (VER-88 refuses *could*); *A PDB ID is four characters, a digit then three letters or digits, such as 2WCD.*
`ProjectInputs.fetch(pdb_id, *, form="cif")` fetches into `inputs/`. `nanopnp project fetch PROJECT PDB_ID
[--format {cif,pdb}]` prints `fetched <ID> as <path>, SHA-256 <hash>`, and with `--json` the three values.

**Item 5.** `ProjectModels.set_values(kind, name, values: Mapping[str, FieldValue])` applies `set_value`'s checks
to each path, puts or deletes each, and calls `_checked_write` once.

**Item 6.** `io/project.py`: `Layer(_Strict)` with `draws` (`all`, `chain`, `charged`, `tool`, `named`), `of` (the
chain, or the residues named; at most 256 characters), `style` (`cartoon`, `backbone`, `putty`, `ball_and_stick`,
`spacefill`, `surface`), `colour` (`tool`, `chain`, `charge`, `changed`, `variation`, `one`), `tint` (`#rrggbb`,
default `#b9bcc2`) and `opacity` (0.1 to 1, default 1); `ProjectFile.layers: dict[str, list[Layer]]`, each list of
1 to 8. `ProjectModels.layers(name)` returns the model's list, or `[Layer()]`; `set_layers(name, layers | None)`
refuses an unknown molecular model and writes the file; `rename` and `delete` treat the key as they treat
`built_with`'s.

**Item 8.** `OWN`'s molecular kind takes `add="app:new-model"`, and `new_model`'s refusal names the kinds it
makes. `_Form.held` and `_unlinked` give `PQR_HELD` only where `model.pqr()` is a file; on a model with neither, `held`
returns `NO_STRUCTURE` for every field but `SOURCE`, and `_unlinked(model, tool, *, source=False)` refuses with it
every write but `SOURCE`'s, the upload, the drop and the fetch, which pass `source=True`. `MolecularSide._source`: a model with no structure writes `set_values({SOURCE: path,
"structure.symmetry.point_group": f"C{n}"})`, `n = len(protein_chains(copied))`, refusing a file with no protein
chain; another model writes the path alone. `STRUCTURE_SUFFIXES` becomes the four suffixes and their `.gz`;
`structure_text` reads a `.gz` source through `gzip`. `_Form.field` makes `structure.ensemble.trajectory` a `file`
with `accepts=list(TRAJECTORY_FORMATS)`; `_take` and `_write` copy it into the inputs. `scenes.molecule` gains
`drop: {write, context, accepts}`, which Molecular gives an empty molecule (`molecular/set`, `{root, item, tool:
"molecular:prepare", field: SOURCE}`); `view.ts` shows the empty sentence in a dashed zone, sends a dropped file by
`server.upload` with the share sent, and says a refusal in the view. `EMPTY_MOLECULE` becomes *No structure yet:
drop a file here, or choose it in Prepare structure.*

**Item 9.** `pore.py:build` adds `pore-frames`: the prepared file's atoms as three `MODEL` records, each chain of
the second and third moved whole away from the axis by the size of `numpy.random.default_rng(814)`'s normal draw of
0.02 nm, point group C12, built to its protonation.

> **Outcome — each chain moves whole.** A draw for each atom bent bonds, and PDB2PQR rebuilt 9 heavy atoms of the
> 31-residue cut, which the protonation refuses; a draw for each residue pushed a valine against its neighbour and
> PDB2PQR turned it (2 atoms). A draw for each chain keeps every residue's geometry, and the frames still differ
> after the C-alpha superposition: `residue_rmsf_nm` 0.0085 to 0.036 nm on the cut. The fixture builds in 18 s. The two states files gain the states items 21 and 23 draw. `tests/gui/gui_server.py` gains
`EMPTY_PROJECT = "empty-project"`, which `Servers._start` serves as it serves the pore: a project `Project.create`
makes under the worker's temporary folder, given to the command line.

**Items 10, 11.** `gui/web/layers.py`, new: `components(layers, *, backbone, sets, colours, cut) -> list[dict]`
writes one `component` a layer: the selector `all`, `{auth_asym_id}` or a list of `{auth_asym_id, auth_seq_id,
pdbx_PDB_ins_code}`; `representation` of the layer's style, a cartoon drawn as `spacefill` where no backbone is;
under it the neutral `color` and `color_from_uri` of the layer's colouring, or one `color` of `tint`; `opacity`
below 1; and the cut. A layer whose set is empty writes none. `named(text, residues)` reads `GLU 57`, `57`,
`60-64` and `A:57`, comma-separated, and refuses a part that matches no residue. `section(layers, held)` builds
the form's table: a row a layer with the fields `layers.<k>.draws`, `.of` (*Residues or chain*), `.style`,
`.colour`, `.tint` (*One colour*) and `.opacity`, and the action `remove-layer:<k>`; the section's actions are
`add-layer` and `reset-layers`. `molview.scene` takes `components` in place of
`representation`; `annotation` takes `variation`, viridis over `residue_rmsf_nm` from 0 to its largest, with the
bar's ends as `Look.text` writes them. Molecular and Meso each give `sets`, the residues' keys of each layer (charged: a residue charge of 0.5 e or more
in size in the frame shown), and their `tool` colouring, write through `set_layers`, and name the topic `molecular:layers`, which both suites' scenes list; Meso's section
is held with *Structure*'s words where `molecular()` is None. `view.ts` keeps a map
of address to blob while a scene names the address, and fetches only an address it lacks.

**Item 12.** `MolecularSide.scene`, part `orientation`, with `draft(model).typed`: the document's `download` is
`raw_source()`'s text, read through `gzip` where needed, its `structure` holds `transform` with `rotation` as
`placement`'s matrix in column-major order and `translation` as `shift_A`; the axis and the leaflets are drawn from
the placed C-alphas' extent, `molview.scene` gaining `transform=` and `extent_a=`; `framing` is the source's stamp. `read_pore` is cached by file, time and chains.

**Item 14.** `MolecularSide.pane` and `set` drop `_set_look(model, tool=…)`; `shown(context, root, item, tool)`,
new, holds the tool as Meso's does and names `TOPIC` where it changed, and `index.ts` registers
`shown: "molecular/shown"`. `PhysicsSide._material` passes a text through `number_typed(value, path)` first. The
scene gives `switches=[{id: "cut", label: "Cut", on}]` and `switch="molecular/switch"`, a new write that sets
`look.clip`; View's form drops the toggle. *Figure* becomes *Value* in `_Form.built`, `times` becomes `×`, and
*State expects, e* becomes *Expected charge, e*. `PQR_HELD` becomes *Set by the PQR file.* and `PQR_BUILT`
*Nothing to build.*; the note `pqr` keeps its sentence.

> **Outcome — the reason said once, and `shown` takes the entry.** `PQR_GROUPS` repeated the note's reason too and
> becomes *No titratable groups.* Molecular's `shown` and Meso's take `entry`, which `served.ts` sends where a queue's
> line showed the tool and which Meso's refused as a value it could not take. VER-104 (b) waits for the page to be
> quiet before typing `-2`: typed sooner, the refusal vanished in seven runs of eight (REV-8.14-2).

**Items 15 to 17.** Molecular's `index.ts` adds `{kind: "views:plot", read: "rmsd", title: "Frames' RMSD", beside:
"down"}` to Ensemble and `{read: "titration", title: "Net charge against pH", beside: "down"}` to Protonation.
*Frames' RMSD* picks by the write `frame`, new, whose `key` is the frame's number; the curve's markers by `pick`.
`FormField.search: bool` (`forms.py`, `workbench-api.d.ts`) draws a `choice` as React Aria's `ComboBox` in
`Form.tsx`. `net_charge_change` reads the artefact's `parent` table where it holds one, else its table; the form makes
each entry a `ResolvedEdit` from `ChargeEdit.model_validate(entry)`'s `residue_parts`, `kind` and `value`. `groups`
reads `ProtonationView.build(table, summary).frame(look["frame"])`. The link *Edit in Charge edit* is an `Action`
with `command="app:show-tool"`; `shown` with Charge edit takes the picked residue as the edit's.

> **Outcome — one frame holds a number box, and each edit counts after the ones before it.** A slider needs two
> ends, so an ensemble of one frame keeps *Frame shown* a held number box. The form gives the frame's time only where
> the model names a trajectory: MDAnalysis reads a file of models 1 ps apart, which no file records. Charge edit
> counts each listed edit's net charge after the edits listed before it, and the edit in hand after them all, through
> `molview.net_changes`; `ChargeEdit.model_validate` refuses an edit in hand that is not whole, which then says
> nothing. The kit's `residue` steps type into the box.

> **Outcome — Protonation's curve and frames.** `molview.titration_states(model, frame)` reads its rows through
> `ProtonationView.frame` and gives each group's lowest and highest pKa over the frames; `group_keys` gives the
> markers' residues. *Built* words the charges' source from the record and whether PROPKA titrated a group, because
> `test_if09_…` refuses a case value written in `gui/`. Protonation's curve shares the molecule's column, so
> VER-106 (e) waits for it and opens a page 1,200 px tall: at 720 px the molecule's 8 deep points missed its atoms in
> about one run in three. The kit's `view_ids` escapes a title as `encodeURIComponent` does, which leaves `'` as it is.

**Item 18.** `SECTIONS["network"] = "Network"`; the setting `fetch_structures`, a boolean, the user's, default off.
Prepare's form holds `fetch.id`, a text the side holds as it holds `look.find`, and the action `fetch`, only where
it is on; `fetch` calls `project.inputs.fetch` and then `_source`, and is refused where the setting is off.

> **Outcome — the fetch is a section of Prepare's form.** *Fetch by PDB ID* stands under the file's field and is
> held as that field is, so an empty model takes it. *Fetch* is held until an ID is typed, and a download whose file
> holds no protein chain is removed from `inputs/` unless it was there before.

**Item 19.** `io/models.py:OWNERS` gains `"charge.dielectric_transition_nm": "continuum"`, and §5.3.1's owners
sentence moves it to the continuum model. `fields.FIELDS` gains it as `Field("Dielectric transition width", "number",
unit="nm")`, leaving `NAMED`, and Charge map's `layer()` section holds it. `render_charge_elements` writes `chi.elements.npz` for `chi`;
`start_render(model, quantity)` and `_RENDERS` are keyed by record and quantity; `MesoModel.elements(quantity="charge")`.

> **Outcome — the dielectric's layer.** `render.ELEMENTS_FILENAMES` names each quantity's file, and
> `MesoModel.solid_fraction()` reads the charge's `eps_r` record; `start_render(model, "chi")` starts nothing where it
> holds none, and the layer's choice is held with `plane.NO_SOLID_FRACTION`, which a write of the layer also refuses
> with. `meso.dielectric(record)` words the source and each material's mean, which *Materials* lists under *View*
> with the side each mean must lie on; the chi bar names *Solid fraction*. *Map range* stays off the dielectric's
> fixed scale from 0 to 1.

> **Outcome — the measures ([the audit](../../design/audit/wp8.14.json)).** K1, K2 and the cut mark over the
> seven new states, K3 and K11 over both files, are met with no page error. The whole pore's `pore-frames` did not
> build: a chain moved in any direction slid into its neighbour and PDB2PQR turned a side chain, so each chain moves
> away from the axis (122 s; RMSD 0.0177 and 0.0140 nm). *Frames' RMSD* opens its axis on a round step below zero
> (`_rmsd_range`), the dielectric's bar names no unit, and the kit's keys follow item 14's *Cut* and item 9's rail.
> Two looks go to the digest: the mesh's edges over the protein at the whole map, and the curve's legend.

> **Outcome — the review ([the report](../../code_reviews/wp8.14-2.md)).** The reviewer fixed six findings and left none
> open: a state edit of a residue with no state table, and edits the build refuses, were foretold a change by
> `net_charge_change`; `read_pore` read the elements of a PDB that has none; `placed` let a reader's errors fail the
> scene. A docstring's prose and six tests outside the test scope were dropped. The red `tests (gui-frame)` leg was the
> example plugin's interface file lacking the field `search`, copied from the workbench's (VER-101 (h)).

### Work items

- [x] 1. `read_pore` and `placement` under `orient_pore` (D4; item 1); done when
  `tests/tier1/structure/test_structure_axis.py` passes. **Executor:** main
- [x] 2. `AlignedEnsemble.residue_rmsf_nm` (D3; item 2); done when
  `tests/tier1/structure/test_structure_variation.py` passes. **Executor:** main
- [x] 3. `averaged_net_charge`, `titrated_groups` and `net_charge_change` (D9, D10; item 3); done when
  `tests/tier1/charge/test_charge_titration.py` and `tests/tier1/charge/test_protonation.py` pass. **Executor:** main
- [x] 4. The fetch in the library and on the command line (D7; item 4), §5.3.5's project NOTE amended; done when
  `tests/tier1/structure/test_structure_fetch.py` and `tests/tier1/cli/test_cli.py` pass. **Executor:** main
- [x] 5. `ProjectModels.set_values` (D5; item 5), §5.3.5's project NOTE amended; done when
  `tests/tier1/api/test_models.py` passes. **Executor:** main
- [x] 6. The project file's `layers` (D2; item 6), §5.3.5's project NOTE amended; done when
  `tests/tier1/api/test_project.py` and `tests/tier1/gui/test_gui_history.py` pass. **Executor:** main
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. A new molecular model, its first structure and the files (D5, D6; item 8), WB-110's and the design
  document's Prepare and Ensemble rows amended; done when `tests/tier1/gui/test_gui_molecular_side.py` and, `ci`,
  `tests/gui/suites/test_gui_molecular.py` pass. **Executor:** main
- [x] 9. The fixture's third model and the new states (D13; item 9); done when, `ci`,
  `tests/gui/suites/test_gui_molecular.py` and `tests/gui/suites/test_gui_meso.py` pass. **Executor:** main
- [x] 10. The layers in Molecular, and the view's kept files (D2, D3; items 10, 11), the design document's View row
  amended; done when `tests/tier1/gui/test_gui_molecular_side.py` and, `ci`,
  `tests/gui/suites/test_gui_molecular.py` pass. **Executor:** main
- [x] 11. The layers in Meso (D2, D3; items 10, 11), the design document's Meso row amended; done when
  `tests/tier1/gui/test_gui_molecular_side.py` and, `ci`, `tests/gui/suites/test_gui_meso.py` pass.
  **Executor:** main
- [x] 12. Prepare's view of its draft (D4; item 12); done when `tests/tier1/gui/test_gui_molecular_side.py` and,
  `ci`, `tests/gui/suites/test_gui_molecular.py` pass. **Executor:** main
- [x] 13. Compaction checkpoint. **Executor:** main
- [x] 14. The faults and the wording (D12; item 14), VER-104 (b) amended; done when
  `tests/tier1/gui/test_gui_molecular_side.py`, `tests/tier1/gui/test_gui_physics_side.py` and, `ci`,
  `tests/gui/suites/test_gui_physics.py` and `tests/gui/suites/test_gui_molecular.py` pass. **Executor:** main
- [x] 15. Ensemble's slider and *Frames' RMSD* (D8; items 15 to 17); done when
  `tests/tier1/gui/test_gui_molecular_side.py` and, `ci`, `tests/gui/suites/test_gui_molecular.py` pass.
  **Executor:** main
- [x] 16. Charge edit's search and the net charge's change (D9; items 15 to 17), the plugin interface's
  `search`; done when `tests/tier1/gui/test_gui_molecular_side.py` and, `ci`,
  `tests/gui/suites/test_gui_molecular.py` pass. **Executor:** main
- [x] 17. Protonation's frames and *Net charge against pH* (D10; items 15 to 17), the design document's Protonation
  row amended; done when `tests/tier1/gui/test_gui_molecular_side.py` and, `ci`,
  `tests/gui/suites/test_gui_molecular.py` pass. **Executor:** main
- [x] 18. The fetch in the workbench (D7; item 18), §5.3.5's NOTE on a project's settings amended; done when
  `tests/tier1/gui/test_gui_molecular_side.py` and `tests/tier1/gui/test_gui_settings.py` pass. **Executor:** main
- [x] 19. The dielectric on the mesh and its width on the continuum model (D11; item 19), §5.3.1's owners and the
  design document's Meso row amended; done when `tests/tier1/gui/test_meso_charge.py` and
  `tests/tier1/api/test_project.py` pass. **Executor:** main
- [x] 20. Compaction checkpoint. **Executor:** main
- [x] 21. The measures: the new states of `molecular.states.json` and `meso.states.json`; a `RUN`, a miss fixed or
  put to the author (RUL-P7.1-8); done when `docs/design/audit/wp8.14.json` holds them and the land's push gate
  passes. **Executor:** main
- [x] 22. Records: the ledger's 4.1-1 to 4.1-7, 4.1-9 and 4.1-10; REV-240's variation view, REV-242's first point,
  REV-243, REV-265 and REV-274's points 1 and 3; `changelog.d/wp8.14.md`; `docs/guide/structures.md`,
  `docs/guide/charge.md`, `docs/guide/workbench.md` and `docs/guide/plugins.md`; a knowledge note of what the
  build found; `current.md`; done when the code and review say so. **Executor:** main
- [x] 23. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/structure/test_structure_axis.py` | 1 | VER-116 (a) | Chains A to L of `DEPOSITED_2WCD` (WP8.08's 1.5 s) and `_tilted_ring_pdb`'s file; `placement`'s rotation and shift applied to `read_pore`'s atoms against the coordinates `orient_pore` wrote, for an estimated and a typed axis; the two records | 5 × 10⁻⁴ Å, the PDB's print, and two float32 spacings of the largest coordinate; the records equal |
| `tests/tier1/structure/test_structure_variation.py` | 1 | VER-116 (b) | `fragment_2wcd(frames=3)` with known displacements added to its float32 positions; the closed form in float64 from those positions; one frame; a hydrogen alone displaced | 10⁻¹² relative; zero exactly |
| `tests/tier1/charge/test_charge_titration.py` | 1 | VER-116 (c); criterion 18 | A two-frame `ProtonationTable` built by hand as `test_meso.py:_table` builds one, with acid and base groups of chosen pKa, one pinned, one edited, one `unapplied` and one NaN; the NOTE's sum by hand at pH 0 to 14; `rounded` at the header's pH against `q_net_e()`; a group at `pH = pK` | 10⁻¹² e |
| `tests/tier1/charge/test_protonation.py` | 1 | VER-116 (d) | `fragment_2wcd` protonated as `test_fr38_…` protonate it, parent and variant, for a state, a charge and a radius edit | 10⁻⁹ e, the charges' print summed |
| `tests/tier1/structure/test_structure_fetch.py` | 1 | VER-116 (e) | `http.server` on the loopback in a thread, ended by the test, serving `tests/data/structures/2wcd.cif.gz` under `/2WCD.cif.gz`, a 404, and a body that is no gzip; a port just closed; the count of requests; `NANOPNP_STRUCTURE_SERVER` set by `monkeypatch` | Exact: bytes, no file left |
| `tests/tier1/cli/test_cli.py` | 1 | VER-116 (e) | `nanopnp project fetch` on a project in `tmp_path` against the same stand-in | Exit 0; the printed hash |
| `tests/tier1/api/test_models.py` | 1 | VER-116 (f) | `Project.create` in `tmp_path`, `models.new("molecular", …)`, the kept 2WCD file | Exact: bytes |
| `tests/tier1/api/test_project.py` | 1 | VER-116 (o) | `charged_tube` with `DELTA_AND_SHELL` imported: the width in the continuum model's file; a study setting 0.1 nm keeps it as an override, and its case resolves to 0.1 | Exact |
| `tests/tier1/api/test_project.py`, `tests/tier1/gui/test_gui_history.py` | 1 | VER-116 (g) | A project in `tmp_path` with two molecular models; `Bench` on the pore's project for undo and redo; a project file without the key | Exact: bytes |
| `tests/tier1/gui/test_gui_molecular_side.py` | 1 | VER-116 (h) to (n), (p) | A `Bench` over `MolecularSide`, `MesoSide` and `FrameSide` on a copy of `fixture_project(…, "pore")`, as `test_gui_history.py:pored`; for (h), a chain, a tilt, a point group and a trajectory sent to the empty model before its file, each refused with `NO_STRUCTURE`, the file byte for byte; Meso's components against Molecular's for one list, and on `states.boot("charged-tube", …)`'s project the PQR model's list, its cartoon drawn as spheres; the stand-in server for (n); each read of (p) with `looks`, `edits` and `dismissed` compared before and after | Exact; (k) to (m) equal to the library's arrays |
| `tests/tier1/gui/test_meso_charge.py` | 1 | VER-116 (o) | A `MesoModel` over a project imported from `charged_tube.write(…, charge_block=DELTA_AND_SHELL)` and walked as the `charged` fixture walks: its continuum model holds 0.2 nm, its record `eps_r`, `chi.elements.npz` beside `charge.elements.npz`, both kept, and the form's materials' lines from the `eps_r` record; the `charged` fixture, at 0, for the held layer | Exact |
| `tests/tier1/gui/test_gui_physics_side.py` | 1 | VER-116 (p) | Its `Bench`: `set` with the text `4`, then `-2` | 4.0 in the file; the schema's refusal |
| `tests/gui/suites/test_gui_molecular.py` | `gui` | VER-116 (q) to (s) | `servers.private(EMPTY_PROJECT)`, item 9's, for (q); `pore` for (r) and (s), `pore-frames` for the frames; the page's count of requests for a structure's address | Exact |
| `tests/gui/suites/test_gui_meso.py` | `gui` | VER-116 (r) | `pore`: a layer set in Molecular is drawn by Meso's *Structure* | Exact |
| `tests/gui/suites/test_gui_physics.py` | `gui` | VER-104 (b) | `4` typed into the protein's permittivity stands in the file; `-2` shows the schema's refusal | Exact |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`. D3's *no structure again*, D6's
*any other `.gz`*, D12's *writes no state* and D5's first write each have their assertion in (r), (h), (p) and (f).

### Out of scope

- A biological assembly's fetch, and its chains through Prepare: REV-8.14-1, the project plan after Phase 8's close.
- A new molecular model that reads a PQR file, and REV-8.08-1 and REV-8.08-3: WP8.17.
- Playback of the frames, and a trajectory linked where it lies from the workbench: the author, when asked for; the
  command line's `--link` stays.
- *Figure* in Continuum's and Meso's tables, and Meso's other wording: WP8.27 and WP8.26.
- The molecule's text rebuilt and hashed at every read (ledger 4.1-8): WP8.15.
- FR-43's switch, the fractional charge in a solve: Phase 9.

### Open questions

None (RUL-8.14-1 to RUL-8.14-6).
