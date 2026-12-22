What makes two cases the same, or a finished run readable, is checked where it was assumed
([the review](../docs/code_reviews/pr973.md), CR-39 to CR-43 and CR-59 to CR-61; RUL-p976-1).

- **Changed**: `nanopnp validate case-hash` gives other hashes than before. The hash now covers the sizes of an idealised
  pore and the contents of a correction file given by its path, and leaves out the revision of this program's solver.
  A reference set stays valid when the solver changes, and none is accepted for an idealised pore of another size.
- **Changed**: `nanopnp validate compare` refuses a field whose probe points all lie on the axis. Its main error was
  reported as 0, whatever the fields held.
- **Changed**: a finished run whose case names a correction file by its path is refused if the store no longer holds the
  record of that file. The fields and currents were computed with the file as it is now, without a message.
- **Fixed**: a damaged reference file is refused by its name, where it was reported as an internal error.
- **Added**: `nanopnp.post.export.check_recorded` and `nanopnp.solve.state.LostRecordError`.
