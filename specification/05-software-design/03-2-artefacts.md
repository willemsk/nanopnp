---
type: Specification
title: "5.3.2 Artefacts and interchange formats"
description: "Lists the artefact each stage emits and its format, native or interchange."
---

#### 5.3.2 Artefacts and interchange formats

| Stage | Artefact | Format |
|---|---|---|
| 1 | Aligned ensemble: coordinates in nm, atom table (element, name, residue name, number and insertion code, chain) and axis-transform record | Native `.npz` (float32 coordinates) with its header record; exported as a PDB topology with a DCD trajectory (IF-04; WP18): a trajectory file carries no atom table and no gate record |
| 2, 3 | Density map (3D, float32), and the reduced (r, z) mean with its Cₙ-averaged and raw azimuthal variance | Native `.npz` with its header record; exported to, and read from, OpenDX or CCP4 via GridDataFormats (LGPL), with CCP4 read by gemmi (IF-05), the (r, z) grids as `RadialGrid`s with a singleton axis (WP19) |
| 7 | Protonation: the per-frame atom table (identity, coordinates in nm in stage 1's frame, charge, radius), `Q_net`, and each titratable residue's charge, PROPKA pKa, histidine tautomer and any unapplied state, per frame | Native `.npz` with its header record; exported as a PQR in ångströms, one `MODEL` per frame where there is more than one. Produced, it is keyed on the stage-1 key and the protonation parameters, among them the PDB2PQR argument list, and each frame is also stored under its own key, the digest of the heavy-atom PDB PDB2PQR is given, so a changed frame selection re-protonates only the new frames; the PDB2PQR and PROPKA versions are recorded beside the key. Supplied, it is keyed on the file's contents and, beside `structure:`, the stage-1 key (WP27) |
| 7 | ρ_pore, dielectric and exclusion fields | OpenDX or CCP4 via GridDataFormats (LGPL), with CCP4 read by gemmi (IF-05). Keyed on each field's grid digest and physical declarations, on the mesh, and on what its gates are evaluated at: the element order of the conservation quadrature and, with a dielectric field, the names of the solid materials its per-material means are classified by. A deposited charge (PHY-16 NOTE on the deposition) is two entries. Its lattice is `nanopnp/charge-grid/v0.5`, keyed on the protonation artefact, `charge.smearing`'s sharpness and spacing, the patch half-width, the frame shift and the kernel, and not on the mesh, so a mesh-convergence sweep re-deposits without re-summing. Stage 7's artefact adds the protonation and lattice keys to its inputs and the deposit's element order and per-plane weight to its gates. Its payload is the `nanopnp/field/v0.5` document and its `.npz` lattice, which read back through `inputs.charge`, and the element-wise coefficients with a digest of the element geometry they belong to, which no other mesh is given (WP28). Stage 7's artefact is `nanopnp/fields/v0.5` and its lattice `nanopnp/charge-grid/v0.5`: their `v1` payload and summaries recorded wall-clock seconds, and an entry served from the store carries its summary into the manifest unchanged, so a changed summary contract is a changed schema version, as a changed payload contract is (WP32, VER-23) |
| 4 | Conditioned polyline | `nanopnp/profile/v0.5` YAML: the vertex table with its provenance block (§5.2.1). The conditioning and gate record is in the artefact's summary (WP20) |
| 5 | Tagged (r, z) region | `nanopnp/region/v0.5` YAML: a declarative record of the model-frame profile, the membrane with its derived inner edge, the reservoir and the tag counts, from which the OCC region is rebuilt deterministically (WP21): a record hashes by content, where a BRep's bytes need not be stable |
| 6 | Mesh | Gmsh MSH 4.1 archival, any meshio (MIT) format on read (IF-06). A supplied mesh is keyed on its canonical contents; one named by its store hash (`inputs.mesh.artefact`) is the stored stage-6 artefact itself, and keeps its key; a generated one on its recipe, the stage-5 key and the resolved size fields, with its content hash recorded beside the key (WP21) |
| 8 | Resolved material coefficient set | Correction file references and evaluated parameters |
| 9 | Resolved case document | YAML, schema `nanopnp/case/v0.10` |
| 10 | Field set, iteration history | XDMF with HDF5 heavy data (IF-07) |
| 11, 12 | Scalar QoIs, profiles, field export, run record, manifest | Result store record, manifest |
| — (a model, §5.3.1) | Molecular, continuum and physics model: the keys of one kind that a study names in `models:`, and the model's `exposes:` | YAML, schemas `nanopnp/molecular-model/v0.6`, `nanopnp/continuum-model/v0.6` and `nanopnp/physics-model/v0.10`; read, never written by the pipeline, and recorded in the manifest by content hash |
| — (a sweep, §5.3.4) | Collected dataset over the members of a sweep | Result store record, schema `nanopnp/sweep/v0.5` |

Every artefact carries a content hash over a canonical serialisation of its payload and the
parameters that produced it. The hash is the cache key: a stage whose input hashes and parameters
are unchanged is not recomputed, and a hand-substituted artefact registers as a changed input.
MSH 4.1 is archival because it is the only format in the toolchain carrying physical-group tags,
higher-order elements and mixed element types without loss.

NOTE (canonical serialisation): the hash is taken over the *validated* artefact payload and the
producing parameters, not over their file text. Mappings are serialised with sorted keys, sequence
order is preserved as meaning, floats are encoded by `float.hex()` with `-0.0` normalised to `0.0`,
arrays by dtype, shape and a digest of their contiguous bytes, and input files by the digest of
their contents rather than by their path. Wall-clock fields such as `created_at` are recorded beside
the hash and excluded from it, so that re-running a case reproduces the hash. A stored hash is
re-computed on load as a cross-check: a mismatch means the artefact was edited by hand, which FR-27
permits, and is recorded in the manifest as a substituted input rather than aborting the run. This
encoding is also the on-disk form of the manifest and the run record of §5.3.3, which are written
through it so that the file a reader sees and the bytes that were hashed cannot disagree; a decoder
for the float encoding SHALL therefore exist beside it, because a consumer comparing recorded
numbers against live ones otherwise compares two encodings and reads a present number as a missing
one.

NOTE (settings keyed only when set; RUL-p753-1 to RUL-p753-3): a case setting added after stored keys
were fixed is marked *keyed when set* on its schema field (`nanopnp.io.keying`), and its schema default
is the value a case that never sets it holds. While a marked setting holds its default, it SHALL be
left out of the case artefact's parameters and of the solve key, its provenance and `model_options`
both, so that a case written before the setting existed keeps every key; at any other value it enters
both. A marked setting under an absent optional block is left out of nothing. The one exception is
`boundary_conditions.wall_charge_C_m2`, which the case hash held before this rule: it stays in the case
artefact's parameters at its default and is left out of the solve key alone. The exception is closed,
and a setting marked later follows the rule. Where a setting's NOTE in §5.3.1 (NUM-02's among them)
says how it is keyed, it states this rule, or a part of it, for that setting.

NOTE (workspace locality): a run given an artefact store SHALL write every file it produces inside
that store, scratch included, and SHALL NOT fall back to the process-default store root for the
files a stage writes before its artefact is put away. FR-24's job array runs many members
concurrently, each with its own store; a member whose scratch mesh went to the process default
would leave the artefact and the file it points at in different stores, and QR-06 could not
attribute either to the member that produced it. The scratch directory of a stage is the workspace
it was given, and the walk gives every stage a fresh `<run scratch>/<stage>` directory, so two runs
of a case never share one. A stage SHALL refuse to write into a workspace that already holds files,
naming them and the `overwrite_workspace` switch, because a second run would overwrite a file the
first run's artefact still references; a caller that means to replace them constructs the stage with
`overwrite_workspace=True`, or sets it on the `Session` that runs the case (§8.2.23 Y4). A stage constructed without a workspace
SHALL refuse to write scratch, naming the `workspace` argument, rather than choose a directory of
its own; describing and keying it need none (REV-25, REV-55, REV-98; WP46). The store puts an
artefact by building its whole directory beside the final one and renaming it into place, so
concurrent writers of one key leave one complete entry, the first, whose record and payload
agree; a later writer returns that entry (REV-18; WP46). The record and each payload SHALL be flushed to the disk
before that rename, and the folder that holds the entry after it on POSIX, so a power cut leaves the whole entry or none;
measured, it took 0.4 % of a sweep whose points take two seconds each (REV-p957-3). An entry whose record is empty or
holds zero bytes alone, as a power cut leaves it, is no entry: it reads as absent with a warning and the next put
replaces it. A record damaged in any other way is refused, naming the file.

NOTE (solution payload, warm start): the stage-10 artefact's payload SHALL be a self-describing
coefficient record — one array per field component, together with the discrete wall-distance
coefficient vector and a descriptor — rather than a backend-native binary. The distance field is
*stored* and not recomputed on restore: a residual reassembled against a freshly solved distance
field is a different operator, so re-solving it would make a restored state depend on the machine
that restored it. The descriptor SHALL carry the mesh content hash, the ordered field names, each
field's element type, order, domain restriction and degree-of-freedom count, the physics model and
its options, the wall-distance sources and saturation distance, the stabilisation mode (§6.4) and
the digest of the case's *solve-relevant* provenance defined in the NOTE below; restore SHALL
compare it key by key and abort naming the first difference with both values (QR-12), never adapt.
The model's record names a correction file by its file name alone, as the solve key does (§5.3.1's NOTE on a
correction file outside the package), so a state restores beside a copy of its files; a path that an earlier
version wrote is read as its file name. The name does not say what the file holds, so a reader of a finished run
SHALL refuse a correction file named by path whose content is not the one the run's stage-8 artefact records, or of
which the store no longer holds that artefact, naming the file (QR-12; RUL-p957-7). So that an old run is always
calculated with its own coefficients, a run SHALL keep a copy of each such file, with the bytes it read, in its folder
as `corrections/<file name>`: the names are distinct, since stage 8 refuses two files of one name. Every reader of a
finished run (`pipeline/run/reopen.py:resolve_recorded`) takes the file from the copy, and from the path the case names only
where the run holds none, as a run of an earlier version does. The copy stands in the run folder and not in the store,
so that it outlives a clean-up of the store and goes with a run that is moved or exported, and no key covers
it. Whether a run is out of date (§5.3.5) SHALL still be read from the user's own file.
That digest is deliberately not the case document's own hash: `name:` and `outputs:` move the
document hash and move no field, so a gate keyed on it would refuse a converged state to a run
differing only in what it intends to report — and would refuse precisely the stage-10 cache entry
the store had just served that run. A coefficient vector loaded into a space that differs in any of these
is silently a different function and there is no residual it would fail to reduce. Because the
payload is excluded from the content hash, a change to this payload contract has to move the key by
another route, or a stale cache entry would read as a hit whose payload the loader cannot open. Every
built-in stage's artefact schema other than the case is pinned at its release's identifier (§8.2.7
G6), so a schema bump is not that route: stage
10's key carries an `algorithm_revision` (`SOLVE_ALGORITHM_REVISION`, in the case provenance and the
manifest), which a change that moves a converged number or this payload SHALL bump (REV-71); the change that
moved only the solves of a correction model declaring no `use_wall` keys those by an entry in the electrolyte's
record instead, so no other stored solve is lost (§5.5's NOTE on an installed package). In the same way, a solve
whose model leaves a term out whole because it lacks a slot that the term adds to (§5.4.4's NOTE on a term's fit) names
the term under `unfit_terms`: a solve stored before that rule had assembled a part of it. A solve under `willems2020`
with PHY-07's density continuity in force names what its grad-div term penalises under `grad_div`, because one stored
before NUM-14's NOTE on that term had left the density's transport out of it (WP12.02). Stage
1's key carries a `channel_axis_revision` (`CHANNEL_AXIS_REVISION`) where the channel gives the axis,
under `symmetry.axis: cavity` and under `C1`, and nowhere else; a change that moves a channel's axis
SHALL bump it (§8.2.55 BE2). Stage 5's key carries a `cylinder_revision` (`CYLINDER_REVISION`) for the library's
own cylinder, and for no other region; a change that moves a cylinder's faces or its edges' names SHALL bump it
(RUL-p1033-1). The other stages' payloads have no such counter; a change to one is the author's ruling on a store
invalidation (REV-77).

NOTE (warm start from a neighbour, FR-24): the gate above is stated for reloading a run's *own*
converged state, where every descriptor key must match. A sweep warm-starts one operating point from
another, and two of those keys differ by construction — the solve-provenance digest carries the bias
and everything else that keys a solve, and the model record carries the §6.3 scale set, which is a
function of the concentration. The descriptor's keys SHALL therefore be partitioned into those that
determine the **space** — the mesh, the ordered field record with each field's element, order,
domain restriction and degree count, the total degree count, the boundary sets that fix which degrees
of freedom are constrained, the declared field set, the NUM-02 variable branch, and whether the pressure
field holds the whole pressure or the pressure less the ions' osmotic part (NUM-03's NOTE on the
pressure's unknown) — and those that determine the **operator**. A warm-start load SHALL gate the space keys exactly as a restore does and
SHALL record every operator key that differed; it SHALL NOT read the stored wall-distance vector,
the operator being assembled belonging to the target run. The NUM-02 branch is in the first set
because a log-variable model and a primitive one declare the same field names at the same order with
the same degree count and mean different things by them, so no shape test would catch the confusion;
the pressure's unknown is in it for the same reason. A sweep's plan SHALL pair no two points that differ in either
(`numerics.log_variables`; and `physics.dielectric_gradient_forces`, `physics.terms`, the permittivity's correction and
`outputs` where they change what is solved for), since the later one's start would be refused. Whether an axis changes it
SHALL be told between the points that the plan would pair, at the values that the other axes give them, and not at the
base case's.
The partition SHALL be enumerated in both directions against the descriptor a solve actually
produces, so that a key added later fails verification rather than silently becoming ungated.

The warm-start source SHALL be recorded in the run provenance (FR-25) and SHALL NOT enter the
stage-10 artefact key. Two members differing only in where Newton started must key one artefact, or
the store would hold two entries for one converged state and the QR-08 reproduction would compare a
warm result against a cold key. That is admissible only because it is *asserted*: a converged state
that depended on its starting point is a defect, and the verification of FR-24 measures the
difference between the warm and cold paths rather than assuming it away.

NOTE (what keys a solve): the parameters of the stage-10 artefact SHALL be the resolved case's
provenance restricted to what can change a converged field. The case's `name:` and its `outputs:`
selection are excluded: neither reaches the mesh, the operator or the boundary data, and a key
carrying them re-solves a converged case because the run asked for one more quantity to be
reported — on the reference pore, minutes of work discarded for a question about post-processing.
Both remain in the §5.3.3 manifest, which records what was asked for and not only what was
computed, and both remain in the stage-11 key, where `outputs:` does change the artefact. The
`schema:` string is excluded as well: a key that told two identifiers apart would re-solve every
converged case in a store because the loader, not the case, had changed.

NOTE (QR-08, reproduction): the check that a run reproduces its scalar quantities of interest from
its manifest SHALL re-enter the solve rather than be served from the artefact store. Run against a
populated store the check reduces to a dictionary lookup and asserts nothing; it is therefore
performed against a fresh store, with the store miss and the re-entry into the nonlinear solve
themselves asserted. The agreement required is the nonlinear relative tolerance of §5.3.1
(`1 × 10⁻⁶`), and the *measured* difference is reported alongside the verdict, so that the figure
across operating systems is on the record rather than inferred from a pass. The check SHALL be
reachable as a command over a run directory and not only as a test: a promise only the project's own
test harness can exercise is not one a user holding an archived result can rely on. Drift in an
*input* is fatal and names the file, a reproduction against moved contents being a different
calculation reported as the same one, except that a correction file named by path that changed or is gone is read from
the run's own copy where that has the recorded hash (RUL-p957-7); drift in a recorded library version is reported and not fatal
unless the caller asks for a strict environment, because a version that moved a number is caught by
the quantity comparison, which is the assertion that matters. A route agreement's relative difference
(`route_agreement.relative_difference`, NUM-24) is already the gap between two routes to one current,
relative to that current, and the routes agree near rounding; it is compared by how far it moved,
`|Δ| ≤ 1 × 10⁻⁶`, and not relative to itself, which would ask the two currents to agree below
rounding and failed a rebuild assembled on several threads (QR-07's NOTE on threads; RUL-p888-1). A study's run reproduces from its `case.yaml`, the merged case its manifest embeds: the study and model files it was formed from are recorded and not read again, so an edit of them after the run is no drift (WP5.21). A run stopped early (`upto`, §5.3.3) reproduces to its last stage. Each reached stage's key is compared exactly with the record's, but a stage whose key holds the record of an extension that has moved, or that reads such a stage (§5.5's NOTE on an installed package), and a recorded stage the reproduction did not make is a drift. A stage key that one of the library's own revision counters alone moved (`channel_axis_revision`, `cylinder_revision` or `algorithm_revision`, above) is excused in the same way, with each stage that reads it (REV-p1033-1; WP8.19). The reproduction proves it by working the recorded key out again from its own artefact, each upstream hash put back to the recorded one, with the counter left out and then at each earlier value; it reports the counter with the two values, and the mesh's content hash and the numbers decide. Where no earlier value gives the recorded key, as where another parameter moved too or a later version made the run, the stage is a drift. The keys of the case, the quantities and the report are excused too where they are those of the run once the case's stated `physics.density_continuity: false` is left out of its hash, as it was while `false` was the schema's default (§5.3.1's NOTE on that key; WP12.02): the reproduction works each of them out again in that way, says so, and leaves any other moved key a drift. A refusal of a moved mesh names each moved counter that keys a mesh, and a strict environment refuses a moved counter as it does a moved version. The mesh's content hash is compared as for a whole run, and each number of the manifest's charge group within the tolerance where the reproduction runs stage 7 or reaches the record's last stage. The quantities are compared only where the record reached `qoi`; a list is compared entry by entry, each number within the tolerance, and one of another length is a drift. The store miss and the re-entry into the solve are asserted only where it reached `solve`; a reproduction short of the solve whose every stage the store served is refused, naming the store, since it would compare the record with itself. `nanopnp reproduce --upto <stage>` reproduces a record up to that stage; a stage past the record's last is refused, naming both (REV-41). The solve records three numbers of each converged field over the mesh in the solver's variables, in its summary and in the run record (`field_norms`), since its key covers its inputs and not the state it reached: the weighted L2 norm `(∫ f·f r dr dz)^½`, that of its gradient, which weighs the pore and the double layer that the reservoirs' volume dominates in the first, and each component's weighted integral `∫ f r dr dz`, whose sign a reversed flow changes. A reproduction that re-enters the solve compares each number within the tolerance relative to itself, or to NUM-16's floor where it is smaller: `10⁻⁶` times the largest number of its kind over the fields, and at least `10⁻⁶`, under which Newton does not resolve a field. A record that stopped at its solve thus compares the numbers the solve made, and a change to Newton or to the assembly that moves no key but moves one of them is a drift naming the field and the number; an entry on one side only is a drift; a record written before the norms compares none and says so (REV-264; WP5.21).

NOTE (older entries, FR-27, REV-32; WP5.08; §8.2.18 T2; §8.2.33 AI14): a store lists, and on request
removes, the entries an older release wrote (`Store.stale`, `Store.remove`, `nanopnp store prune
[--remove]`). An entry is **stale** when its schema's family (`nanopnp/<family>/`) is one a registered
stage writes now or one of the two auxiliary schemas, and its version is lower, compared as numbers. An
entry of a newer version, which a newer release wrote into a shared store, and every `nanopnp/stage/`
entry of a stage of one's own, are never stale. Listing reports each entry's schema, key, path and
size; the command prints the count and the total size, and removes nothing without `--remove`.

NOTE (the store's clean-up, FR-27; WP5.15; §8.2.38 AN5, AN6; RUL-7.03-1; RUL-8.15-3): every read of an entry (`Store.get`,
`Store.contains`) touches its `last-read` file, whose time orders the entries; a forecast's keying
(`keyed_walk`) reads nothing and touches none. `Store.evict` removes the entries outside a kept set, the
least recently read first, until the store holds at most a given size, or all of them. An entry is renamed to
a hidden name before it is deleted, so a reader finds it whole or not at all, and a hidden directory, a put's
staging or a removal under way, is never an entry. A project (`Project.storage.clean`) keeps every entry a run
record or a sweep member names, every entry a walk the window shows names, and every entry their records name
as inputs, transitively. A run record is one the one reader reads (§5.3.3's NOTE on the run record): a record of
an earlier schema names nothing, so the results of a run an earlier version made go at the next clean-up unless
its study is run again first, and a sweep member's solve is kept from its member file whatever its run's record. It has two clean-ups: the **unused**, which removes every other entry, and
**everything**, after which a run whose results are gone rebuilds them when it next needs them. The project's
size cap (`store_cap_gb`) applies the unused clean-up, least recently read first, after each walk the
workbench starts and on opening the project, so it never removes a result a run holds. **Every walk holds
the store's lock** (`Store.using`), a file lock in `<store>/.locks/` that any program on the machine sees; a
clean-up (`Store.cleaning`, which `Store.evict` and `Store.remove` hold) that finds one held raises
`StoreBusy` and removes nothing, and a walk that starts during a clean-up waits for it. A lock a killed
program left is cleared by the next clean-up. A store that cannot be written takes no lock. Where the
lock cannot be taken, as on a filesystem with no file locks, a walk runs without it and logs a warning,
and a clean-up raises `StoreError` and removes nothing. An entry that cannot be renamed away (a file of it
held open) is left whole and reported, and a renamed directory that could not be deleted is deleted by the
next clean-up. A clean-up also removes the run scratch a killed walk left in `<store>/tmp/`, which the store's
reported size counts: no walk holds the store then, so none uses it. The scratch of a walk that took no lock has
a name of its own, and no clean-up removes it. **A clean-up says that it cleaned**: one that removes an entry, through
`Store.evict` or `Store.remove`, writes the file `<store>/cleaned` anew, the time in nanoseconds, also where it then
fails, and one that removes none leaves the file as it was. A mark that cannot be written is logged and fails no
clean-up. The workbench reads the file each second, so that a clean-up by another program reaches every screen that
says what is built; with the setting `watch_store_folders`, off by default, it also looks through the store's folders
every 5 s and takes an entry gone, or a folder of entries gone, as a clean-up (WB-147; VER-124).
