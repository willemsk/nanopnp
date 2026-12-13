Each stage states its own record in the run's manifest, and a stage of one's own can be recorded there.

- **Added**: `manifest_group` on `Registrar.stage` and `Session.register_stage`. A stage of one's
  own registered with it has its artefact's summary filed in that manifest group under `stages` and
  its name (§5.3.3, §5.5). A manifest without such a stage is unchanged.
- **Changed** (internal): each stage of the pipeline states the fields it records in the manifest,
  through the optional member `RecordsManifest.manifest_record`, in place of the run's tables of
  summary keys; `io.manifest.build` takes them as one `records` argument in place of seventeen
  keyword arguments. The manifests a run writes are otherwise unchanged.
