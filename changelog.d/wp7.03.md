WP7.03: the run record and the quantity catalogue; tag `v0.8.0-alpha.3` once merged (FR-25; IF-02; VER-89;
VER-90; §8.2.50 AZ5; RUL-7.03-1). The
[plan](../docs/plans/phase-7/wp7.03-the-run-record-and-the-quantity-catalogue.md) records the work.

- **Changed** (breaking; §8.2.50 AZ5): a run's record, `run.json`, has one type, `nanopnp.io.runs.RunRecord`, under
  the schema `nanopnp/run/v0.8`, and one reader, `read_record`, and one writer, `write_record`. Its keys on disk
  are those of `v0.7` but `schema`. `RunResult.record()` and `Session.read(...).record` give a `RunRecord`, where
  they gave a mapping; its `document()` gives the plain data. A script that read the record as a plain table reads
  its named fields, or `document()`, instead.
- **Changed** (breaking; §8.2.50 AZ5): a record that `v0.7` or an earlier version wrote, `nanopnp/run/v0.5`, is
  refused with a `RunRecordError`, exit `3`, which names the schema found and the one read; nothing converts it. A
  project of `v0.7` opens with its models and studies, and each study lists no runs until it runs again, in
  seconds where the store still holds its results. Migration: run the case again. `nanopnp inspect` still lists
  such a record key by key, and `--json` prints it as written; comparing two run directories refuses one of
  another schema.
- **Changed** (RUL-7.03-1): the store's clean-up and a project's export treat an earlier version's runs as
  absent. `Project.clean_store()` keeps nothing that only such a record names, so it removes those results unless
  the study runs again first; the export copies no folder of such a run. No folder is removed.
- **Changed** (exit status, IF-02): `nanopnp reproduce` on a folder that holds no `run.json` exits `3`, as for a
  file a user gave, where it exited `4`.
- **Changed** (code): `StageRecord` and the new `ArtefactRef` are frozen Pydantic models of `nanopnp.io.runs`,
  built by keyword; `nanopnp.pipeline.run` still exports `StageRecord`. A stage's or an artefact's schema is
  `schema_`, where it was `schema`, which on a Pydantic model names Pydantic's own method; `summary()`, `document()`
  and the file keep the key `schema`. `RUN_SCHEMA` and `RUN_RECORD_FILENAME` move from `nanopnp.io.manifest` to
  `nanopnp.io.runs`, and `nanopnp.pipeline.run` still exports both.
- **Changed** (code; VER-90): the units of the quantities by key suffix, their display units and the solved
  fields' names are one catalogue, `nanopnp.core.quantities`. `DISPLAY` and `Display` move there from
  `nanopnp.plot.data`, which still exports them; `post.fields.FIELD_ALIASES`, `plot.data.QOI_UNITS`,
  `io.variables.SUFFIX_UNITS` and the units of `validation.comsol` are read from it, and
  `gui.web.study_tools.QUANTITY_UNITS` is removed. No shipped quantity's unit, label or table row changes.
- **Added** (VER-89): a Tier 1 guard holds the reader to its refusals, a written record to reading back equal, and
  every other use of the record's file name to testing, listing, timing or naming the file.
