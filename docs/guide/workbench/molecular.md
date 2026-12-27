# Molecular

The **Molecular** suite takes you from a raw structure file to a protonated pore. Its tools are
**Prepare structure**, **Ensemble**, **Protonation**, **Charge edit**, **View**, and **Exposed
values**.

**Ensemble**, **Protonation**, **Charge edit**, and **View** share a single 3D Mol* *Structure*
viewer. **Protonation**, **Charge edit**, and **View** open the filterable *Titratable groups* table
beside it: click a residue, or search in *Find a residue* (e.g. `GLU 57`, `57`, or `A:57`), and both
views show it.

![The Protonation tool of the Molecular suite: the pH, force field and titration beside the ClyA pore seen from above, coloured by residue charge, the table of titratable groups with their pKa values, and the net charge against pH](../img/workbench-molecular.png)

## Load a structure

A structure file is PDB or mmCIF (`.pdb`, `.ent`, `.cif`, `.mmcif`), plain or gzipped. Browse for it
on the workbench's computer, or send one of any size from yours with *From this computer…*, which
shows its progress and a *Cancel* button.

### Starting from an empty project

A project that holds no model and no study asks for a structure in place of its views. Drop a PDB or
mmCIF file there, choose one with *Choose a file…* or *Browse…*, fetch one by its PDB ID, or press
*Use the example pore* to start from the ClyA structure that `nanopnp` ships. The workbench then
makes your first study: a molecular model from the file, a continuum model with the default values,
and a copy of the shipped sodium chloride physics model. It opens on **Prepare structure**.
[The guided route](route.md) leads you on from there.

### Adding another structure

In the [Library](library.md), select *This project*, make a new molecular model, and give it a name.
The new model opens on **Prepare structure** with an empty molecule: drop a structure file on it, or
choose one with *Browse…* or *From this computer…*. Either way, the workbench copies the file into
the project and sets the point group to C*n*, where *n* is the number of protein chains in the file.
If the pore is made of fewer chains than the file holds, correct the chains and the point group in
**Prepare structure**; a build whose chains do not match the point group stops with a message. Until
the model has a structure file, its other values are held.

### Starting from a PQR file

A new molecular model also takes a PQR file (`.pqr`), which already lists each atom's charge and
radius. Drop it, or choose it, in the same place. The file replaces the preparation, the ensemble,
and the protonation, so the model opens on **View**. A PQR file gives no outline of the pore: run
the model with a continuum model that has an idealised pore or an outline file. A model that has a
structure file does not take a PQR file; make a new model for it.

### Fetching a structure by its PDB ID

In Settings, under *Network*, switch on *Fetch structures by PDB ID* (it is off by default, and
while it is off the workbench reaches no address outside the computer it runs on). **Prepare
structure** then shows *PDB ID*: type an ID such as `2WCD` and press *Fetch* to download the entry
into the project and use it as the model's structure file. Two fields choose which file you get:

- *Source* is the RCSB Protein Data Bank, or the OPM database, which places each membrane protein in
  its lipid bilayer. If you use a structure from OPM, cite the database; the form shows its paper.
- *Biological assembly* takes the number of an assembly. Left blank, the entry is downloaded as
  deposited, which for some pores holds only part of the ring. OPM holds one file for each entry, so
  it offers no assembly.

[Structures and trajectories](../structures.md#fetching-a-structure-by-its-pdb-id) explains the
choice.

## Prepare structure

**Prepare structure** opens the side-on *Orientation* view with the pore axis and the membrane
leaflets. *Estimate* finds the pore axis, and *Flip* turns the structure end for end. As you type a
tilt, an azimuth, a flip, a centre, or registration residues, *Orientation* turns the structure to
where *Save prepared structure* would place it, before you save; a value the preparation cannot use
is explained in place of the molecule. *Save prepared structure* stays in view beside *Build*.

In a file from OPM, `z = 0` is the centre of the membrane. **Prepare structure** keeps that place:
*Centre, z* shows the height at which the protein then sits. Type a height to set your own, or empty
the box to return to the file's. If your study's membrane is not centred at `z = 0`, a warning says so.
OPM's `+z` need not be your *cis* side, so check which end is *cis*.
A file counts as OPM's when its name ends in `.opm.pdb.gz`, as the download's does.

*Chains* lists the chains of your original file. A prepared file names each chain by a single
character, so a copied chain such as `A-2` gets a new name when you save. Its row then also shows the
name it has in the prepared file, which is the name that the later tools use. If you tick a chain that
the prepared file does not hold, save the prepared structure again: until then, a build stops with a
message that names the missing chain. A linked variant that keeps chains of its own follows its
parent's file in the same way.

## Ensemble, protonation, and charge edits

- **Ensemble:** *Trajectory* is a file field (`.dcd`, `.xtc`, `.trr`, `.nc`, or `.ncdf`), copied
  into the project like the structure file. *Frame shown* is a slider over the frames. Where the
  ensemble keeps only some of the file's frames, or the trajectory records times, the form also
  names the frame's index in the file and its time. *Frames' RMSD*, below the molecule, plots each
  frame's root-mean-square deviation from the first after superposition; click a point to show that
  frame.
- **Protonation:** *Titratable groups* lists the groups of the frame shown, with each group's lowest
  and highest pKa over the frames. *Net charge against pH*, across the bottom of the view area,
  plots each frame's averaged net charge from pH 0 to 14, the frames' mean and range, and a marker
  for each titrated group at its mean pKa. This curve is a display only: a solve uses the whole
  charges that protonation assigned at the case's pH, marked on the curve. Click a marker to pick
  its residue, then *Edit in Charge edit* to edit it.
- **Charge edit:** type into *Residue* to find a residue. Before you save, the form shows how many
  copies each edit changes, its change of the net charge, and the net charge before and after it.

**Charge edit** stages its per-residue edits until you save them as a linked or an independent
variant. A linked variant is a fork: set any of its values, in any tool, to make that value its own.

## Layers

**View** draws the structure as a list of up to eight *Layers*. Each layer draws a part of the
structure (*Everything*, *One chain*, *Charged residues*, *The tool's residues*, or *Residues
named*, such as `GLU 57, 60-64` or `A:57`) in a style (cartoon, backbone, putty, ball and stick,
spheres, or surface), a colour (as the tool colours, by chain, by residue charge, by changed
residues, by variation over the frames, or one colour of your choice), and an opacity from 0.1 to 1.
*Variation over the frames* colours each residue by how far its heavy atoms move about their mean
places across the aligned frames. Use *Add layer*, *Remove layer*, and *Reset layers* to edit the
list. Each molecular model keeps one list, saved in the project, which Molecular's and Meso's
molecule views all draw, and `Ctrl+Z` undoes a change to it. The colours set above the layers
(*Colour by*, *Background*, and *Charge colours*) apply to one model until the workbench closes.
Press *Cut*, the scissors at the end of the molecule's toolbar, to cut away the front half of the
structure.
