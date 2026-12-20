# WP8.14 — The structure's layers and Molecular's second pass

**Status: draft, not yet a plan: three decisions wait for the author (D1, D2, D5).** Drafted on 20 December 2026 at
`41c4c7c` by Fable 5.2 at high. Lanes: serial (D14). Inherits the Phase 8 plan's entry,
[the audit's ledger](audit-ledger.md)'s lines 4.1-1 to 4.1-7, 4.1-9 and 4.1-10, [WP8.08](wp8.08-molecular.md),
[WP8.09](wp8.09-meso.md), [WP8.21](wp8.21-the-shared-views-second-pass.md) and
[WP8.23](wp8.23-the-plugin-interface-opened.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.14 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

**Scope.** The entry; ledger lines 4.1-1 to 4.1-7, 4.1-9 and 4.1-10; criterion 18's mark for this package; the
phase's decision 11 (the fetch's command name); REV-240's variation view, REV-243, REV-265, REV-274's points 1 and
3; and two additions the author asked for on 20 December 2026, relayed by the carrying session: a + on *Molecular
models* that gives an empty project its first structure (D5, which takes REV-242's first point from WP8.17), and
the solid permittivities' table refusing a typed number (D12). **Depends on** nothing unmerged. **Pointers:** FR-37,
FR-38, FR-43; PHY-16 step 3 and its NOTE on the averaged net charge; PHY-20; IF-04; QR-12, QR-13, QR-16; CON-07,
CON-09; ADR-004's NOTEs on the front end rebuilt and on the desktop wrapper; §5.3.5; WB-37, WB-49, WB-52, WB-75,
WB-109, WB-110; AV3; RUL-P8.3-4, RUL-P8.4-9, RUL-P8.4-10, RUL-P8.4-15, RUL-8.20-2, RUL-8.23-2.

### Decisions

Fourteen rows: the entry lists eleven capabilities and the author added two, and each needs its own choice (D1).
A row marked **the author's** is drafted as its recommendation and is ruled in this plan's round; every other row
is decided.

| Decision | Choice | Why/source |
|---|---|---|
| D1. Size | One package, as the phase plan enters it, with the author's two additions. The plan holds fourteen decisions and exceeds its word caps by their count; no check is left out to meet them | RUL-P8.4-2; RUL-8.24-1 ruled the same for WP8.24; **the author's** |
| D2. The layer list | One ordered list of at most eight layers for each molecular model, held by the server until the workbench closes, as the look is. Molecular's *Structure* and *Orientation* and Meso's *Structure* all draw it. A layer has *Draws* (everything, one chain, the charged residues, the tool's residues, or residues named as `GLU 57, 60-64`), *Style* (cartoon, backbone, putty, ball and stick, spheres or surface), *Colour* (as the tool colours, chain, residue charge, changed residues, variation, or one colour) and *Opacity* (0.1 to 1). The list opens as one layer, everything as the cartoon the tool colours, which is what is drawn today. A section *Layers*, a row a layer with *Add layer*, *Remove* and *Reset layers*, replaces *Representation* in Molecular's View and *Structure* in each Meso tool's form | WB-49; REV-265; AV3; RUL-8.08-3 keeps a look for the session; **the author's**: whose list it is and how long it is kept |
| D3. How a layer is drawn | Each layer is one MolViewSpec `component` of the structure with its `representation`, its colour and an `opacity`; a set of residues is a list of residue selectors. The molecule's view keeps each file it has read by its address while a scene names it, so a changed list reads no structure again, and the camera stays. A layer of the tool's residues redraws the molecule at each pick; the opening list holds none, so a pick stays a selection that reads no file. *Variation* colours each residue by `AlignedEnsemble.residue_rmsf_nm`, new: the root mean square distance of the residue's non-hydrogen atoms from their mean places over the aligned frames, on viridis from 0 to the largest, the bar's ends the server's text; it is held where the ensemble holds one frame | AV3 places the variation in the library (QR-13); the bundle's schema and `view.ts:load` (Grounding); decided by the plan |
| D4. Prepare's view follows its draft | While the draft holds a typed value, *Orientation* draws the file the preparation reads under a `transform` of the draft's rotation and shift, with the axis and the leaflets where a save would put them; a blank tilt takes the estimate. `structure/orient.py` is split into `read_pore`, the atoms read once for a file and its chains, `placement`, the axis, rotation, shift and record with no file written, and `orient_pore`, which calls both and writes as today. A draft the preparation refuses shows that message in place of the molecule. An untyped draft draws the built ensemble, as today | REV-243; §8.2.39 AO2; QR-13; decided by the plan |
| D5. A new molecular model | *Molecular models* gains the +, which asks a name and makes an empty model that opens on Prepare structure with an empty molecule. Its first structure file, whether browsed, sent, dropped or fetched, is written with its point group in one write, `ProjectModels.set_values`, new: C*n*, *n* the count of the file's protein chains, which the user then corrects with the chains. A model with neither a structure nor a PQR file is held nowhere as a PQR model is. A new model that reads a PQR file stays WP8.17's | The author's ask of 20 December 2026; REV-242's first point; amends WB-110 and RUL-8.20-2; **the author's**: how the first structure takes its point group |
| D6. Files | A `.pdb.gz`, `.ent.gz`, `.cif.gz` or `.mmcif.gz` is read and drawn, and any other `.gz` is refused at the write by `read.structure_format`. *Trajectory* is a `file` field over `read.TRAJECTORY_FORMATS`' suffixes: *Browse…* or *From this computer…*, copied into the project's inputs as the structure is. An empty molecule is a drop zone: a file dropped on it is sent as the structure file, with the share sent, and the form's two buttons stay the keyboard's way | Ledger 4.1-5 to 4.1-7; IF-04; RUL-P8.4-15; RUL-8.23-2; QR-16; decided by the plan |
| D7. The fetch | `structure/fetch.py:fetch_structure(pdb_id, directory, *, form="cif")` downloads the deposited entry, `<ID>.cif.gz` or `<ID>.pdb.gz`, from `$NANOPNP_STRUCTURE_SERVER`, by default `https://files.rcsb.org/download`, with the standard library, a 30 s limit and no new dependency, and writes it whole or not at all as `<id>.cif.gz`. An ID is four characters, a digit then three letters or digits. `ProjectInputs.fetch` puts it in `inputs/`; `nanopnp project fetch PROJECT PDB_ID [--format {cif,pdb}]` prints its path and SHA-256. Settings gains *Network* with *Fetch structures by PDB ID*, the user's, off; once on, Prepare's form holds *PDB ID* and *Fetch*, and the server's download becomes the model's structure. An unknown entry and an unreachable server are each said in plain words. A biological assembly is not fetched (REV-8.14-1) | WB-109; RUL-P8.4-10; ADR-004's NOTE; the phase's decision 11; decided by the plan |
| D8. Ensemble's frames | *Frame shown* is a slider from 1 to the frames' count, and the form names the frame's index in the file and its time where the file records one. A plot *Frames' RMSD* stands beside *Structure*: the RMSD the structure's stage recorded of each frame from the first after superposition, against the frame, a rule at the frame shown; a point clicked shows its frame. No playback | Ledger 4.1-2; QR-13; decided by the plan |
| D9. Charge edit | *Residue* is found by typing: a `choice` with `search`, new, is drawn as a box that filters its choices. `charge/edits.py:net_charge_change(table, edits)`, new, gives each frame's change of the net charge: a charge edit its value times its copies; a state edit, on each copy, the target state's charge less the charge of the state the frame holds, read from its atoms as `_check_pins` reads it; a radius edit none. The form says, for the edit in hand and beside each listed edit, the copies, the change and the net charge before and after; unbuilt, it says to build the protonation | Ledger 4.1-3; FR-38; QR-13; decided by the plan |
| D10. Protonation's frames and the curve | *Titratable groups* shows the frame shown, read through `gui/charge.py:ProtonationView.frame`, so a table with no PROPKA group lists a row a residue, with each group's pKa there and its lowest and highest over the frames; *Built* gains the chains' differences and the record's source and variant. `charge/titration.py:averaged_net_charge(table, ph, *, rounded=False)`, new, is PHY-16 step 3's NOTE. A plot *Net charge against pH*, from pH 0 to 14 in steps of 0.1: each frame's curve, their mean, lowest and highest, a rule at the case's pH with each frame's net charge marked there, and a marker for each group the curve titrates at its mean pKa. A marker clicked picks its residue, and the form's *Picked residue* links to Charge edit with that residue set. A model with no titration, or one that reads a PQR, says the charge does not vary | RUL-P8.4-9; PHY-16 step 3's NOTE; FR-43; criterion 18; ledger 4.1-4; REV-274's point 1; decided by the plan |
| D11. The dielectric on the mesh | Charge map's *Layer* gains *Dielectric on the mesh*: each element's mean of the solid fraction, by `ChargeRequest(quantity="chi")`, written beside the charge's file as `chi.elements.npz` and drawn on viridis from 0 to 1. The form lists the dielectric's source and each material's mean from the charge's `eps_r` record. Where the record holds no solid fraction the layer is held, and says each material takes its constant | REV-274's point 3; PHY-20; decided by the plan |
| D12. Faults and wording | A read writes no state: `pane` holds no tool, and Molecular takes the `shown` write as Meso does. The solid permittivities read a typed number: `PhysicsSide._material` reads the box's text by `number_typed`. *Cut away the front half* becomes the strip's switch *Cut*; the representation is the layer list's. *Value* for *Figure*, `×` for `times`, *Expected charge, e* for *State expects, e*; a PQR model's reason is said once, in its note | Ledger 4.1-9, 4.1-10; the author's ask of 20 December 2026; WB-52; decided by the plan |
| D13. Verification, the fixture, the digest | VER-116, new: the library's numbers (D3, D4, D7, D9, D10) and the workbench's side; new points of VER-106, VER-107 and a tightened VER-104 (b). `pore.py` gains `pore-frames`, three models of the prepared file with a seeded displacement, built to its protonation. One digest of the new screens | Criterion 18; RUL-P8.3-5; WP8.08's D13; decided by the plan |
| D14. Lanes | Serial | The author's answer at the plan's start (RUL-p722-1); ruled by the author |

### Grounding

Facts at `41c4c7c`.

**D2, D3.**

- `gui/web/molview.py:scene` writes, for each frame, one `component` (the selector `all`, or one chain) with one
  `representation`, whose children are the colours and the cut. `REPRESENTATIONS` holds four types and
  `COLOURINGS` three. `annotation(model, colour, positive=)` returns one row a residue for `color_from_uri`.
- `suites/molecular.py:MolecularSide.looks` holds `representation` and `colour` by project and model;
  `_Form._view` draws both, and `_Form.colour` also stands in Protonation's and Charge edit's forms.
  `suites/meso.py:_Held.representation` is held by continuum model, `gui/web/meso.py:representation` resolves it
  and `colouring(model, look)` colours by the tool; `MesoModel.molecular()` names the molecular model.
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
  model's file field is held and its write refused. `ProjectModels._checked_write` checks a whole body once.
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
  `tests/conftest.py:fragment_2wcd(first, last, chain=, frames=)` builds an `AlignedEnsemble`, and
  `tests/tier1/structure/test_meso.py:_table` a `ProtonationTable` by hand.
- WP8.08's measure on residues 100 to 130: both stages build in 2.6 s, 180 titratable groups, −24 e.
