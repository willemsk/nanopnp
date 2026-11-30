WP6.18: the flow in 3D; tag `v0.7.0-alpha.18` once merged (CON-01; PHY-08; NUM-17; NUM-22; NUM-26; NUM-27; VER-86;
VER-87; RUL-P6.19-1; RUL-P6.19-3; RUL-6.18-1). The [plan](../docs/plans/phase-6/wp6.18-the-flow-in-3d.md) records
the work. No file under `src/` changes, and no stored number moves; a user sees no 3D (N4).

- **Added** (Tier 2, VER-86): VER-14's Rice and Whitehead profile on a tetrahedral tube 2 nm in radius and 0.5 nm
  long, the double layer and the Stokes flow solved under the planar 3D measure by VER-14's own builder: the axial
  velocity along eight directions within 10⁻³ of the closed form, at 4.1 × 10⁻⁵ with `λ_D` 2 nm and 1.7 × 10⁻⁴
  with 0.2 nm.
- **Added** (Tier 2, VER-87): `pnp-ns` at 1 M and 25 mV on the small charged pore's 3D mesh, under NUM-22's solver
  and NUM-17's gates, against the same problem solved axisymmetrically: the total current and each ion's current
  within 1 % and the flow rate within 2 % with 0.5 nm on the wall, on every push, at 0.35 % and 0.71 % at worst;
  within 0.5 % and 1 % with 0.25 nm, under `slow`, at 0.12 % and 0.14 %. NUM-26's two routes agree within
  3 × 10⁻¹⁵ in 3D.
- **Changed** (tests): `tests/tier2/test_electroosmosis.py`'s Stokes builder, `stokes_flow`, takes the mesh, the
  measure and the velocity space; VER-14's and VER-15's assertions are unchanged.
