# Structures and trajectories

Stage 1 (`structure`) brings an atomic protein structure—and optionally a molecular dynamics
trajectory—into `nanopnp`. It verifies that the file contains the expected symmetric oligomer,
locates the pore symmetry axis, and aligns the assembly so that the pore axis lies along the z-axis
at `r = 0`. Every downstream geometry and charge stage works in this aligned coordinate frame.

For the full technical contract, see the `structure:` notes in the
[case-file specification](../_generated/model/specification/05-software-design/03-1-case-file.md#531-case-file).
For downstream stages 2–6, see [From a structure to a mesh](geometry.md); for an end-to-end
walkthrough on a real PDB file, see [example 06](../_generated/examples/06-pdb-to-mesh.md).

Using the structure pipeline requires the `structure` extra (`MDAnalysis`, `gemmi`, `scikit-image`,
`shapely`, and `pdb2pqr`).

```yaml
structure:
  source:
    path: 2wcd-prepared.pdb
    chains: A,B,C,D,E,F,G,H,I,J,K,L    # or: all
    selection: protein                 # MDAnalysis selection syntax
  symmetry: {point_group: C12}         # axis: auto (default)
```

## Supported structure files

`structure.source.path` accepts PDB or mmCIF files, plain or gzipped (`.pdb`, `.ent`, `.cif`,
`.mmcif`). `MDAnalysis` ([Michaud-Agrawal et al. (2011)][michaudagrawal2011]) reads PDB files and
`gemmi` reads mmCIF files. As with all case-file inputs, relative paths resolve beside the case
file.

`source.selection` uses standard MDAnalysis selection syntax (default: `protein`). Only selected
atoms contribute to the density map, allowing you to control whether hydrogens or bound ligands are
included in the pore body. Invalid selection strings are rejected during validation.

Two input defects are always rejected rather than guessed:

- **Missing element symbols.** Every selected atom must declare its chemical element (PDB element
  columns or mmCIF `type_symbol`). Guessing elements from atom names can misclassify an alpha
  carbon (`CA`) as calcium and assign the wrong van der Waals radius.
- **Alternate conformations (altlocs).** Choosing between alternate conformations is a biological
  preparation decision; files containing altlocs in the selection are rejected, naming the first
  offending atom.

## Chains and symmetry checks

Chains are identified by chain ID (falling back to segment ID when the chain column is blank). Set
`source.chains` to `all` or a comma-separated list such as `A,B,C`.

The number of selected chains must exactly match `n` in `symmetry.point_group` (`C<n>`—for example,
`C12` for ClyA ([Mueller et al. (2009)][mueller2009]), `C7` for α-haemolysin
([Song et al. (1996)][song1996]), or `C8` for MspA ([Faller et al. (2004)][faller2004])). `nanopnp`
also checks that every listed chain exists, each chain has at least half as many C-alpha atoms as
the most complete chain, and shared residue numbers have consistent residue names across chains
(treating histidine protonation states as equivalent). Any mismatch halts the run with a clear
message naming the offending chain.

## Ensembles and MD trajectories

Without a trajectory file, the ensemble consists of the models inside the structure file (one frame
for most crystal structures, multiple models for NMR entries). Every model must list the same atoms
in the same order as the first; other files are rejected. To average over an MD trajectory,
add an `ensemble:` block:

```yaml
structure:
  source: {path: system.pdb, selection: protein}
  ensemble:
    trajectory: production.dcd       # DCD, XTC, TRR, or NetCDF
    frames: {last_ns: 5, count: 50}
  symmetry: {point_group: C12}
```

The trajectory must match the structure's atom count. You can optionally filter frames with
`frames.last_ns` (keep frames within the final `last_ns` nanoseconds based on recorded timestamps)
and `frames.count` (uniformly subsample that many frames ending on the last frame). All selected
frames are superposed onto the C-alpha atoms of the earliest selected frame, and the exact frame
indices and timestamps are recorded in the artefact summary.

!!! warning "Check trajectory timestamps before using `last_ns`"
    Some MD tools omit timestep metadata, causing trajectories to report 0 ps or 1 ps per frame. To
    prevent `last_ns` from silently keeping the entire trajectory, `nanopnp` rejects any `last_ns`
    window longer than the recorded trajectory span (plus one frame interval). Verify your
    trajectory timestamps first, or select frames using `count` alone.

To see which residues move most across the aligned frames, read stage 1's aligned ensemble with
`nanopnp.structure.ensemble.AlignedEnsemble.read(path)` and call its `residue_rmsf_nm()`. It
returns each residue's key `(chain, resid, icode)` in file order and the root-mean-square
fluctuation of its heavy atoms about their mean places over the frames, in nanometres (zero for a
single frame). The workbench colours a molecule's layer by these numbers with *Variation over the
frames*.

## Detecting and gating the pore axis

By default (`symmetry.axis: auto`), `nanopnp` locates the pore axis differently depending on the
point group:

- **For `C2` and higher (`n ≥ 2`):** `nanopnp` finds the rigid-body rotation that superposes each
  subunit chain (or chain group) onto its cyclic neighbour. Unlike principal axes of inertia—which
  can wobble noticeably between trajectory frames—the cyclic-symmetry axis averages out asymmetric
  chain fluctuations and stays steady across frames. The detected axis is gated automatically:
  chains must be evenly spaced azimuthally within a quarter of `360° / n`, and the fitted rotation
  angle must lie within `1°` of `360° / n`.
- **For `C1`:** because there is no rotational symmetry, `axis: auto` falls back automatically to
  **channel-cavity detection**—tracing the line through the widest enclosed space across axial
  slices of the pore.

You can also select `symmetry.axis: cavity` explicitly for *any* symmetry group to use
channel-cavity detection without imposing cyclic chain-matching rules.

**Orientation comes from your input file.** A detected axis is undirected, so `nanopnp` signs it to
match the input file's `+z` direction, where **`+z` must point from *trans* to *cis***. If the
detected axis tilts more than `10°` away from the file's z-axis, stage 1 aborts rather than risking
an inverted pore. Raw crystal structures from the Protein Data Bank often fail this gate until
oriented—[example 06](../_generated/examples/06-pdb-to-mesh.md) demonstrates this exact workflow.

If your structure is already aligned to the z-axis, set `symmetry.axis: z`. Stage 1 still
cross-checks the file's z-axis against the applicable detected axis (cyclic symmetry for `n ≥ 2`,
or the channel axis for `C1`) and aborts if they diverge past tolerance along the protein's C-alpha
span.

## The aligned coordinate frame

Stage 1 places the symmetry axis on `r = 0` while **preserving the input file's axial z-coordinate**,
so heights in your structure file match heights in stages 1–4 and in exported pore profiles. The
first chain in file order is rotated onto `+x`, with remaining chains ordered counter-clockwise.

Membrane placement happens later in stage 5 (`region`), which subtracts
`geometry.membrane.centre_z_nm` so the bilayer sits centred at `z = 0` in the continuum model (see
[Registering the membrane](geometry.md#registering-the-membrane)).

## Preparing a structure beforehand

`nanopnp` intentionally refuses to guess missing atoms, choose alternate conformations, or flip
orientations automatically—those are scientific choices about your biological system. Before
feeding a structure to stage 1, ensure that it:

- contains a single pore assembly with the desired chains;
- has missing pore-lining residues or loops modelled (using tools such as PDBFixer or Modeller);
- includes explicit element symbols on every atom and no alternate conformations; and
- has its pore axis within `10°` of `z`, with `+z` pointing towards the *cis* reservoir.

To handle the final orientation step explicitly outside the solver pipeline, use `nanopnp prepare`
on the command line (or `nanopnp.structure.orient_pore()` in Python). It selects your chains,
aligns the pore axis onto `z` with your chosen *cis* end (`"wider"` or `"narrower"`), optionally
shifts a registration residue centroid to `z = 0`, and saves a `<output>.prepare.json` sidecar
recording the input digest and every alignment decision. If your file already stands at the right
height, add `--keep-height` (`keep_height=True` in Python): `z = 0` then stays where the pore axis,
taken through the centroid of the C-alpha atoms you keep, crosses the file's own `z = 0`, whichever
end you make *cis*. See `examples/06-pdb-to-mesh/prepare.py`
for a worked example on ClyA (PDB `2WCD`).

A PDB file names a chain by a single character. A biological assembly's file often uses longer names
for its copied chains, such as `A-2`. When a chain you keep has such a name, `nanopnp prepare` gives
every chain of the file its own character, prints each chain that it renamed, and records the
original names under `chain_names` in the sidecar. Your case reads the prepared file, so write
`structure.source.chains` with the prepared file's characters. The workbench does this for you.

To see where a preparation would place a structure without writing a file, read the protein once
with `nanopnp.structure.orient.read_pore(path, chains)` and pass it to
`nanopnp.structure.orient.placement(atoms, cis_end="wider")`. The result holds the rotation and
the shift (in ångströms) that move the file's atoms as `x @ rotation.T + shift_a`, together with the
detected axis and tilt that `orient_pore()` would record. The workbench's **Prepare structure**
uses it to turn the structure as you type.

## Fetching a structure by its PDB ID

To download an entry from the RCSB Protein Data Bank into a project's `inputs/` folder:

```console
$ nanopnp project fetch my-project 2WCD
```

This writes `inputs/2wcd.cif.gz` (add `--format pdb` for `2wcd.pdb.gz`) and prints the file's path
and SHA-256; with `--json`, the values are printed as JSON. In Python, call
`project.inputs.fetch("2WCD")` on an open `Project`, or
`nanopnp.structure.fetch.fetch_structure("2WCD", folder)` for any folder. The file is written
whole or not at all, and a file of the same name with different contents is never overwritten. An
ID must be four characters, a digit followed by three letters or digits. Each download waits at
most 30 s for the server.

You can choose which file of the entry you get:

| You want | Command | File |
|---|---|---|
| The entry as deposited | `nanopnp project fetch my-project 2WCD` | `2wcd.cif.gz` |
| A biological assembly | `nanopnp project fetch my-project 1UUN --assembly 1` | `1uun-assembly1.cif.gz` |
| The protein placed in its membrane, from OPM | `nanopnp project fetch my-project 2WCD --source opm` | `2wcd.opm.pdb.gz` |

In Python, pass `assembly=1` or `source="opm"`. To use a mirror, set `NANOPNP_STRUCTURE_SERVER` or
`NANOPNP_OPM_SERVER` to its download address; `nanopnp --env` prints the addresses in use.

**Deposited entry or assembly?** The deposited entry can hold more than one pore, or only part of
one. 2WCD holds two ClyA dodecamers: keep chains A to L when you prepare it. 1UUN (MspA) holds two
of the eight chains of its ring, and its assembly 1 holds all eight, the copies named `A-2`, `B-2`,
and so on. `nanopnp prepare` keeps them all and gives each a name of one character
([Preparing a structure beforehand](#preparing-a-structure-beforehand)).

The workbench offers the download in **Prepare structure** once you switch it on
([Fetching a structure by its PDB ID](workbench/molecular.md#fetching-a-structure-by-its-pdb-id)).

### Structures from the OPM database

The Orientations of Proteins in Membranes (OPM) database
([Lomize et al. (2012)][lomize2012]) holds membrane proteins as whole biological units, each placed
in its lipid bilayer by calculation ([Lomize et al. (2006)][lomize2006];
[Lomize et al. (2011)][lomize2011]; [Lomize et al. (2022)][lomize2022]). In its files, the `z` axis
is the membrane's normal and `z = 0` is the bilayer's centre. Choose OPM when you want to know where
the membrane sits on your pore. Keep four things in mind:

- OPM holds membrane proteins only, and not every one. If it lacks your entry, fetch it from RCSB.
- OPM's `+z` points to the outer side of the membrane, which need not be your *cis* side. Check the
  *cis* end when you prepare the file.
- To keep the membrane's place, prepare the file with `nanopnp prepare --keep-height`. A preparation
  without it puts the centroid at the height you give, or at `z = 0`. The workbench keeps the
  membrane's place unless you type a height.
- The file marks the membrane's two surfaces with dummy atoms (residue name `DUM`).
  `nanopnp prepare` and stage 1 keep protein atoms only, so these atoms and any water are left out.

Please cite the OPM database if you use one of its structures; the command prints the reference. OPM
publishes its programming interface under the Apache 2.0 licence. We found no licence or terms of
use for the structure files themselves, so check with the database before you redistribute one.

## Inspecting and exporting stage 1

Run `nanopnp stage structure case.yaml` to inspect the stage 1 summary, including input digests,
cyclic chain order, selected frames, superposition RMSD, axis tilt, and all gate checks.

To visualise the aligned ensemble in a molecular viewer:

```console
$ nanopnp stage structure case.yaml --store store --export aligned.pdb
```

This exports the first aligned frame as `aligned.pdb` (alongside `aligned.dcd` containing all
frames, in ångströms). Any downstream case pointing at `aligned.pdb` can use `symmetry.axis: z`.
You can also review the preparation record interactively in the workbench's **Molecular** suite
([Molecular](workbench/molecular.md)).

<!-- bibliography-refs:start -->
[faller2004]: ../reference/bibliography.md#faller2004
[lomize2006]: ../reference/bibliography.md#lomize2006
[lomize2011]: ../reference/bibliography.md#lomize2011
[lomize2012]: ../reference/bibliography.md#lomize2012
[lomize2022]: ../reference/bibliography.md#lomize2022
[michaudagrawal2011]: ../reference/bibliography.md#michaudagrawal2011
[mueller2009]: ../reference/bibliography.md#mueller2009
[song1996]: ../reference/bibliography.md#song1996
<!-- bibliography-refs:end -->
