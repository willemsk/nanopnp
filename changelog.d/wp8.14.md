WP8.14: the structure's layers and Molecular's second pass (FR-32, FR-37, FR-38, FR-43's display; PHY-16 step 3's
NOTE on the averaged net charge; PHY-20; IF-04; §5.3.1's owners; §5.3.5; VER-116, new; VER-104 (b); WB-49, WB-109,
WB-125, WB-126; RUL-8.14-1 to RUL-8.14-6; REV-240's variation view, REV-242's first point, REV-243, REV-265 and
REV-274's points 1 and 3). The [plan](../docs/plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md)
records the work, [the record of the measures](../docs/design/audit/wp8.14.json) each mark, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, a + at the head of *Molecular models*, which asks a name and makes an empty model
  that opens on Prepare structure. Its first structure file, browsed, sent from the user's computer, dropped on the
  empty molecule or fetched, is written with the point group C*n* of the file's *n* protein chains, which the user
  corrects with the chains; until the model has a file, every other value of its tools is held with *Name a
  structure file first.* (RUL-8.14-1, RUL-8.14-5).
- **Added**: an empty molecule is a drop zone: a structure file dropped on it is sent as the model's structure file,
  the share sent said in the view's readout, and Prepare's *Browse…* and *From this computer…* stay the keyboard's
  way.
- **Added**: the fetch of a deposited entry by its PDB ID from the RCSB databank's file server, as
  `<id>.cif.gz` or `<id>.pdb.gz`, written whole or not at all: `nanopnp project fetch PROJECT PDB_ID [--format
  {cif,pdb}]` puts it in the project's `inputs/` and prints its path and SHA-256 (`--json` too);
  `Project.inputs.fetch` and `nanopnp.structure.fetch.fetch_structure` in Python. `NANOPNP_STRUCTURE_SERVER` names
  another server, and `nanopnp --env` lists it. A biological assembly is not fetched (REV-8.14-1). In the
  workbench, Settings gains *Network* with *Fetch structures by PDB ID*, the user's, off; once on, Prepare's form
  holds *Fetch by PDB ID*, whose download becomes the model's structure file. With it off, the workbench reaches
  no address outside the computer it runs on.
- **Added**: each molecular model's *Layers*, at most eight, saved in the project file's `layers` (RUL-8.14-4) and
  drawn alike by Molecular's *Structure* and *Orientation* and by Meso's *Structure*. A layer draws everything, one
  chain, the charged residues, the tool's residues or residues named as `GLU 57, 60-64`, as a cartoon, backbone,
  putty, ball and stick, spheres or surface, coloured as the tool colours, by chain, by residue charge, by changed
  residues, by variation over the frames or in one colour, at an opacity from 0.1 to 1. The list opens as one
  cartoon of everything, as drawn before; *Add layer*, *Remove layer* and *Reset layers* edit it, a change is an
  edit the history undoes, and a changed list reads no structure file again and keeps the camera. *Layers*
  replaces *Representation* in Molecular's View and *Structure* in each Meso tool's form.
- **Added**: Prepare's *Orientation* follows the typed tilt, azimuth, flip, centre and registration before a save,
  drawing the source file where a save would place it with the axis and the leaflets; a value the preparation
  refuses is said in place of the molecule.
- **Added**: Ensemble's *Frame shown* is a slider over the frames, naming the frame's index in the file and its
  time where the ensemble keeps some of the file's frames or a trajectory records times; *Frames' RMSD* below the molecule plots each frame's RMSD from the first, as
  the structure's stage recorded it, with a rule at the frame shown, and a point clicked shows its frame.
- **Added**: Charge edit's *Residue* is found by typing, and the form says, for the edit in hand and beside each
  listed edit, the copies it changes, its change of the net charge, and the net charge before and after.
- **Added**: Protonation's *Titratable groups* shows the frame shown, with each group's lowest and highest pKa over
  the frames, and a row a residue where nothing was titrated; *Built* lists the chains' differences, the charges'
  source and the variant. *Net charge against pH*, across the view area under the molecule and the groups, its key
  in one row above the curves, plots each frame's averaged net charge from pH 0 to 14 with the frames' mean and
  range, a rule at the case's pH with each frame's net charge marked, and a marker for each titrated group at its
  mean pKa, which picks its residue; *Picked residue*'s *Edit in Charge edit* shows Charge edit with that residue
  set. The curve is a display: no solve reads it.
- **Added**: Meso's Charge map gains *Dielectric transition width* and the layer *Dielectric on the mesh*, each
  element's mean solid fraction from 0 to 1, written beside the charge as `chi.elements.npz`, with the
  dielectric's source and each material's mean; it is held, and says why, where the charge holds no solid
  fraction.
- **Added**: in the library, `structure.orient.read_pore` and `placement`, which give a preparation's rotation,
  shift and record without writing a file, `orient_pore` calling both; `AlignedEnsemble.residue_rmsf_nm`;
  `charge.titration.averaged_net_charge` and `titrated_groups`; `charge.edits.net_charge_change`; and
  `Project.models.set_values`, `layers` and `set_layers`.
- **Added** (the plugin interface, version 0; [Plugins](../docs/guide/plugins.md)): a `choice` field's `search`,
  drawn as a box that filters its choices as the user types, and `scenes.molecule(drop=)`, which makes an empty
  molecule take a file dropped on it; and a plot's `Chart(key="above")`, which draws each panel's key in one row
  above it, leaving the curves the panel's whole width. No part of version 0 breaks.
- **Changed**: `charge.dielectric_transition_nm` belongs to the continuum model, beside
  `charge.exclusion_offset_nm`: a case imported into a project puts it there, and a study that sets it holds an
  override (RUL-8.14-6).
- **Changed**: the project file holds `layers`, so a project this release saves is refused by an earlier one. A
  project file written before reads as it did.
- **Changed**: a structure file is `.pdb`, `.ent`, `.cif` or `.mmcif`, each also gzipped, and a gzipped structure
  draws; any other `.gz` is refused before it is copied. *Trajectory* is a file field over `.dcd`, `.xtc`, `.trr`,
  `.nc` and `.ncdf`, chosen by *Browse…* or *From this computer…* and copied into the project's inputs.
- **Changed**: Molecular's View cuts the front half away by the switch *Cut* at the end of the molecule's strip;
  *Figure* reads *Value*, a radius scale's unit `×`, *State expects, e* reads *Expected charge, e*, and a model
  that reads a PQR file says its reason once, in its note.
- **Fixed**: the solid permittivities' table in Physics refused every typed number as text; it takes them again.
- **Fixed**: a read of a Molecular form wrote which tool was shown; the page writes it as it does for Meso.
- **Changed** (development): `.claude/scripts/gui/pore.py` builds `pore-frames`, three models of the prepared file,
  each chain of the second and third moved whole away from the axis by a seeded draw; the browser tests serve
  `EMPTY_PROJECT`; `molecular.states.json` and `meso.states.json` gain the states the new screens are measured in.
