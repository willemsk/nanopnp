---
id: REV-15.06-3
title: "Stage 2 refuses a structure whose last residue names its oxygens as GROMACS does"
area: interface
severity: low
status: deferred
ruling: 'none; found at the fix of REV-p1255-1 in WP15.06, and decided by the session under RUL-15.06-6'
---

# REV-15.06-3: no radius for `OC1` and `OC2`, or `O1` and `O2`, in the density

Owner: Phase 16.

The density takes each atom's radius from `data/radii/pdb2pqr_charmm.yaml` by residue and atom name. Its rules read `OXT`
as `OT2`, and no rule reads the two names that GROMACS gives the oxygens of a chain's last residue. Such a structure is
refused at stage 2: *The pdb2pqr_charmm set names no radius for HIS OC1 by residue, histidine name, atom alias or
terminal patch.* The message names the atom and gives no remedy. No wrong number comes of it. Since
[REV-p1255-1](REV-p1255-1.md) stage 7 reads these names, so only a case with a mesh of its own gets that far.

*Recommendation.* Add `OC1: OT1` and `OC2: OT2` to the set's `atom_aliases`, and the pair `O1` and `O2` only in a residue
that has a backbone, since a ligand may hold both. The radius is 1.7 Å for each, as for `O` and `OXT`. It was not done in
WP15.06, because the file's digest is part of each density's key, so every stored density would be computed again, and
so would what follows it. It would change if another change of the set comes first, which could carry it.
