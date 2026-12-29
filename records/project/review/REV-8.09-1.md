---
id: REV-8.09-1
title: A moved project's solved run draws no field on the mesh
area: interface
severity: low
status: fixed
ruling: 'a finding of WP8.09''s measures outside Meso, deferred to WP8.12, which moves Analysis into a plugin (RUL-P8.3-4); fixed in WP8.12 (item 1): `Project.results.fields` writes a run''s fields from the project''s store first, and the new Analysis reads through it'
---

# REV-8.09-1: A moved project's solved run draws no field on the mesh

*Area:* interface. *Severity:* low. *Found:* WP8.09's measures, while `ChargeRequest` was given the project's
store (`test_meso_charge.py::test_ver60_a_moved_projects_deployed_charge_is_read_from_its_own_store`).

A run record names the store it was written into. A project moved or copied since keeps its store under its new
folder, but the record still names the old one. Meso's deployed charge (`gui/render.py:ChargeRequest.store`)
and a solve served to a study (`gui/web/runs.py`) read the project's own store first. Analysis's drawings do not:
`render.py:_state_path`, which `render` and `render_fields` call, reads the store the record names alone, and
`RenderRequest` and `FieldsRequest` carry no store. A moved project's solved run then says the state "has been
removed", and its field is not drawn on the mesh.

The fix gives `RenderRequest` and `FieldsRequest` the project's store and reads it before the named one, as
`_recorded_artefact` does, in `_state_path` and in what `restore` and `RunData.write_fields` read, with a test that
moves a solved project as the charge's test does. It reaches the library's run reader, beyond a small edit.

*Recommendation:* WP8.12, which moves Analysis into a plugin and serves these drawings, reads the project's store
first and adds the moved project's test.

**Fixed** in WP8.12's item 1. `Project.results.fields(run)` writes a run's fields file from the project's store
first and else from the store its record names; `Project.results.definitions` and `values`, and
`AnalysisModel.fields(run, write=True)`, which the rebuilt workbench's Analysis reads through, call it.
`test_project_results.py::test_ver112_e_a_moved_project_reads_its_runs_fields_from_its_own_store` moves a solved
project and evaluates a definition over its run. Today's Analysis screen keeps its own render requests, which read
the store the record names, until WP8.13 removes it with the classic workbench. REV-8.12-1 holds the move of a
run whose inputs were copied into the project.
