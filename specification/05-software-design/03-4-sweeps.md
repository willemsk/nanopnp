---
type: Specification
title: "5.3.4 Sweep specification and dataset"
description: "Specifies sweeps, sets of runs described by their own declarative document that names a base case and the axes to vary."
---

#### 5.3.4 Sweep specification and dataset

A sweep (FR-24) is a set of runs, not a pipeline stage: it produces no field, and a stage keyed on
thousands of upstream artefacts has no meaningful key. It is specified by its own declarative
document, `schema: nanopnp/sweep/v0.5`, which names a base case by path and the axes to vary. Nothing
is added to the case schema for it: a sweep block inside a case would make that case's
content hash — and every artefact key derived from it — a function of a sweep the run does not
perform.

An **axis** is a named, ordered list of **assignments**, an assignment being a mapping of dotted
case-file paths to values; an axis varying one path may be written as a path and a list of values.
An axis of one path MAY give `generate:` in place of `values:`, a recipe that stays in the file and is expanded when the file is read (FR-24; WP8.29; VER-123): `kind: linear` (`start`, `stop`, `count`, both ends included), `kind: log` (the same keys at a constant ratio, both ends non-zero and of one sign) or `kind: symmetric` (`max`, `count` values on each side, and 0 between them where `zero: true`). A linear or symmetric value SHALL be rounded to 12 significant figures of the largest magnitude and a logarithmic one to 12 of its own, and a symmetric axis SHALL negate its positive values, so that opposite biases pair exactly for a rectification. An axis that writes `generate:` and no `origin:` roots at its value of least magnitude, the positive one of a tie. Whatever writes a sweep file SHALL write `origin:` on such an axis where it was declared, 0 included, and SHALL NOT write the default worked out. The plan's record of an axis holds its recipe only where it writes one, so a plan of a file without one keeps its hash.
An axis MAY give `sample:` in place of `assignments:`, a seeded random sample of points (FR-24, FR-25; RUL-P8.4-12; WP8.29; VER-123): `method: latin_hypercube` or `sobol`, `count`, a required `seed`, and `ranges:`, a mapping of each path to `{min, max, scale: linear}`, where `scale: log` spaces a range by ratio and needs a minimum above 0. The same method, count, seed and ranges SHALL give the same points. The k-th range in the file's order takes the k-th dimension, and each value is rounded as a recipe's is. The method, count, seed and ranges SHALL be recorded in the plan's record of the axis, and so enter the plan's hash, and in the collected dataset under `sample`, the ranges as a list in the file's order, since the canonical serialisation sorts a mapping's keys. A Sobol count that is no power of two adds a plan warning.
An axis MAY give `csv:` in place of `assignments:`, a CSV file of points named beside the sweep file or by an absolute path (FR-24; RUL-8.29-2, RUL-8.29-4; WB-144; WP8.29; VER-123). Its first row names the case-file paths and each later row is one assignment, a cell read as YAML reads the same text; a row whose cells are all empty is passed over. The file SHALL be read each time the sweep file is read, and its name and digest SHALL be recorded in the plan's record of the axis, and so enter the plan's hash; a plan already made holds every point's assignments and needs the CSV no more. A file that is not there or holds no point, an empty cell, a cell that YAML reads as no value and that is not written `null` or `~`, such as a spreadsheet's `#N/A`, a row of another length and a path in two columns SHALL each be refused, naming the file and the row or the column. A column `models.<kind>` of a linked CSV SHALL be refused, because a project finds the models a sweep names in the sweep file as written. `nanopnp sweep import SWEEP [--out FILE]` SHALL write the sweep with the rows of each CSV as `assignments:`, its declared origins kept, and SHALL NOT write over the file it reads; `SweepDocument.imported` gives the same document in Python. A sweep file MAY be read with its CSV unread (`read_linked=False`), so that a linked axis whose CSV is gone can be shown and repaired; such an axis holds its file's name and no points, and the document SHALL be refused a plan, naming the axis and the file.
An axis MAY range over `models.molecular` or `models.continuum` (FR-39; WP5.05): each value is a model file, of a kind the base study names (§5.3.1 NOTE on `models:`), that exists beside the base case, and the point resolves the study again under that model, the study's own values and its overrides. A point on such an axis is its own warm-start component, since a model file may move any value a warm-start barrier names, and the plan lists the model files among its input files. A sweep over a study names the study as written, the form `Case.dumps(study=True)` gives, as its base case. A sweep planned in Python (`plan_sweep`) reads a relative model path beside the study file, as `Case.with_` does, and writes it absolute into the plan (REV-189).
An axis MAY range over `variables.<name>` (FR-39; WP5.07; §5.3.1 NOTE on `variables:`): each value is a number in the variable's declared unit, or a definition `{value|expression, unit}`; a name the base case does not define SHALL be refused, naming it. The point reads the case as written again, so the axis moves every field the variable reaches, through other variables too. The warm-start barriers and the wall-size warnings read such an axis as the fields it reaches, not as the variable's path, so an axis over a variable used for a barrier field starts its own warm-start component. An axis over a variable that no field of the base case reads adds a plan warning, since its points are one case. The plan records the `variables:` block and the expressions of the base case as written, and carries them in its digest. Building a member SHALL refuse a base case whose variables or expressions have moved, even where its resolved numbers hash the same, because the barriers, warm-start parents and variable reach were planned from what was written. The rectification pairs (§5.3.1 NOTE on `outputs:`) read assignments only, so a bias set through a variable is not matched.

Before the first solve, `forecast(plan, store=...)` and `Sweep.forecast()` SHALL say which stages each axis moves and how many builds of each stage the plan makes against the store (FR-39, VER-64; §8.2.31 AG5). The forecast keys each point's stages without running one: a stage whose upstream artefact the store does not hold, and the plan has not already counted as built, is keyed from what it reads (§5.5 NOTE on `forecast_parameters`), and it is built unless the store or an earlier point holds its key. An axis **moves** a stage when two points that differ only in that axis's coordinate differ in the stage's identity. For each axis that moves a stage before `solve`, the forecast gives one warning, the stages it moves and the builds of each stage before the solves whose artefact is not its key, as "axis 'radius' moves case, region, mesh, charge, solve, qoi, report; 2 region and 2 mesh and 2 charge builds come before the solves". The warning is advisory: `run_plan` logs it before the first wave and `nanopnp sweep plan` prints it as a `forecast` line and in `--json`, and neither refuses a plan for it. The plan resolves each member once, beside its base case, and the forecast and a run in the same process read those members; a plan moved to another directory resolves them again there, and a member run in another process resolves only its own point and its parent. When the forecast cannot be made, `nanopnp sweep plan --json` gives `forecast: null` and the reason in `forecast_unavailable`. Tier 1: each point's forecast stages equal the stages its walk rebuilds, and a second forecast after the run counts none.

A plan SHALL say what each axis is and about how long the sweep takes (FR-24; RUL-8.29-3; WB-145; WP8.29; VER-123). `nanopnp sweep plan` prints a line per axis, its count, the form it is written in and the value at its origin, and one sentence of the estimate; `--json` holds them as `axes`, `workers` and `estimate`. The estimate rests on the times that finished runs, those that reached a solve, recorded for the stages they built. A stage's time SHALL be the median over those runs, the solve's taken apart for a solve that started from a neighbour and one that ran the full ladder, each standing for the other where it has none. A point's time is the sum over the stages the forecast says it builds, so a point already solved counts nothing, and the wall time is the sum over the waves of the time each takes when its points are handed in plan order to the worker that is free first. The sentence SHALL give one rounded time, the count of points run at once and the count of earlier solves it rests on, and SHALL add that the time is likely less where a point that starts from a neighbour is counted at the time of a full ladder. Where a stage that builds has no recorded time there SHALL be no figure: the sentence then says to run the study once where no finished run was read, and otherwise names the stage. A point on a finer mesh of a ladder that estimates a mesh error (FR-46) has no recorded time for any stage still to build, its solve included (WP15.01). A project reads the study's own runs and its sweeps' points, without those of a ladder of meshes (FR-46) that solve another mesh than the study's (`ProjectRuns.stage_times`; WP15.01; VER-135); the command line reads the points of the store's sweeps over the same base case, those of the folder the plan is written to, and the base case's own runs in the store. A run or a folder read twice counts once, and the estimate is advisory as the forecast is.

Axes combine as a Cartesian product in declaration order. Each axis MAY declare the index of its
**origin**, defaulting to its first value, or to a recipe's value nearest zero as above. A dotted path SHALL be validated against the case schema's
own field tree before any substitution, refusing an unknown component by naming it and the prefix
that does exist, and a value whose type the schema does not accept SHALL be refused there too.
Substitution SHALL re-validate the whole document, so that a path which resolves but produces an
inadmissible case is refused by the same diagnostic a hand-written case would receive (IF-03). Every
point SHALL be substituted, validated and resolved when the plan is built, before any solve: a plan
whose two-thousandth point is inadmissible must fail in seconds rather than after a day of compute.
The plan SHALL also record the content hash of every input file its points name (a mesh, a profile,
a field, a structure or a trajectory), by the path as the case writes it, and carry those hashes in
its own digest: a case's hash covers the path strings and not the bytes behind them, and a path
resolves against the working directory of whoever dispatches. Building a member SHALL refuse a file
whose hash has moved, or which is not there, naming the path and both digests, and reading a plan
file that records no digests SHALL be refused with an instruction to re-plan (CODE_REVIEW_003 CR-5, QR-12).

A plan SHALL gate the wall distance of its points' meshes (NUM-34) before any solve, unless the mesh check is
off, and SHALL stop on a mesh that the gate refuses, naming the point where the program generated the mesh. A plan
that has a store SHALL build each distinct generated mesh once, into that store, where its points find it
(RUL-12.04-4; VER-162). Two kinds of generated mesh are left to the solve of their first point: one that still
needs a stage before stage 5 that the store does not hold, since a structure's own stages take minutes, and one
that cannot be made, which adds a plan warning with its point and its reason and fails its own points alone. So is
every generated mesh of a plan without a store, such as one that writes nothing. The plan records the count of
the meshes left as `meshes_left` where it is not 0, outside its hash, and `nanopnp sweep plan` prints the meshes
checked and left, and holds both in `--json` as `meshes`. A cancel SHALL end the planning before the next mesh.
`nanopnp sweep plan --no-mesh-check` builds and gates none, and a project's sweep is planned so: its members' own
solves gate their meshes.

A point's **identity** is the content hash of its assignment mapping; its **index** is its position
in the plan. The identity keys the collected dataset and the index keys the dispatch, because
inserting one value on one axis renumbers every index after it and a dataset keyed on the index would
relabel results the sweep did not re-run. A value declared twice on an axis is refused, values equal as numbers among
them, such as `1` and `1.0`, which hash as two identities and solve one case; a boolean equals no number. A member's `name:` SHALL carry its point identity, `name`
reaching the manifest and the run directory and nothing that keys a solve.

Warm starting and independent dispatch are reconciled by a **forest** over the axis grid. The parent
of a point is that point with the last index differing from its axis origin moved one step towards
it; every point therefore has exactly one parent one grid step away, the depth of a point is the sum
of its index distances from the origins, and all points at one depth are mutually independent. A plan
SHALL order its points by depth, so that each wave is a contiguous range of indices a job array can
be submitted over. A member whose parent's stage-10 artefact is not in the store SHALL run the full
NUM-18 ladder and SHALL record that it did, with the reason: a member must be runnable alone, in any
order, on a machine that has seen nothing else, and the warm start is an optimisation the store may
or may not be able to supply. A member whose solve from its parent's state fails SHALL do the same
(NUM-18's NOTE; RUL-p957-1). Where the mesh is built from a structure's protonated atoms, an axis over
`charge.ph`, `charge.titration`, `charge.forcefield` or a `charge.edits` entry that sets a residue's state or
radius moves the mesh, so each of its values starts a warm-start component of its own (FR-24).
A sampled axis is a warm-start component at each of its points, whatever it varies, since a sample's neighbours in its list are near each other in no value (RUL-8.29-1): every sampled point SHALL run the full ladder and wait for no other, so a sample alone is one wave, and one crossed with a grid axis holds that axis's chain inside each sampled point. The plan SHALL warn with the count of members that climb the ladder, and a sampled axis that declares an `origin:` SHALL be refused.

Members SHALL share one artefact store, which is what makes a neighbour's converged state reachable
at all, and the workspace-locality NOTE of §5.3.2 applies to each member individually. Independent
workers SHALL be independent: each worker SHALL be started with the thread counts of the underlying
linear-algebra libraries pinned to one before those libraries are imported, and the pinning SHALL be
recorded, because N workers sharing one thread pool are not N independent workers and QR-06's scaling
claim would otherwise measure the pool. A dispatch SHALL hand out no more points than it has workers. Where the
operating system kills a worker, as when memory runs out, the points it interrupted SHALL run again one at a time in
fresh workers, and the sweep then goes on in parallel. A point whose worker is killed again is recorded as failed, exit
class `1`, its error naming memory as the likely cause and fewer `--workers` as the remedy, and the rest of the sweep
goes on, each point warm-started from it running the full ladder (FR-24; RUL-p957-2). A cancelled dispatch ends its
workers.

A sweep's script for a cluster is text the library writes from the plan, and no scheduler library is used (FR-24; CON-07; the Phase 8 plan's open decision 11; WP8.29; VER-123). `nanopnp sweep script PLAN --scheduler slurm` SHALL write three files: a submission script, the job that runs one point by `nanopnp sweep run --index`, and the job that collects the dataset. The submission script SHALL submit each wave as job arrays counted from 0, of at most `--array-size` tasks, 1,000 by default since Slurm refuses a task index at or above its `MaxArraySize` of 1,001 by default, and exports each array's first point index beside it. Every array SHALL wait for the one before by `afterany`, so that at most `--concurrency` points run at once and a point that fails stops none after it, and the collecting job waits for the last. The time limit and each `--directive` SHALL stand in both jobs, and a value of an `#SBATCH` line that `sbatch` would not read as written, one holding a space, a quote, `#` or `%`, SHALL be refused, naming it. `--scheduler shell` SHALL write one script that runs each wave in order by `nanopnp sweep run --wave`, goes on after a wave that fails, collects the dataset and ends with the last failure's code. Every file SHALL name the plan and the store by absolute path, pin the thread variables to one, quote each path in a command and hold no carriage return. An option the chosen scheduler does not read is refused. `nanopnp sweep run --runs FOLDER` keeps the members' run folders in `FOLDER`, as a project's own dispatch does, and the script passes it on.

The collected **dataset** is an artefact, `schema: nanopnp/sweep/v0.5`, written through the canonical
serialisation of §5.3.2, carrying one record per point: its index and identity, its assignments, its
status and — where it failed — the exit class of §3.1, the scalar quantities of interest or their
explicit absence, the run directory, the manifest and solution hashes, the elapsed time, whether it
was served from cache, and the warm-start record. The quantities of a member that did not succeed
SHALL be absent rather than defaulted, so that a failed member is distinguishable from a refused one
and from one that was never dispatched (FR-24; §3.1's exit codes). Where a gate of the solve (NUM-17) or the agreement
of the two current routes (NUM-26) refused a member, its record SHALL also hold `refusal`: the gate, the quantity, its
value, its place in nm where the gate gives one, and the gate's words. The key is absent from every other record, and any
other failure is known by its exit class and its text alone (QR-12; RUL-0.1127-1; VER-132). A solve that fails from a
neighbour's state is begun again from scratch (NUM-18), so what a gate of the solve refused is the solve from scratch's,
the same whichever neighbour was offered. Where a gate refused the solve from the neighbour's state too, the record SHALL
hold that as `start_refusal`, in the same form, and otherwise lack the key. A member refused after its solve converged
SHALL keep its warm-start record. A member that is cancelled SHALL leave in place
a record with status `ok` that the sweep's folder holds for its point, one of the same identity, since a cancel says
nothing of the earlier solve: the dataset then carries the point as solved, with that solve's quantities, while the
call that was cancelled still answers *cancelled*. A cancelled member with no such record writes its own, and a member
that fails SHALL replace whatever record its point has (FR-24; RUL-8.28-1; WP8.28's review, finding 5). A flat tabular export MAY be written beside it
and is derived rather than normative. Where the base case asks for `mesh_error` (§5.3.1's NOTE on `outputs`;
FR-46), each member's record also carries its mesh's element count, the plan its ladders with each one's
`numerics.nonlinear.rtol` and solved element order, so that collection reads no base case, and the dataset
`mesh_error`, each entry a ladder's members, the quantity and NUM-32's record of the estimate, with
`mesh_error_notes` for each ladder that got none; a sweep that does not ask for it keeps its plan's and its
dataset's keys, and its plan's hash.
