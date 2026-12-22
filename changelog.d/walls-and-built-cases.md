Two points that the reviews of the second codebase review's fixes left open (RUL-p979-1, RUL-p979-2; REV-p974-1, REV-p976-1).

- **Changed**: a supplied mesh is refused if an edge around its fluid is in a group mapped to `interface` or
  `membrane_outer`. No boundary condition is set on these names, so the solver left the edge open without a message. Map the
  group to the surface it lies on, such as `wall`.
- **Changed**: `nanopnp validate case-hash` gives other hashes for a case that builds its mesh from an outline or a structure.
  The hash now covers its membrane, its reservoir and what the outline or structure file holds. A reference set made for one
  membrane was accepted for another. The hashes of cases that supply a mesh do not change.
