---
id: REV-8.12-1
title: A moved project's run cannot restore its fields where its inputs were copied in
area: interface
severity: low
status: open
ruling: 'none; found at WP8.12''s item 1 while REV-8.09-1''s test moved a solved project; it reaches the pipeline''s run reader and the export, beyond a small edit'
---

# REV-8.12-1: A moved project's run cannot restore its fields where its inputs were copied in

*Area:* interface. *Severity:* low. *Found:* WP8.12's item 1, writing
`test_project_results.py::test_ver112_e_a_moved_project_reads_its_runs_fields_from_its_own_store`.

A run's `case.yaml` and its manifest name each input by its absolute path at the time of the solve, such as
`<project>/inputs/pore.vol` for a mesh copied into the project. `pipeline/run.py:open_run` resolves that case
again before it restores the solve, and `pipeline/case.py:resolve` refuses an input that is not at its path. Once
a project is moved, or exported and its original removed, a run whose inputs were copied into the project cannot
write its fields file: `Project.results.fields` reads the project's own store (REV-8.09-1's fix) and then fails on
the mesh's old path. A run whose inputs are linked outside the project is unaffected, as the test shows. The
export copies each run's `case.yaml` unchanged, so an exported copy also depends on the original's inputs.

*Recommendation:* the run reader maps an input path under the project folder the record names (its `directory`
less the run's place in the project) onto the project's folder before it resolves the case, and the export
rewrites the copied case's paths the same way, with a test that moves a project whose mesh was copied in. Put it
to the author with WP8.12's review, for WP8.16 or a chore.
