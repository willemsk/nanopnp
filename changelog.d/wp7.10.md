WP7.10: unequal reservoirs (FR-48; PHY-09; NUM-18; NUM-26; NUM-27; VER-95; RUL-7.10-1 to RUL-7.10-3). The
[plan](../docs/plans/phase-7/wp7.10-unequal-reservoirs.md) records the work.

- **Added** (schema): `electrolyte.trans_concentration_M`, none by default, gives the trans reservoir its own bulk
  concentration; `concentration_M` stays cis's. Set, it is a deviation in the manifest and enters the case hash;
  unset, it moves no hash and no stored key. The bias is then applied between Ag/AgCl electrodes, so the
  solutions differ by the cis-referenced bias plus `V_T ln(c_trans/c_cis)`. It is refused where it is not positive
  and finite, equals `concentration_M`, sits beside `pb`, `pb-linear` or `poisson`, or sits beside an electrolyte
  with no species `Cl-`. The continuation ladder carries both reservoirs.
- **Added** (outputs): `reversal_potential` searches the bias at which no current flows from a run's converged
  state, in three to ten further solves near it and at most 20, steps capped at 25 mV, and records `reversal_potential_V`, `electrode_offset_V` and
  `reversal_search`. `reversal_crossing` reads it from a sweep's members into the dataset's `reversal`. Each needs
  differing reservoirs. `slope_conductance` records the slope of current against bias, `slope_conductance_S` and
  `slope_step_V`, on any run that solves transport. VER-95 checks the first against Planck's closed form for an
  uncharged pore.
- **Changed** (outputs): where the reservoirs differ, `conductance_S` is `null`, the transport number is reported at
  zero bias and is `null` where the total is at most 10⁻³ of the summed species currents, as near the reversal
  potential, and NUM-26's route check is relative to the larger of the total and the largest species current.
  Equal reservoirs keep today's quantities.
- **Changed** (figures): where the reservoirs differ, a concentration drawn relative to its bulk reads each reservoir
  against its own, trans's below the membrane's mid-plane; the fields record `trans_bulk_mol_m3` beside
  `bulk_mol_m3`.
- **Changed** (sweeps): a sweep asking for `rectification` whose case asks for no `current` is refused at plan time,
  naming `outputs`, as one asking for `reversal_crossing` is; before, every member ran and each pair got a note.
