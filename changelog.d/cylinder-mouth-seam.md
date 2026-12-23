A cylindrical pore's electrodes lie on its reservoirs' far edges alone, never across its mouth (FR-09).

- **Fixed**: about one built-in cylinder in four, by its radius, membrane thickness and reservoir radius, had its cis
  mouth named as the cis electrode as well, because the mouth's height rounded just past the membrane's face. The run
  passed every gate with a wrong current: 126.3 pA for one charged pore of 1.95 nm radius, where 105.3 pA is
  right. An affected run's manifest records, under the region's `edge_counts`, one `interface` edge in place of two
  and two `cis` edges in place of one. Run such a case again, and make again any mesh file exported from it.
- **Changed**: every built-in cylinder is built and solved again when next asked for, because its stored key moved.
  Runs already finished keep the numbers they recorded. `nanopnp reproduce` reports a cylinder run made before this
  change as not reproduced, because its stage keys moved: where the lines it lists are all `artefacts.` keys, the
  numbers agree and the run was right.
- **Changed**: a cylinder with an edge whose name does not fit the faces beside it is refused, naming the edge.
