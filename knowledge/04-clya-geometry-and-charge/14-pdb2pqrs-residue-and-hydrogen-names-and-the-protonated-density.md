---
type: Test Evidence
title: "PDB2PQR's residue and hydrogen names, and the protonated density"
description: Which residue name PDB2PQR writes for a protonated side chain, which radius each atom takes from the CHARMM set, and why the protonated density needs the state patch.
tags:
- clya
- charge
- test-evidence
sources:
- id: wp5.03-plan
  resource: records/plans/phase-5/wp5.03-protonation-before-the-density.md
  title: WP5.03 plan, Grounding
generated:
  by: claude-code/0.6.0-alpha.3
  at: '2026-11-03T00:00:00Z'
verified:
- by: process:tests/tier1/density/test_density.py::test_ver49_protonated_radii_are_pdb2pqr_charmm_radii
  at: '2026-11-03T00:00:00Z'
- by: process:tests/tier2/density/test_density_2wcd.py::test_ver49_aliased_polar_hydrogens_move_the_2wcd_profile_within_the_simplify_tolerance
  at: '2026-12-04T00:00:00Z'
---

## PDB2PQR's residue and hydrogen names, and the protonated density

Stage 2 smears the atoms of the protonation table when `geometry.density.atoms` is `protonated`
(PHY-16; §5.3.1 NOTE on `geometry.density`). Each atom's radius must be the one PDB2PQR itself wrote.

* **Residue names do not tell the state.** Under `--ff=CHARMM`, PDB2PQR ([Dolinsky et al. (2004)][dolinsky2004]; [Jurrus et al. (2018)][jurrus2018]) writes a histidine as `HSD`,
  `HSE` or `HSP`, an aspartate holding `HD2` as `ASPP`, and a terminus with an `NTER` or `CTER` patch.
  Its N-terminal GLU 18 on the 2WCD fragment at pH 2 is protonated and written `GLU`, holding `HE2`
  with `OE2` at 1.77 Å. A lookup by residue name alone gives `OE2` the neutral glutamate's 1.70 Å and
  leaves `GLU HE2` without a radius. **[tested: tests/tier1/density/test_density.py::test_ver49_protonated_radii_are_pdb2pqr_charmm_radii]**
* **The state patches carry the radius.** `ASPP` and `GLUP` in `data/radii/pdb2pqr_charmm.yaml` set `OD2`
  and `OE2` to 1.77 Å and the acid hydrogen to 0.2245 Å. Taking each atom from its residue's state patch
  (the table's tautomer for HIS, `ASPP` for an ASP holding `HD2`, `GLUP` for a GLU holding `HE2`) and
  from the parent residue otherwise, every atom of the fragment resolves, at pH 2 and at pH 8, to the
  radius in the PQR to 10⁻¹² nm. **[tested: tests/tier1/density/test_density.py::test_ver49_protonated_radii_are_pdb2pqr_charmm_radii]**
* **Another force field writes other hydrogen names.** PDB2PQR 3.8 under `--ff=SWANSON` writes AMBER
  hydrogen names (`H`, `HB3`, `H1`) that the CHARMM set does not hold: fourteen atoms of the fragment are
  unresolved and every heavy radius differs from CHARMM's. `PEOEPB` failed on the fragment **[verified][^wp503-plan]**. The protonated
  density is therefore refused beside a produced protonation under a `charge.forcefield` other than `CHARMM`.
* **The polar hydrogens' aliasing moves the profile by less than the contour resolves.** A polar hydrogen's
  CHARMM radius, 0.2245 Å, gives a kernel 0.0209 nm wide at sharpness 0.93, narrower than the default spacing of
  0.05 nm, so its nearest-node deposit is aliased. The 2WCD pore walked to `contour` at `grid_spacing_nm` 0.05
  and 0.025 (C12; protonated at pH 7.5 under CHARMM ([Best et al. (2012)][best2012]) and PROPKA ([Olsson et al. (2011)][olsson2011]), 54,084 atoms of which 27,228 hydrogens; as
  loaded, 26,844 atoms and none): the largest distance between the two grids' profiles is 0.0408 nm protonated
  and 0.0297 nm as loaded, an excess of 0.0110 nm against `simplify_tol_nm`'s 0.02 nm. The constriction reads
  1.609 and 1.612 nm protonated, at 157 and 165 vertices. At 0.025 nm (630 × 545 × 545 nodes) the protonated
  density took 231 s and its C12 reduction 222 s, against 17 s and 9 s at 0.05 nm; as loaded, 181 s and 209 s.
  **[tested: tests/tier2/density/test_density_2wcd.py::test_ver49_aliased_polar_hydrogens_move_the_2wcd_profile_within_the_simplify_tolerance]**

[^wp503-plan]: `records/plans/phase-5/wp5.03-protonation-before-the-density.md`, Grounding for D2 (PDB2PQR 3.8 under `--ff=SWANSON` and `PEOEPB` on `data/structures/2wcd-a-18-26.pdb`).

<!-- bibliography-refs:start -->
[best2012]: ../../docs/reference/bibliography.md#best2012
[dolinsky2004]: ../../docs/reference/bibliography.md#dolinsky2004
[jurrus2018]: ../../docs/reference/bibliography.md#jurrus2018
[olsson2011]: ../../docs/reference/bibliography.md#olsson2011
<!-- bibliography-refs:end -->
