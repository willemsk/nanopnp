The rule that a setting added later keys nothing while unset is written once.

- **Changed** (internal): a case setting added after stored keys were fixed is marked keyed-when-set
  on its schema field, and `nanopnp.io.keying` leaves it out of the case hash and the solve key while
  it holds its default, in place of the per-setting deletions of the case artefact, the model options
  and the solve provenance (§5.3.2). No stored key moves.
