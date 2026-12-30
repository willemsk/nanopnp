---
type: Specification
title: "5.3.3 Provenance manifest"
description: "Specifies the provenance manifest emitted with every result, sufficient alone to reconstruct the run, and the run directory naming."
---

#### 5.3.3 Provenance manifest

Emitted with every result artefact (FR-25, IF-08) and sufficient alone to reconstruct the run
(QR-08). The run directory holding it is `runs/<name>-<short hash>`, or
`runs/<name>-upto-<stage>-<short hash>` for a walk stopped early (in a project, `runs/<study>/<short
key>`, §5.3.5), where `<name>` is one folder's name whatever the case's `name:` holds, each character that a path
or a file system reads otherwise replaced by `_`, the hash covering the case
hash and the sha256 of every recorded input file, and the Inputs group's `extensions` where it lists one,
so an input regenerated at the same path, or an extension of another version or code, yields a
new directory rather than overwriting the earlier run. The directory's `case.yaml` is the source
case file's bytes, verbatim; for a study (§5.3.1 NOTE on `models:`) it is the one complete case the study
resolved to, which holds no `models:` and runs as it is, and the manifest's model files and overrides
record what it was resolved from. In an export's copy, each input under the project's folder is named at its place
in the copy, in `case.yaml` and in the case the manifest embeds alike (§5.3.5).

| Field group | Contents |
|---|---|
| Inputs | Content hash of every input file and every upstream artefact, each file's taken just before the stage that reads it, or at the start of the run where the case's resolution reads it. A case held in memory, a sweep's member among them, that was given a folder to read its relative paths against adds that folder as `base`, and a reopened or reproduced run reads them there (QR-08). A case that names a model (§5.3.1 NOTE on `models:`) adds the files it names, `models.molecular`, `models.continuum` and `models.physics`, to the input files, each by path and content hash, and `overrides`: every value the study sets in a named model's keys, by dotted path, as `{model: <the model's value>, study: <the study's>}`; a case that names no model has no `overrides` key (FR-39, FR-25). A case that defines `variables:` (§5.3.1 NOTE on `variables:`) adds `variables`: `definitions`, each name's definition as written with its resolved `value` in the declared `unit`, and `fields`, each field written as an expression, by dotted path, as `{expression: <text>, value: <number>}`; a case that defines none has no `variables` key (FR-39, FR-25). A case that selects an installed package's registration (§5.5's NOTE on an installed package) adds `extensions`: each such registration's `kind`, `name`, `package`, `version` and `digest`, the sha256 of the code it was handed, sorted by kind and name; that list keys the run's solve and a generated mesh's recipe takes its mesher's record. Each stage an installed package adds that the walk took is listed with them, of kind `stage`, and keys the run directory and not the solve (§5.5). The whole list keys the run directory. A run that uses none has no `extensions` key, and no key of its run moves (FR-25, QR-08) |
| Environment | Package version, version of every library in §2.6, Python version, operating system |
| Geometry and mesh | Mesh hash, element counts, quality statistics, size-field settings. A generated mesh's sizing carries this run's Debye length and NUM-30 ratios; a generated mesh named by its store hash keeps the sizing it was made with, and this run's own Debye lengths sit beside it as `run_debye` (REV-192) |
| Charge | Q_net, force field, pH, titration method, conservation residual; with `charge.edits`, the variant's own record `variant_of`: its parent's protonation key, the edits, each residue that differs from the parent with its charges before and after, and `Q_net` of both. An edit is configuration and never a deviation (FR-38; §8.2.31 AG11) |
| Materials | Correction model names, version of each parameter data file, clamp activations |
| Solver | Physics model; `terms`, each term the built model assembles, in its order, as `{name, clause, verified_by}`, `verified_by` the analytic case the term states or `unverified` where it states none, and a not-run record where no model was built (FR-45); element orders and `log_variables`, the ions' unknown (NUM-02), both as solved and not as the case leaves them unset, continuation rungs, nonlinear and linear settings, iteration counts, and `threads`: the linear-algebra thread count the solve ran with (`OPENBLAS_NUM_THREADS`), or none where nothing pinned it and the libraries chose their own. The run record states the same count, and each converged field's norm, gradient norm and integral (§5.3.2's NOTE on QR-08). The count is a record and keys no result: a stored solve is reused at any count and keeps the count it was solved with, and two machines' solves of one key may differ at rounding (FR-25; §8.2.42 AR3) |
| Stabilisation | The stabilisation mode that produced the number, its tuning parameters and the provenance of each, and — where a mode is active — its own contribution to the current and the largest cell Péclet number per species (§6.4, NUM-12, NUM-13) |
| Deviations | Every switch set away from the validated default, including `dielectric_gradient_forces` (PHY-23) |

NOTE (each stage's record; FR-25; RUL-p759-1, RUL-p759-2): each stage of the pipeline states the fields it records in these groups,
read from its own artefact, as its optional member `manifest_record` (§5.5); the manifest decides where each
field sits and how it records one no stage filled: as not run, as null or by leaving it out, as before. One
stage fills each field, and a second that fills it is refused. A stage of one's own, of either door, registered with `manifest_group` has its artefact's summary
filed in that group under `stages`, by its name, beside a not-run record where the group's own stages did not
run; a group no such stage names has no `stages` key, so a run without one records what it recorded before.

NOTE (a composed model's record; FR-25, FR-40; RUL-8.18-1; VER-127): `solver.terms` lists a composed model's terms in force
as it lists any other's. The solve contributes one deviation under `physics.terms`, which names the terms that the case
leaves out of its base and the terms it adds; a list equal to the base's own contributes none. The run's extensions name
the registration of each added term, with its package, version and digest, which keys the solve. A term that the base
holds already is the base's, though a package registers it singly too.

NOTE (the run record; §8.2.50 AZ5; §8.2.53 BC20; RUL-7.03-1; WP7.03): the run directory's `run.json` is a
typed record, `nanopnp/run/v0.8`, written in the canonical encoding of §5.3.2 by one writer and read by one
reader, which every other reader of the program goes through. It holds the case's and the manifest's hashes, the
run directory, its store, each stage's record (name, number, schema, key, whether it came from the store, its
time), each artefact's schema and key, the scalar quantities, the converged fields' norms, the result files and
the thread count. The reader checks the record's schema identifier before anything else and refuses any other,
an earlier version's among them, naming the schema found, the one it reads and the `CHANGELOG.md` entry, with
the remedy to run the case again; it converts nothing, and none is converted before v1.0. The record is no
stage's input and keys nothing, so a study run again lands in the folder of its earlier run and writes over its
record. Such a run takes its stages from the store, and their recorded times are the look-ups'. Its record
therefore holds, as `built_seconds` of each stage that came from the store, the time the record it writes over held
for building the stage of the same name and key, and none where that record holds no such stage or does not stand
(FR-25; WP8.29; VER-123), so that a sweep's time estimate (§5.3.4) and a study's *Before the run* keep their basis. A
record without the key reads as one that holds no such time. `nanopnp inspect` alone lists a record of another schema, key by key (IF-02's NOTE on reading).

NOTE (the solved-fields file; §8.2.50 AZ5; RUL-7.04-1; WP7.04): the library writes a run's solved fields,
when asked, to `fields.npz` in the run directory, under `nanopnp/solved-fields/v0.10`: a header in the
canonical encoding of §5.3.2, which holds the schema, the solve's hash, the model, each field's domain,
element order and NUM-02 branch, the pressure's mark `osmotic_Pa_m3_mol`, each species' bulk value, the pore wall's extent and, for a model that solves
transport, each species' current into the wall, `wall_current_A` (§3.1's NOTE on a definition over a solved run;
RUL-7.11-2), beside the node
coordinates, the cells of six or ten nodes and the nodal values in SI (§3.1's NOTE on a field read
between its nodes). The reader refuses a file with no header or of another schema, naming the file and
the schema it reads; it converts nothing, and a file of another schema, or of another solve than the
run's, or a transport model's file without `wall_current_A`, is written again. The walk writes none, as it writes no field export nobody asked for (§5.3.1's
NOTE on `outputs:`). The file is no stage's input and keys nothing, and the run record does not list it.
