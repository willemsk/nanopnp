The 33 findings of a review of half the codebase are fixed, except one that is documented
([the review](../docs/code_reviews/pr957.md); RUL-p957-1 to RUL-p957-6).

- **Fixed**: a run records each input file as it read it. A file edited while the run solved was recorded with its new
  contents, and the next run could replace the first one's results.
- **Fixed**: an installed correction model that does not declare `use_wall` is given the wall distance. It was evaluated
  as if far from every wall, without a warning. Solves with such a model run again once.
- **Fixed**: a parallel sweep goes on when the system kills a worker, where it waited for ever. The interrupted points run
  again one at a time; one killed twice is recorded as failed (RUL-p957-2).
- **Fixed**: two programs that change one project both keep their changes, and a project file that does not read is never
  replaced by a save (RUL-p957-3).
- **Fixed**: a sweep's points can be reproduced, exported and reopened from any folder.
- **Fixed**: a project's parallel sweep saves its runs in the project, and an export of a moved project holds its result files.
- **Fixed**: the workbench's background server and *Open in Marimo* import no module from the project's folder, and another
  local program's cookie no longer locks the user out.
- **Changed**: a sweep point whose neighbour's solution is no usable start is solved again from scratch (RUL-p957-1). The
  points of a pH sweep from a protein structure run side by side.
- **Changed**: these are refused with a message (RUL-p957-6): PQR files joined without `MODEL` records; a charge edit on a
  residue that a chain holds more than once; `eof_rate` or `analyte_force` with `physics.flow: false`, which a case from
  `Case.cylinder` asks for by default; a PDB ensemble whose models hold different atoms; and a project whose item names lead
  out of its folder.
- **Changed**: a run whose name holds a character such as `/` or `:` gets a new folder name.
- **Changed**: the fields and section currents of a finished run that keeps no copy of a correction file its case names by
  path are refused if that file has changed since. They were computed with the new coefficients, without a message.
- **Changed**: a measured file with a quote that does not close in its cell is refused, naming the line.
- **Changed**: `ProjectResults.write` refuses results that changed since the caller read or wrote them; `ProjectResults.changing`
  holds the project over a read and a write. `Problem.item` and `Problem.suite` can be None. `ProjectFolder.write` is removed.
  `nanopnp.pipeline.run.WORKSPACE_DIRNAME` moved to `nanopnp.io.store`.
- **Added**: `nanopnp project adopt-runs` and `Project.runs.adopt` move the runs an earlier parallel sweep left in `store/runs`
  into the project (RUL-p957-5).
- **Added**: `Project.discard`, `ProjectRuns.strays`, `AdoptedRuns`, `WorkerKilledError`, `ProjectBusyError`,
  `StoreUsage.scratch_bytes`; `nanopnp store prune` counts and removes the scratch files that killed runs left.
