WP7.17: the close of Phase 7 (BC8; RUL-P7.1-5, RUL-P7.1-7; RUL-7.17-1 to RUL-7.17-5; REV-7.12-1, REV-7.18-3). The
[plan](../docs/plans/phase-7/wp7.17-the-close.md) records the work, and the
[Phase 7 plan](../docs/plans/phase-7/phase-7-library-foundations.md)'s *End-of-phase report* its numbers.

- **Added** (validation): `python -m nanopnp.validation.paper`, which writes the comparison's cases and sweeps of
  ClyA-AS, reads the paper's COMSOL table and the measured currents in SI and the program's sign, and writes the
  record `docs/project/paper-comparison.json`, its figure and its tables. ClyA-AS with its 50 charge frames at
  −72 e converges at 27 points of 0.05, 0.5 and 3 M by nine biases: the current and conductance within 1.2 % of the
  paper's, the transport number within 0.0019, the water flow within 1.1 %, the rectification within 1.5 %, and the
  current moves 0.003 % across three meshes, its error bar 0.009 %, verdict `no-order`. The comparison is recorded
  in bands and gates nothing.
- **Changed** (validation): a manufactured solution with a varying property takes its domain, `radius_nm` and
  `length_nm`, and its sources refuse a correction's fit outside its range or off its branch on that domain
  (VER-99's NOTE; REV-7.12-1).
- **Changed** (specification): VER-93 (c) no longer names the schema's two refusals of a field's name; VER-47's test
  stays the guard of the case file's provenance (REV-7.18-3).
- **Changed** (records): REV-7.09-1 and REV-7.15-1 to REV-7.15-3 are accepted for Phase 12 and REV-7.16-1 deferred
  to the next package that touches stage 3 (RUL-7.17-4). Two items are open for the author: the program's own ClyA
  outline refused at one histidine's registration (REV-7.17-1), and two costs over the speed-up's limit on 24 cores
  (REV-7.17-2).
