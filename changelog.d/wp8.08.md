WP8.08: Molecular, the third suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-31, FR-34; QR-13,
QR-16; VER-102 (m); VER-103 (l), (m); VER-106; WB-90 to WB-92; RUL-8.08-1 to RUL-8.08-3; REV-241, REV-262). The
[plan](../docs/plans/phase-8/wp8.08-molecular.md) records the work, [the record of the
measures](../docs/design/audit/wp8.08.json) each mark, and [the audit](../docs/design/audit/wp8.08-criteria.md)
Molecular against WCAG 2.2.

- **Added**: Molecular in `nanopnp gui`. Under each molecular model the project tree lists its six tools, Prepare
  structure, Ensemble, Protonation, Charge edit, View and Exposed values, each building row saying whether its part
  is built; a model that reads a PQR file builds nothing, and says so. A structure file is taken from the
  workbench's computer or from the user's, at most 64 MB, and copied into the project's inputs. Prepare draws the
  structure side on with its axis and the membrane's leaflets, estimates and flips its orientation, and saves the
  prepared structure, which builds the ensemble. The other four tools share one molecule, drawn once and kept as
  the tools change; a residue is picked by a click or typed in *Find a residue*, drawn picked on every chain in
  Charge edit and named in the readout under the molecule. *Titratable groups* is a table beside the molecule,
  with a filter, its rows and the molecule's picks linked both ways (RUL-8.08-1). Charge edit stages its edits
  until *Save as variant*, linked or a full copy, which selects the new variant. View sets the 3D background and
  the charge colours for one model's views, each first *As in the settings* (RUL-8.08-3). Exposed values is as
  Physics'. `nanopnp gui --classic` keeps today's Molecular.
- **Added**: a build stopped by one of the structure's seven checks says, in the workbench's words, what is wrong
  with its numbers, what to change and a link to the value, the library's message under *Details*
  (RUL-8.08-2). Each check's `SymmetryGateError` carries its `criterion` and `numbers`.
- **Added**: pKa, titration, point group, cis and trans and the registration residues in the glossary, each
  marked on the fields that use it.
- **Added** (the plugin interface, version 0; [Plugins](../docs/guide/plugins.md)): a `file` field, with its
  `accepts` and `folder`, written as a path or as `{name, data}` in base64; a write may answer `{select}`, the
  item the workbench selects; a view may open `beside` another; a read may return `interface.Text`, sent as it
  is; a `MoleculeScene` gains `picked`, a `bar`, a `theme` background and a `pick` write with its `context`; a
  `TableScene` gains `keys`, `picked`, `filter` and a `pick` write. No part of version 0 breaks.
- **Changed** (development): `render_workbench.py --kit` measures Molecular over `molecular.states.json`, on a
  project built by `.claude/scripts/gui/pore.py` from chains A to L of 2WCD; `kit.cjs`'s `viewsP1` takes a suite's
  served molecule and times its table's first draw.
- **Fixed**: the plot's table and the table view shared a class, so every table view was set in the monospace
  with its row heads over its head; the degree stands against its number, 22.926°; Prepare's angles and centre and
  Charge edit's radius scale no longer snap the value shown to a step, which showed an estimated tilt of 22.978°
  as 23.0; a primary button keeps its fill when
  hovered or pressed; the folded project tree names its project; a build whose process is still starting is no
  longer taken for one that stopped.
