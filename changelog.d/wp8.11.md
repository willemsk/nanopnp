WP8.11: the results file, a library package with no screen (FR-32; §5.3.5; §3.1's NOTE on a definition over a
solved run; QR-13; VER-109; WB-54, WB-58, WB-60; RUL-P7.1-1, RUL-P8.3-4, RUL-8.11-1; REV-268 in part). The
[plan](../docs/plans/phase-8/wp8.11-the-results-file.md) records the work.

- **Added**: `results.yaml` under `nanopnp/results/v0.9` beside a project's file, and its facade `Project.results`
  (`ProjectResults`): the data a project's results show (a run, following its study's newest that reached its
  results or named by its folder, a sweep, two runs compared, a revolution), the user's constants and
  expressions with the library's names listed, probes, cuts, the quantities in order and map groups. `read`,
  `write` (only once the text reads back equal, and never over a file its reader refuses), `set_definition`,
  `runs_of`, `problems`, `definitions(run)` and `values(entry, name, r_nm, z_nm)`, which evaluates a definition at
  points for each run of an entry. A definition a run refuses is reported by name, and the others still evaluate.
  `problems` names a run entry whose study the project does not hold.
- **Added**: `ProjectRuns.newest_first`, a study's runs by their record's time; the Study and Analysis screens use
  it. `post.definitions.check_written` and `reads`.
- **Changed**: the first read of a project's results moves its comparisons into the file, each as a comparison
  entry and a map group, and removes their files; opening a project moves nothing, and today's Comparison screen
  stays until the classic workbench leaves. A new project has no `comparisons/` folder. An export copies
  `results.yaml` and keeps each run record's time, so a study's newest run is the same in the copy.
