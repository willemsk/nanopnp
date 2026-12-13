---
id: REV-8.09-1
title: A moved project's solved run draws no field on the mesh
area: interface
severity: low
status: deferred
ruling: 'a finding of WP8.09''s measures outside Meso, deferred to WP8.12, which moves Analysis into a plugin (RUL-P8.3-4)'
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
