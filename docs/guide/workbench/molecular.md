# Molecular

The **Molecular** suite takes a protein structure (or pre-computed PQR file) through orientation,
trajectory alignment, protonation, and per-residue charge editing. Its tools are **Prepare
structure**, **Ensemble**, **Protonation**, **Charge edit**, **View**, and **Exposed values**.

**Ensemble**, **Protonation**, **Charge edit**, and **View** share an interactive 3D Mol*
*Structure* viewer. The last three tools also open a filterable *Titratable groups* table beside
the viewer: click any row or search in *Find a residue* (e.g. `GLU 57`, `57`, or `A:57`) to
highlight and focus that residue in both views.

![The Protonation tool of the Molecular suite: the pH, force field and titration beside the ClyA pore seen from above, coloured by residue charge, the table of titratable groups with their pKa values, and the net charge against pH](../img/workbench-molecular.png)

## Load a structure

Supported structure formats are PDB and mmCIF (`.pdb`, `.ent`, `.cif`, `.mmcif`), plain or gzipped.
Select a file on the workbench server with *Browse…*, or upload a file of any size from your local
computer with *From this computer…* (which shows transfer progress and a *Cancel* button).

### Starting from an empty project

An empty project displays a drop zone for your first structure. Drop a PDB or mmCIF file, click
*Choose a file…* or *Browse…*, fetch an entry by PDB ID, or click *Use the example pore* to load
the bundled ClyA structure. The workbench automatically creates a starter study pairing your new
molecular model with default continuum settings and the built-in NaCl physics preset, then opens
**Prepare structure**. [The step-by-step guide](route.md) walks you through the remaining steps.

### Adding another structure

In [Library](library.md), select *This project*, create a new molecular model, and drop or choose a
structure file in **Prepare structure**. The workbench copies the file into the project and sets
the point group to `C<n>` based on the number of protein chains in the file. If the pore uses only
a subset of chains, update *Chains* and *Point group* in **Prepare structure** (mismatched chain
counts fail validation on build). Other controls stay disabled until a structure file is loaded.

### Starting from a PQR file

You can also drop or choose a pre-computed PQR file (`.pqr`) containing atomic partial charges and
radii. Because a PQR file bypasses preparation, ensemble alignment, and protonation, the model
opens directly in **View**. Since a PQR file does not generate a pore contour, pair it with a
continuum model using an idealised pore or a supplied profile file. To switch from a PDB/mmCIF
structure to a PQR file, create a new molecular model.

### Fetching a structure by its PDB ID

Enable *Settings → Network → Fetch structures by PDB ID* (off by default so the workbench makes no
outbound network requests unless opted in). In **Prepare structure**, the section *Structure file*
then shows a *PDB ID* field under *Browse…* and *From this computer…*. For example, enter `2WCD` and
click *Fetch* to download the entry into your project. A line under the field names the structure
file that the fetch replaces:

- **Source:** Choose the **RCSB Protein Data Bank** or the **OPM** (Orientations of Proteins in
  Membranes) database, which pre-orients membrane proteins in their lipid bilayer (if you use an
  OPM structure, cite the reference shown in the form).
- **Biological assembly:** Enter an assembly number to download a specific RCSB biological
  assembly, or leave blank for the deposited entry (some deposited entries contain only part of the
  oligomeric ring; OPM provides one oriented file per entry).

See [Fetching a structure by its PDB ID](../structures.md#fetching-a-structure-by-its-pdb-id) for
CLI and Python equivalents.

## Prepare structure

**Prepare structure** opens a side-on *Orientation* view showing the pore axis and membrane
leaflets. Click *Estimate* to detect the pore axis automatically, or *Flip* to invert the pore end
for end. As you type a tilt, azimuth, flip, z-centre, or registration residues, the preview moves
to where *Save prepared* would place the structure (invalid values display an inline
explanation in place of the preview). *Save prepared* stays pinned beside *Build*.

- **OPM files (`.opm.pdb.gz`):** Because OPM places the bilayer midplane at `z = 0`, **Prepare
  structure** preserves that placement and displays the protein's z-offset in *Centre, z* (type a
  value to override, or clear the field to restore OPM's placement). A warning appears if your
  study's membrane is not centred at `z = 0`. Always verify that `+z` faces your *cis* side.
- **Chain renaming:** *Chains in file* lists chain identifiers from your original file. Because prepared
  PDB files use single-character chain IDs, multi-character or duplicated chain IDs (such as `A-2`)
  are assigned single-character names when saved; each row displays both the original and prepared
  name used by downstream tools. If you tick a chain not yet in the prepared file, click *Save
  prepared* again before building. Linked variants with custom chain lists follow their
  parent file in the same way.

## Ensemble, protonation, and charge edits

- **Ensemble:** Attach an MD trajectory (`.dcd`, `.xtc`, `.trr`, `.nc`, or `.ncdf`, copied into the
  project) and scrub frames with the *Frame shown* slider (showing original frame index and
  timestamp when available). Below the viewer, *Frames' RMSD* plots each frame's root-mean-square
  deviation from the first superposed frame; click any point to jump to that frame.
- **Protonation:** *Titratable groups* lists the active frame's titratable residues alongside their
  minimum and maximum pKa across frames. Below the viewer, *Net charge against pH* plots each
  frame's fractional titration curve from pH 0 to 14, the ensemble mean and range, and residue pKa
  markers (this curve is for inspection only—solves always use the integer protonation states
  assigned at `charge.ph`, marked on the plot). Click any marker to select its residue, then click
  *Edit in Charge edit* to adjust it.
- **Charge edit:** Search by residue name or number in *Residue* and stage per-residue charge,
  state, or radius edits. Before saving, the form previews how many subunit copies each edit
  affects and the resulting net charge change. Save staged edits as a variant, either *Linked* (it
  follows its parent's values, and any value you set later becomes its own) or *Full copy* (it holds
  every value itself).

## Layers

**View** renders the structure through up to eight *Layers*. Each layer targets a selection
(*Everything*, *One chain*, *Charged residues*, *The tool's residues*, or *Residues named*, e.g.
`GLU 57, 60-64` or `A:57`) with a representation (cartoon, backbone, putty, ball and stick,
spheres, or surface), colouring scheme (tool default, chain, residue charge, edited residues,
*Variation over the frames* showing heavy-atom RMSF across aligned frames, or a solid colour), and
opacity (`0.1`–`1.0`).

Each layer takes one line: a switch that shows or hides it, a square with its colour, and what it
draws and its style. Click the arrow at the end of the line to open the layer's values in place,
with *Remove layer* below them. *Residues or chain* appears only when the layer draws one chain or
named residues, and *One colour* only when that is its *Colour*. The square is empty, with a dashed
edge, when the layer takes the tool's colours or shows the variation over the frames.

A hidden layer keeps its values, draws nothing, and adds no colour bar. The project saves which
layers are hidden.

Manage the list with *Add layer*, *Remove layer*, and *Reset layers*. Each molecular model stores
one shared layer list (used across both **Molecular** and **Meso** viewers and tracked by `Ctrl+Z`).
Quick colour overrides above the list (*Colour by*, *Background*, and *Charge colours*) apply for
the current session only. Click the scissors icon (*Cut*) on the viewer toolbar to slice away the
front half of the structure.
