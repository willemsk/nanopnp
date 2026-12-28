# 06 · From a PDB entry to a finite-element mesh

**Audience:** Anyone turning their own protein pore structure (PDB or mmCIF) into a simulation mesh.  
**Runtime:** About a minute.  
**Requirements:** `nanopnp` installed with the `structure` extra (see the *Getting started* guide).

This example takes the Cytolysin A (ClyA) crystal structure directly from the Protein Data Bank
(entry `2WCD`, [Mueller et al. (2009)][mueller2009]) through geometry stages 1–6—structure alignment, protonated atomic density
smearing, azimuthal symmetry averaging, contour extraction, membrane registration, and finite-element
meshing—stopping before any PDE solve. Along the way, you will see why an unoriented PDB entry is
rejected, export intermediate artefacts for molecular viewers, and feed an extracted pore profile
back in as an input.

Run all commands from this directory (prefix each command with `uv run` if running from a source
checkout). The commands read the deposited 2WCD entry from the repository's `tests/` folder, which the
downloadable source archives leave out, so work from a clone of the repository.

## Why the raw PDB entry is rejected

<!-- example: refused -->
```console
$ nanopnp stage structure deposited.case.yaml --store store
```

`deposited.case.yaml` feeds raw `2WCD` (chains A–L) straight into stage 1. `nanopnp` detects the
12-fold symmetry axis automatically, discovers that it tilts more than `10°` away from the file's
z-axis, and aborts with exit code `4`, reporting the measured angle and limit.

Stage 1 uses the input file's `+z` direction to know which end faces *cis* and which faces *trans*.
A severely tilted structure cannot indicate orientation reliably, and `nanopnp` never flips or
re-orients a biological structure silently—explicit preparation comes first.

## Preparing the structure and walking stages 1–6

<!-- example: run -->
```console
$ python prepare.py ../../tests/data/structures/2wcd.pdb.gz 2wcd-prepared.pdb
$ nanopnp run 2wcd.case.yaml --store store --run-dir run --upto mesh
$ nanopnp stage structure 2wcd.case.yaml --store store --export aligned.pdb
$ nanopnp stage structure aligned.case.yaml --store store
$ nanopnp stage density 2wcd.case.yaml --store store --export density.mrc
$ nanopnp stage symmetry 2wcd.case.yaml --store store --json
$ nanopnp stage contour 2wcd.case.yaml --store store --export contour.profile.yaml
$ nanopnp run from-profile.case.yaml --store store --run-dir run-profile --upto mesh
$ nanopnp inspect run-profile
```

1. **`python prepare.py`** calls `nanopnp.structure.orient_pore()` with ClyA-specific choices:
   keeping protein chains A–L, aligning the pore axis onto `z` with the wide *cis* cap pointing
   towards `+z`, and placing the C-alpha centroid of residues 8–292 at `z = 5.655 nm` so the lipid
   bilayer midplane sits at `z = 0`.
2. **`nanopnp run 2wcd.case.yaml --upto mesh`** executes stages 1–6 (including PDB2PQR
   protonation ([Dolinsky et al. (2004)][dolinsky2004]) before stage 2, because `geometry.density.atoms: protonated` includes added hydrogens in the
   density map; set `as_loaded` to smear only input atoms). Every stage passes its geometric and
   quality gates and caches its artefact in `store/`.
3. **`nanopnp stage structure … --export aligned.pdb`** exports the cached stage-1 alignment as
   `aligned.pdb` (plus `aligned.dcd`) in ångströms so you can inspect the exact coordinate frame in
   a molecular viewer.
4. **`nanopnp stage structure aligned.case.yaml`** reloads `aligned.pdb` with `symmetry.axis: z`;
   stage 1 cross-checks the z-axis against the detected C₁₂ axis and accepts it.
5. **`nanopnp stage density … --export density.mrc`** writes the 3D atomic density map in CCP4/MRC
   format (ångströms), which aligns directly over `aligned.pdb` in VMD, ChimeraX, or PyMOL (`.dx`,
   `.ccp4`, `.map`, and `.npz` are also supported).
6. **`nanopnp stage symmetry … --json`** prints the azimuthal variance metrics quantifying how
   closely the structure obeys 12-fold symmetry.
7. **`nanopnp stage contour … --export contour.profile.yaml`** exports the extracted
   `nanopnp/profile/v0.5` pore outline byte-for-byte.
8. **`nanopnp run from-profile.case.yaml --upto mesh`** starts directly at stage 5 using
   `inputs.profile`, skipping stages 1–4 while producing the exact same finite-element mesh content
   hash.
9. **`nanopnp inspect run-profile`** confirms that only `case`, `region`, and `mesh` ran (pass
   `--section inputs` to inspect the profile's SHA-256 digest).

*(All four cases share the same electrolyte concentration because automatic wall-mesh sizing scales
with the Debye length.)*

## Automated verification

`tests/tier2/examples/test_examples_06_pdb_to_mesh.py` executes both command blocks above verbatim and
verifies that:

- the raw PDB structure fails the orientation gate;
- the prepared structure passes protonation and stages 1–6 cleanly;
- `aligned.pdb` passes stage 1 under `symmetry.axis: z`;
- `density.mrc` aligns with every heavy atom of `aligned.pdb` in ångströms;
- `contour.profile.yaml` matches the stored artefact byte-for-byte; and
- `from-profile.case.yaml` skips stages 1–4 while producing the identical mesh content hash.

## Next steps

- Continue to [Example 07](../07-pdb-to-charged-run/README.md) to deposit fixed charges and solve
  ePNP-NS on `2WCD`.
- Read *Structures and trajectories* and *From a structure to a mesh* in the user guide for MD
  trajectories and manual contour editing.

<!-- bibliography-refs:start -->
[dolinsky2004]: ../../docs/reference/bibliography.md#dolinsky2004
[mueller2009]: ../../docs/reference/bibliography.md#mueller2009
<!-- bibliography-refs:end -->
