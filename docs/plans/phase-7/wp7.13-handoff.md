# WP7.13 hand-off

**Step.** Implement, at the compaction checkpoint: items 1 to 6 are done and ticked; items 7 and 8 remain.

**Done.** `a400e35` feat: the mesh-error estimate (item 1); `33951d3` test: the mesh-error estimate on three exact
quantities (item 2); `185ef05` feat: mesh_error, a sweep's own output over its ladders (item 3); `a64eb4c` feat: the
members' element counts and the ladders' estimates (item 4); `3539c0d` feat: nanopnp mesh-error and
Session.mesh_error (item 5); this note's commit, docs: WP7.13 hand-off, implement checkpoint (item 6's tick).

**Measured.** On `linux-x86_64`, one thread, `tests/tier2/test_mesh_error.py`:

- (a) VER-14's flow rate on 1,936, 3,756, 7,596 and 14,114 elements: orders 3.678 and 3.461, `asymptotic`, the
  estimate 0.981 of the true error, the true error 0.816 of the bar.
- (b) VER-18 on 118, 468 and 1,864 elements: order 4.152, the factor 3, the estimate 1.000 of the true error, the
  true error 0.333 of the bar; under the default floor `floor`, 0.334 of the bar.
- (c) The layer on 536, 1,138, 2,664 and 5,988 elements: orders 3.737 and 3.367, the estimate 1.007, 0.794 of the
  bar, the true error's order 3.984, the closed form −7.085779 × 10⁻⁹ A; under the default floor one order, the
  factor 3, 0.335 of the bar.
- The three tests take about 25 s; `uv run just ledger` 49 s on four workers, 79 measurements.

**Decided.**

- The Tier 1 file is `tests/tier1/test_mesh_error_estimate.py`: two test files of one basename fail collection.
  VER-100's NOTE, Appendix A and the plan say so (Outcome under item 1).
- `MeshErrorEstimate.order` is the observed order uncapped; only Richardson's limit takes the cap. A difference of
  exactly zero is never read.
- `mesh_error` needs nothing of a model, so every model offers it; `test_ver56_each_model_provides_the_outputs_its_declaration_needs`
  lists it. `docs/guide/case-files.md` lists the word.
- `pipeline/checks.py:element_order` is new and public, for the collection's element order.
- `_mesh_errors` checks the counts' growth once per ladder, one note each, before any quantity; the quantities go
  in name order. A member of a sweep that asks `mesh_error` records `elements` from the `mesh` artefact's summary.
- `nanopnp mesh-error` takes `case`, `--store` and `--workers`, with `_common`'s; a Tier 1 test holds its flags
  off the case's fields. The table's columns are the held assignments, `quantity`, `value`, `order`, `bar`,
  `bar/|value|` and `verdict`.

**Open.** None.

**Next.** Item 7 in `docs/plans/phase-7/wp7.13-the-mesh-error-estimate.md`: add mark (d) and the command's smoke
test to `tests/tier2/test_mesh_error.py`, building the pore as `tests/tier2/test_reversal_potential.py:_case`
does, then `uv run just ledger` (about a minute) and `uv run pytest tests/tier2/test_mesh_error.py`.
