A cylindrical pore's electrodes lie on its reservoirs' far edges alone, never across its mouth (FR-09).

- **Fixed**: about one built-in cylinder in four, by its radius and membrane thickness, had a mouth named as an
  electrode as well, because the mouth's height rounded just past the membrane's face. Most often it was the cis mouth,
  sometimes both, and rarely the trans mouth alone. The run passed every gate with a wrong current: 126.3 pA for one
  charged pore of 1.95 nm radius, where 105.3 pA is right. A right run's manifest records two `interface` edges under
  the region's `edge_counts`; an affected one records one, or none. Run such a case again, and make again any mesh file
  exported from it.
- **Changed**: every built-in cylinder is built and solved again when next asked for, because its stored key moved.
  Runs already finished keep the numbers they recorded. `nanopnp reproduce` reports a cylinder run made before this
  change as not reproduced, because its stage keys moved: where the lines it lists are all `artefacts.` keys, the
  numbers agree and the run was right. For an affected run it stops and says that the generated mesh has moved.
- **Changed**: a cylinder with an edge whose name does not fit the faces beside it is refused, naming the edge.
