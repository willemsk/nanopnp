---
type: Ruling Record
title: "8.2 p759: Each stage's manifest record, agreed 6 December 2026"
description: "Records the author's rulings at the chore of pull request 759: each stage of the pipeline states the fields it records in the run's manifest, as an optional member of the stage, and the manifest places them; and a stage of one's own, of either door, named with a manifest group at its registration, has its artefact's summary filed in that group under stages and its name."
---

#### 8.2 p759: Each stage's manifest record, agreed 6 December 2026

The author's rulings on 6 December 2026, given at `/np-chore` on branch `claude/adoring-gates-3vgei6`. An
earlier architecture survey of the case and pipeline modules (`/supermatt:improve-architecture`) found that the
run code picked each stage's manifest record out of the stage's summary by name. It held tables of summary keys
for five stages, and read seven fields of the solve's and the extraction's summaries back out, which those stages
wrote only to be read there. Those names were known to the stage that wrote them and to the run code, and to no
interface, so a new manifest field meant editing the stage, the run code and the manifest's assembly, whose
signature took about thirty keyword arguments. The author chose to build the change serially. Asked where a
stage's record lives, the author chose an optional member of the stage, as the stage's deviations already work.
Asked whether a stage of one's own may record into the manifest's groups, the author chose to open it, against
the recommendation to keep the groups to the pipeline's stages. Asked how such a stage records, as it is a plain
function and not a stage object, the author asked whether a second form, a record function, would put the record
in the workbench. Neither form would: the workbench has no view of the manifest's groups today. The author then
chose one keyword at registration.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p759-1 | **Each stage of the pipeline states the fields it records in the manifest, read from its own artefact, as the optional member `RecordsManifest.manifest_record(inputs)`.** The manifest decides where each field sits, and how it records one no stage filled: as not run, as null or by leaving it out, as before. One stage fills each field | The run code gathers the records and keeps no table of summary keys; `io.manifest.build` takes them as one `records` argument. A new manifest field of a stage is an edit of that stage and of the manifest's group, not of the run code. A second stage filling a field is refused. The manifests a run writes are unchanged | §5.3.3 NOTE (each stage's record) and §5.5 NOTE (optional members), in this commit |
| RUL-p759-2 | **A stage of one's own, installed or a session's, registered with `manifest_group` has its artefact's summary filed in that manifest group under `stages` and its name.** The group is one of Geometry and mesh, Charge, Materials, Solver and Stabilisation; another is refused at registration. The stage writes none of the pipeline's own fields | `Registrar.stage` and `Session.register_stage` take the keyword, an addition to the extension interface that moves no version (RUL-7.07-3). A stage's name is unique, so two never file under one name. A run with no such stage records no `stages` key. The workbench shows the record nowhere, as it shows no manifest group; a view of the groups is a later package's | §5.3.3 NOTE (each stage's record) and §5.5's paragraph on an installed package's stage, in this commit |
