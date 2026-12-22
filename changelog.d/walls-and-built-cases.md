Two points that the reviews of the second codebase review's fixes left open (RUL-p979-1, RUL-p979-2; REV-p974-1, REV-p976-1).

- **Changed**: a supplied mesh is refused if an edge around its fluid is in a group mapped to `interface` or
  `membrane_outer`. No boundary condition is set on these names, so the solver left the edge open without a message. Give
  these edges a group of their own and map it to the surface they lie on, such as `wall`.
- **Changed**: a run that finished on such a mesh, or on one with an unnamed edge around its fluid, still opens, with a
  warning that names the edges.
- **Changed**: `nanopnp validate case-hash` gives other hashes for a case that builds its mesh from an outline or a structure.
  The hash now covers its membrane, its reservoir and what the outline or structure file holds. A reference set made for one
  membrane was accepted for another. The hashes of cases that supply a mesh do not change.
