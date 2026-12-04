WP7.13: the mesh-error estimate (FR-46; NUM-32; VER-100; RUL-7.13-1, RUL-7.13-2; REV-286). The
[plan](../docs/plans/phase-7/wp7.13-the-mesh-error-estimate.md) records the work.

- **Added** (command): `nanopnp mesh-error <case>` and `Session.mesh_error(case, meshes=4, ratio=1.5)` solve a case on
  its own mesh and on three finer ones and print each reported number with the order at which it converges, an
  error bar and a verdict. The value reported stays the case mesh's. It costs eight to twelve runs of the case.
- **Added** (output): `mesh_error`, a sweep's own output as `reversal_crossing` is: a sweep over
  `numerics.mesh.size_scale` with three values or more writes each quantity's estimate on each ladder into its
  dataset's `mesh_error`, with `mesh_error_notes`. A single run asking for it, or a sweep with no ladder, is refused.
  A sweep member that asks for it records its mesh's element count.
- **Added** (verification): VER-100 proves the bar against the true error on VER-14's flow rate, VER-18's
  manufactured solution, VER-17's pore and a new exact current, a Gouy–Chapman layer between coaxial electrodes
  that converges at fourth order. The ledger records its orders and its errors over the bar.
- **Fixed** (numerics): REV-286. Netgen meshes a wall layer at a fifth of the Debye length, at 1 M and at 5 M, with
  every gate passing; the trial is in the knowledge base. No stored key or result moves.
