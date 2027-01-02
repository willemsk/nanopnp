---
type: Specification
title: "3. Requirements"
description: "Sets out the external interfaces, functional requirements, quality of service, design constraints and exclusions the product must meet."
---

## 3. Requirements

The subject of each requirement is the product unless stated otherwise.

### 3.1 External interfaces

| ID | Requirement |
|---|---|
| **IF-01** | SHALL expose a Python API through which every pipeline stage is separately invocable and introspectable, stable from v1.0 onward; from v1.0 the case file, the run record and the project folder (§5.3.5) are stable with it, and a later change of any of them SHALL ship its conversion (§8.2.53 BC20; RUL-p1150-17). |
| **IF-02** | SHALL provide a CLI over the same interface, able to execute a case file, run one stage, and dispatch a sweep; and, from v0.10, to list a project folder, read and change a value of it, forecast a study's run and run one study (RUL-P15.1-1). |
| **IF-03** | SHALL accept one declarative YAML case file, identified by `schema: nanopnp/case/v0.10`, as the complete run specification, rejecting unknown keys with a diagnostic naming the key (§5.3.1). |
| **IF-04** | SHALL read structures in PDB and mmCIF, and trajectories in DCD, XTC, TRR and NetCDF. |
| **IF-05** | SHALL read and write volumetric density and charge grids in OpenDX and CCP4. |
| **IF-06** | SHALL write meshes in Gmsh MSH 4.1 as the archival format, and SHOULD read any format meshio supports. |
| **IF-07** | SHALL write solution fields in XDMF with HDF5 heavy data, and a field set on ten-node cells in VTK's XML format (IF-07's NOTE; RUL-7.11-1). |
| **IF-08** | SHALL accompany every result artefact with a machine-readable provenance manifest (FR-25). |
| **IF-09** | SHALL provide a graphical workbench, served by a local server and opened in the browser by `nanopnp gui`, as a thin shell over the IF-01 interface that speaks to its server through a network API, covering the tasks of FR-31 and the project folder of FR-32; its suites, its run queue and its layout are the workbench design's (§8.2.53 BC16). |

NOTE (IF-09): the workbench design is `docs/design/workbench.md` (WB-01, WB-29, WB-34; §8.2.17 S12,
S17; §8.2.34 AJ2; §8.2.42 AR8).

Rationale (IF-06): MSH 4.1 is the only format in the toolchain carrying physical-group tags,
higher-order elements and mixed element types without loss.

NOTE (IF-05, QR-09): the 3.12 floor takes GridDataFormats 1.2 or later everywhere, which
has an MRC writer, so IF-05 is met unconditionally and VER-29 asserts the CCP4 round trip without a
refusal branch.

NOTE (IF-05, reading CCP4 and MRC; RUL-0.1151-13): GridDataFormats writes these maps and gemmi reads
them, because mrcfile, through which GridDataFormats reads, sets an array's `dtype`, which NumPy
deprecates. The values SHALL be ordered `[x, y, z]` whatever axes the file gives its columns, rows and
sections, and the origin is the header's ORIGIN plus NSTART times the voxel size, both bit for bit
what GridDataFormats returns. A file of data mode 0, 1, 2, 6 or 12 is read in either byte order. A
file that gemmi 0.7.5 misreads without an error has its values read from its data block instead: a
big-endian file of mode 0, 1, 6 or 12, and one whose extended header is no multiple of four bytes long.
Every other file SHALL be refused, saying why: complex numbers, a stack of images or volumes, a cell
that is not orthorhombic, axes that are not 1, 2 and 3 in some order, an extended header of a negative
length, an incomplete file, whether its data or its compression is cut short, and a compressed file
whose name does not end in `.gz`.

NOTE (IF-05, length units): the length unit at the
interchange boundary follows the reader each file is written for. The stage-2 density map is a
3D map for a molecular viewer, so its OpenDX and CCP4/MRC files carry origin and spacing in
ångströms. CCP4/MRC defines the cell in ångströms, and the aligned structure it overlays is
exported as a PDB, which is in ångströms by its format. Reading such a file back converts to nm and
places the origin on the lattice of the spacing. A file whose spacing, read in ångströms, falls
outside the stage-2 range of [0.025, 0.05] nm SHALL be refused, saying that a map written in nm
reads ten times small: the two ranges are disjoint, so no unit marker is needed and maps exported
before the marker question arose still read (REV-40). The native `.npz` stays in nm, as does everything
inside the package. The 2D `(r, z)` grids of the `inputs.charge` and `inputs.eps_r` NOTE, and the
reduced map exported as radial grids, stay in nm, because their `field1` header declares the grid
in nm and is checked against the file.

NOTE (IF-02, exit codes): the CLI's exit status is a contract, because the job-array dispatch of
FR-24 branches on it and the dataset of §5.3.4 records a failed member apart from a refused one.
`0` success; `1` an unexpected failure, the only class whose traceback is worth keeping; `2` a usage
error; `3` a case rejected by validation or by schema; `4` a numerical gate abort of the QR-12
family; `5` nonlinear non-convergence; `130` cancellation; `141` the program that reads standard output closed it
before the end, as `head` does, which is no failure of the command's, and a code other than `0` that the command
has by then stands. A dispatch of a single sweep member SHALL exit
with that member's own code, which is what a job array branches on, and SHALL refuse as a usage error the options
of a whole sweep, `--workers` above 1, `--fail-fast` and `--csv`; a local multi-worker sweep SHALL
exit `0` once every member has reached a terminal state and the dataset has been written, the
per-member codes being recorded in the dataset (§5.3.4) rather than reduced to one. Non-convergence
at the corners of the FR-17 envelope is an expected result of a sweep, and an exit status that could
not distinguish it from a broken dispatch would answer the wrong question. Every exception class of the
package SHALL descend from one base, `NanopnpError`, and from no built-in class of Python's, so that a caller
catches the family (RUL-7.02-2); it carries the case paths it is about and the file it read as fields beside its
words (§8.2.50 AZ3). Each class SHALL declare its exit code or take it from an ancestor of the package, the base
declaring none, so that a class added later without one fails VER-88 rather than silently becoming `1`; a class
that exits `1` states its reason. Pydantic's validation error and Python's `FileNotFoundError` exit `3`, and an
interrupt `130`. A value given by the case, a file, a command or a caller of the library is refused with exit `3`,
and a value the program computed with `4` (RUL-7.02-1). Diagnostics and log records go to standard error; standard output carries only the command's
own result, so that a caller may parse it.

NOTE (IF-02, reading): a command's text output is a reading for a person, and `--json`
prints the whole record a caller parses, unchanged by that reading. `nanopnp inspect` reads a record
by its schema: a run directory or its manifest as its model, its stages, each rung with its Newton
iterations and time, its quantities and its deviations; a sweep dataset as a table of its points,
with each rectification ratio beside the values that make its pair, and each mesh-error estimate with its
order, its bar and its verdict (FR-46); a stored artefact as its schema,
key and summary. A record of another schema is listed key by key, and so is a run directory whose run record
is of another schema, which a comparison of two runs and every other command refuse with exit `3` (§5.3.3's NOTE
on the run record). Two run directories given together
are compared: the case fields that differ, the deviations of each run, and each quantity of either
side by side with their relative difference. A comparison exits `0`, being a reading and not a test.
From v0.10 the reading of a run ends with its trust summary (FR-56's NOTE on what the server reads), after
`nanopnp run`, `nanopnp inspect` and a project's run alike, and `nanopnp inspect --section trust` prints the summary
alone, as JSON too; `--json` with no section stays the record as written (RUL-15.01-2).

NOTE (IF-02, configuration): no command-line flag SHALL change what is solved. Flags select where
output is written, which stages run and how much is logged; every quantity that changes a number
lives in the case file (IF-03). A flag duplicating a case-file setting would make the FR-25 manifest
describe one of two disagreeing sources of truth. `nanopnp mesh-error` (FR-46; §5.3.1's NOTE on `outputs`)
therefore takes no flag for its ladder: another ladder is a sweep file's axis over
`numerics.mesh.size_scale`, or the arguments of `Session.mesh_error` (RUL-7.13-1).

NOTE (IF-02, a project; from v0.10; RUL-P15.1-1; RUL-15.01-1, RUL-15.01-3): the commands on a project folder call what
the workbench and the console call (IF-01; QR-13), so a change made by one is checked, refused and written as theirs
is. `nanopnp project list` names the project's models, studies, runs, sweeps and problems, `get` reads the values of a
study or a model, `set` changes or resets one and names each problem that the project has because of it, and
`forecast` says what a run of a study, of its sweep or of its mesh check would build. `list`, `get` and `forecast`
write no file. A value is read as YAML reads it, unless its field takes the text alone, as a model's name `1.10`. A
list is one value, set and reset whole; a reset of a path that names no field is refused; and a variable whose unit is
not given keeps the one it has. A forecast gives no time for a mesh check, nor for a sweep with a finer mesh of such a ladder still to build (§5.3.4). An item is named
`study/<name>` or `<kind>/<name>` of a model, and a reset changes the item named and no other. Changing a value writes
the model's or the study's file, which is where the value lives, so the configuration NOTE above is not breached. The
time limit of a study's run selects how long the command may work and changes no number. It counts all of the
command's work on the study from its start, by the wall clock: the reading, every stage that builds, the solve and the
writing. A run that reaches it is cancelled, has ended within 15 s, writes no run directory and exits `130`, and a run
directory that it still wrote after the cancel is removed; the stages that finished stay in the store, and a study
with a sweep keeps the points that finished, in a dataset collected once the run has ended. So does a sweep whose
process fails, and the command names the dataset beside the failure. The command is `nanopnp project run`. With
`--sweep` it runs the study's sweep, one point at a time; `nanopnp sweep run --workers` runs several at once, without
a limit. With `--mesh-check` it runs FR-46's ladder on the study, into the project's sweeps and under the same limit;
the ladder takes no flag, as `nanopnp mesh-error` takes none.
`nanopnp agent budget <project> --time-limit <time> --solves <n>` sets both limits of an assistant's solves in a
project (FR-56's NOTE on the user's yes and the budget; RUL-15.03-1), and one limit alone is a usage error. With no
option the command prints the limits, what is spent, what is left and the file that holds them, and `--clear` removes
them. It sets and clears them only where standard input is a terminal, and refuses with exit `3` elsewhere, since the
limits are the user's own. They change no number either.

NOTE (IF-02, generators): an idealised pore is geometry a case declares
(`geometry.pore`, §5.3.1), meshed by stage 6 under `numerics.mesh` as any region is (FR-10). Its shape is the
cylinder or one an installed package registers; a shape's region file holds its outline, and `nanopnp mesh`
meshes it with no package loaded, but for a shape given as a drawing, whose file needs its package
(RUL-7.08-1).
`nanopnp geometry cylinder` writes that geometry as a standalone file, stage 5's region interchange
document, which `nanopnp plot` draws and `nanopnp mesh` meshes. `nanopnp mesh <geometry file>`
and `nanopnp mesh reference` write an *input artefact*, a Gmsh MSH 4.1 mesh (IF-06), rather than
run a case. The geometry flags shape the geometry file and the mesh flags (`--maxh-nm`,
`--wall-h-nm`) its mesh, and a run that later consumes the mesh records it by content hash through
`inputs.mesh` (§5.3.1, §5.3.2), exactly as it would any externally supplied mesh. So they do not
change what a run solves, and the configuration NOTE above is not breached. `mesh reference` takes
no geometric flag and no mesh flag, since its preset is fixed by §5.2.2 and the geometry of record,
and either is refused as a usage error. `nanopnp mesh` meshes an idealised pore's geometry file by
the size field of the §5.2.2 NOTE on an idealised pore; a structure's region file is refused as a
usage error, since stage 6 of its case meshes it under the §5.2.2 table. Both mesh
commands print the written mesh's content hash and the `inputs.mesh.groups` mapping a case needs to
read it. Both are subject to the mesh quality gate of VER-10. A case that declares `geometry.pore`
needs neither: stage 6 meshes it, and `nanopnp stage mesh --export` writes its mesh where a file is
wanted.

NOTE (IF-02, preparation): `nanopnp prepare SOURCE --cis-end {wider,narrower} --out OUT` wraps
`orient_pore` (FR-37): it keeps the chains named (`--chains`), sets the flip, places the registration
centroid (`--registration FIRST:LAST`, at `--centroid-z-nm` or, with `--keep-height`, at the file's own
height, §5.3.5) and writes the oriented PDB with a
preparation record beside it, `OUT` with the suffix `.prepare.json`. The axis is the one `--axis X,Y,Z`
gives, else the C-alpha covariance's where one eigenvalue stands apart from the other two, else the
channel's (§5.2 NOTE on stage 1), found from each of the three covariance axes and taken from the
straightest that converges and covers the structure; where none does, the command is refused as a
usage error naming what was tried. A straightest start whose farthest centre lies over the
straightness limit does not refuse it: the command warns, naming the distance and the limit, in the
record's `warnings` and in its text output (§8.2.39 AO4); an axis found from joggled input is warned of the same way (§8.2.55 BE6). The record holds the source's name and SHA-256, the choices, the
axis in the file's frame, its tilt from z, how it was found (`covariance`, `channel` or `typed`) and the
registration centroid's distance from it, and, where the prepared file names its chains anew (§5.3.5), the source's
name of each. Text output is a reading of the record, and `--json` is the
record.

NOTE (IF-02, export): `nanopnp stage <name> <case> --export
PATH` writes the artefact that stage stored, in an interchange format chosen by the suffix of
`PATH`: the aligned ensemble as a PDB of its first frame with a DCD of every frame beside it
(IF-04); the density map as `.npz`, OpenDX or CCP4/MRC (IF-05, in the units of the IF-05 NOTE on
length units); the reduced map as `.npz`; the stage-4 profile as its stored `nanopnp/profile/v0.5`
document; a stage-6 mesh as its stored MSH 4.1 file (IF-06); and the protonation artefact as a
`.pqr`, in stage 1's frame and in ångströms, one `MODEL` per frame where there is more than one.
The profile and the mesh are copied byte for byte, and the PQR
read back through `inputs.pqr` gives the artefact's payload exactly. `PATH` is an output
location, so the configuration NOTE is not breached, and no artefact key depends on it. A stage
without an export, or a suffix that stage does not write, SHALL be refused as
a usage error naming the accepted ones before any stage runs. No partial file SHALL be left behind
by a failure. A profile exported this way and supplied through `inputs.profile` is a supplied
profile (§5.3.1 NOTE on `geometry.contour`).

NOTE (IF-01, public surface): the stable API is the set of names in
`nanopnp.__all__`, together with the modules the user documentation's API reference names. Every
other module is internal and may change without notice before v1.0. Before v1.0 the public surface
may change too, in any phase, but never without notice: each
change is a decision made in review (§8.2.13 N3), and each break is listed in
`CHANGELOG.md` with its migration. The top-level names are
resolved lazily (PEP 562 `__getattr__`), so `import nanopnp` imports neither NGSolve, Netgen nor
numpy. The command line, the shell and the sweep runner import the package purely to introspect
it, and an eager re-export would charge every one of them for a solver it never assembles.

NOTE (IF-01, the shape of the interface): two objects carry the Python
interface. A `Case` is the case document: one immutable class, built in Python from the case
schema's block models, which `nanopnp.case` makes public (`Geometry`, `Pore`, `Electrolyte`, `Mesh`,
…), or by its presets `Case.cylinder` and `Case.from_structure`, the latter taking a path or a
shipped structure's name and orienting it on `orient=`. `Case.load`, `Case.loads`, `dump` and
`dumps` read and write it. `with_` returns an edited copy: it takes a leaf name, a dotted path, or a
whole block as a typed block or a mapping, creates an absent block, and validates the whole case
once. A case loaded from a file keeps the file's path and text, and a run of a case still equal to
what was read records them as a run of the file does; an edited case is recorded as a case in
memory. A `Session` runs cases. It holds where artefacts go (the store, whether a run writes its run
directory, the workspace and `overwrite_workspace`) and which stages exist, its own included (§5.5);
each run takes its own controls. `session.run(case, upto=, only=, progress=, cancel=, on_stage=,
on_solve=, on_artefact=)` walks the pipeline, and with `only` runs one stage alone on its stored
inputs (FR-27); `session.sweep` sweeps a case as a sweep file does; `session.open(directory)` reads a
recorded run back, from the session's store if it was given one, else from the store the run's record
names; `session.check(case)` resolves a case as a run would, checking the files it names,
and lists the stages a run walks, without running one; `Session.read(directory)` reads a run
directory's case, manifest and record, without a store or a session; `case.source` is the text, file and base
directory a run of the case records; `session.stages` describes each stage it walks by name, number, title, inputs,
outputs, artefact schema and whether it declares a figure. The command line, the shell, the sweep runner and reproduction run through a
`Session`, so no caller has a route of its own. A `RunResult` draws its figures (`figure`,
`plot_field`, `plot_cutline`), and a sweep's result its current–voltage curve (`plot_iv`). Each job
has one public object: running a case is the Session's and no free function's, and an `Artefact` is
public read only, as what a run holds and a stage of one's own receives.

NOTE (IF-07, field export): solution fields are written as XDMF with HDF5 heavy data at the P2 node
set — the mesh vertices together with the edge midpoints, `ndof = nv + nedge` — with topology
`Triangle_6`. A P2 function on a straight-sided triangle is determined by its six nodal values, and a
P1 function's midpoint value is the mean of its endpoints, so one node set records both orders of
NUM-01 exactly and no interpolation error is introduced by the export. A field set on ten-node cells,
which order 3 in §5.3.1's `numerics.elements` gives (the NOTE below), is written instead as VTK's XML
unstructured grid, `<stem>.vtu`, of cubic Lagrange triangles, XDMF naming no ten-node triangle: the
corners, the two points at the thirds of each edge, the nearer the edge's first corner first, and the
centroid, in VTK's order, its attributes in `<stem>.json` as canonical JSON, so that it too is held as
solved (RUL-7.11-1; REV-7.04-1). Midside nodes SHALL be
identified by the unordered pair of vertices they lie between rather than by any backend's local edge
numbering. Ω and Ω_w are written as separate files: the fields of NUM-01 that live on the fluid alone
SHALL NOT be padded over the solid, because a zero concentration inside a wall is indistinguishable
in a viewer from a converged depletion. Coordinates are in nm, matching the MSH 4.1 archival mesh
(IF-06); values are in SI with the unit in the attribute name, and the §6.3 scale set is recorded in
the file so that the nondimensional state remains recoverable. The `2π` of the axisymmetric measure
SHALL NOT be applied: exported fields are pointwise, and §6.7 restores that factor exactly once, in
the quantity-of-interest extraction. Heavy data is compressed. An export holds every field of the
run's solved-fields file, sampled as that file samples them, each species' current density
`j_<species>_A_m2` among them, and the fixed charge density, the wall distance, the material and the
relative permittivity; its attribute `fields` states each sampled field's element order and NUM-02
branch, and the pressure's mark `osmotic_Pa_m3_mol` (the NOTE below), its schema is
`nanopnp/export/v0.10`, and it holds each species' current into the wall
(§3.1's NOTE on a definition over a solved run). `nanopnp export` and `RunData.export` write it from a
completed run, restored from the store, with the run's case file byte for byte (FR-28; WP7.11).

NOTE (a field read between its nodes; FR-30, FR-32; §8.2.50 AZ2; RUL-7.04-1; REV-270; WP7.04): a map, a
cutline, a probe and the difference of two runs read a solved field at a point by the basis of the cell
that holds the point, on the field's nodal values: the six quadratic functions of the P2 node set, or
the ten cubic functions of the P3 node set. A run's fields are kept for this on the nodes of the highest
order among the fields of each domain, Ω and Ω_w apart and the P2 set at least: at order 3 the mesh
vertices, the two points at the thirds of each edge and each cell's centroid,
`ndof = nv + 2·nedge + ne`, a point on an edge identified by the unordered pair of its edge's vertices
and the nearer of them. A polynomial of the nodes' order or lower on a straight-sided triangle is
determined by its values at them, so every order `numerics.elements` admits is read as it was solved,
with no interpolation error, and no view refuses one (RUL-7.04-1). A field of NUM-02's logarithmic
branch is kept as `c_i` and read as the exponential of the basis's sum over `ln c_i` at the nodes, the
solver's variable. On the primitive branch a value read between nodes is the solved polynomial's: it
may leave the range of its nodal values, a concentration below zero among them, and SHALL NOT be
clipped. A pressure is kept, exported and drawn as the physical one, `p`, whichever pressure the solve
holds. Where the solve holds it less the ions' osmotic part `R T Σ_i (c_i − c_0)`, the kept pressure
carries the mark `osmotic_Pa_m3_mol`, `R T`, and is read between the nodes as the basis's sum over its
nodal values with `R T Σ_i (c_i − Σ_k N_k c_i,k)` added, `c_i` being each concentration as its own
branch reads it there, `N_k` the cell's basis and `c_i,k` the nodal values. The added term is zero on
the primitive branch. Every other field, and a pressure solved whole, carries a mark of zero. The
fields carry each field's order and branch beside its values, and fields that state
neither for a field they hold, or a marked pressure without the ions beside it, SHALL be refused. A figure that shades a field over the mesh draws the
nodal values on each cell's split into linear triangles and reads none between them (REV-270).

NOTE (a definition over a solved run; FR-32, FR-39; §8.2.31 AG2; RUL-P7.1-1; RUL-7.05-1 to RUL-7.05-5;
WP7.05): a **definition** is a constant with its unit, or an expression of a run's solved fields, the
point's `r` and `z`, the numbers of the run's record, the variables of its study and other definitions,
written in the grammar of a study's variables (§5.3.1's NOTE on `variables:`) and given the unit of its
result. An expression names a field, and a number of the record, by its stored key less its unit suffix,
the characters a name cannot hold dropped: `phi`, `p`, `c_Na`, `bias`, `current`; the two components of
a vector by that symbol with `_r` and `_z`, `u_r` and `j_Na_z`; the point by `r` and `z`, in nm. Two
keys that give one symbol SHALL be refused, naming both (RUL-7.05-1). Where the run's physics model names a
field (§5.3.1's NOTE on `physics.names`), an expression reads it by that name and not by its symbol: its
components by the name with `_r` and `_z`, a current density's size by the name itself (RUL-7.18-1). A formula
over two runs is written in the first run's names, and the second run is read under them; a difference of two
runs' fields matches their stored keys (RUL-7.18-2). It reads a variable of the run's
study by the variable's own name, as a constant at the value and in the unit the manifest records
(§5.3.3); where a field, `r`, `z`, a number of the record, an entry of the library's list or a user's
own definition has that name, that one is read, and the variable is listed as hidden (RUL-7.05-3). The
definitions are checked once, from each name's unit and with no field value: a construct off the
whitelist, an unknown or reserved name, a cycle, operands of unlike dimensions, a declared unit of
another dimension and a base with a unit under an exponent that varies SHALL be refused, naming the
definition. The evaluation, at the located points of the run's fields (the NOTE above), refuses nothing:
a point where an operation has no finite value, or where a field it reads has none, reads NaN, and the
result is in the declared unit. The library's list holds the Faraday constant `F`, the flow speed, the
space charge `F Σ z_i c_i` and the size of each species' current density (RUL-7.05-2). A definition of a
project's results file (§5.3.5) is checked over each run with the definitions it reads, directly or through another:
one a run refuses, and each that reads it, is a problem of that run alone, naming it, and the others are evaluated.

A species' current density is sampled with the run's fields: `z_i F` times the flux of PHY-04 as the
residual's own bracket assembles it (QR-13), every term in force in it, set at the nodes of the
concentration's order, where it is continuous across cells. It holds no stabilisation term, which
under a stabilised mode the reported current carries (NUM-24's NOTE on a stabilised mode); the
production solve runs without one (NUM-11). It is a field for a map, an arrow and a cut: no current,
conductance or transport number SHALL read it (NUM-23). It is delivered as solved, and no caution is
computed for a run (RUL-7.05-5): near a wall it is only as accurate as the wall's mesh, and each run
measures how accurate (below). At a charged
wall the diffusive part and the migration are each large and cancel, and the sampled field keeps a
remainder: on example 02's pore under ePNP-NS, the sodium current into the wall, zero in the model, is
42% of the fluid's largest current density at the shipped wall size of 0.35 nm, 3% at 0.1 nm and 0.5%
at 0.05 nm, while its sum over the cross-section at the pore's middle stays within 2.7 × 10⁻³,
7.9 × 10⁻⁴ and 2.0 × 10⁻⁴ of the recorded current. Through the middle of an uncharged pore that sum is
each species' recorded current within 2 × 10⁻⁴ (VER-92). Sampling a run's fields also integrates each
species' current density into the boundary `wall`, `2π ∫ |j_i · n| r ds`, a current that is zero in
the model, and records it as `wall_current_A`, in amperes, none where the mesh names no `wall`; the run
states it as a share of the species' recorded current, which gates nothing and no current reads
(RUL-7.11-2). On example 02's pore under ePNP-NS, at WP7.11's plan, the share is 9.5%, 2.2% and 0.86%
for sodium at the wall sizes above, and 5.1%, 1.7% and 0.72% for chloride (VER-97).

### 3.2 Functional requirements

| ID | Requirement | Release |
|---|---|---|
| **FR-01** | SHALL ingest a structure and optional trajectory ensemble and superpose all frames on a reference frame's Cα set. | v0.3 |
| **FR-02** | SHALL determine the Cₙ axis by chain-permutation superposition, taking the eigenvector of eigenvalue 1 of the chain-to-chain rotation, and place it on z at r = 0. | v0.3 |
| **FR-03** | SHALL verify the chains against the oligomeric state the case declares in `symmetry.point_group`, any `C<n>` (ClyA 12, αHL 7 and MspA 8 are examples), and abort on missing chains. | v0.3 |
| **FR-04** | SHALL build an ensemble-averaged density map from per-atom Gaussians whose width is tied to each atom's van der Waals radius, on a 0.25–0.5 Å grid. The atoms are the protonated frames of stage 7 by default, hydrogens included, and the atoms as stage 1 loaded them under `geometry.density.atoms: as_loaded` (PHY-16; §5.3.1). | v0.3 |
| **FR-05** | SHALL reduce the 3D map to (r, z) by averaging the n rotated copies before azimuthal averaging, with area-weighted binning over exact annular volumes. | v0.3 |
| **FR-06** | SHALL report residual azimuthal variance as a first-class output of every reduced geometry. | v0.3 |
| **FR-07** | SHALL extract the pore surface as a closed contour of the reduced map at a configurable isolevel, default 0.25, and condition it to a watertight, non-self-intersecting polyline. | v0.3 |
| **FR-08** | SHALL gate the conditioned contour on validity, simplicity, minimum vertex spacing, minimum local feature size, single closed loop and radius-profile agreement, aborting on failure. | v0.3 |
| **FR-09** | SHALL assemble the (r, z) region from pore contour, membrane and reservoir half-discs, fragmented for conformal interfaces, the membrane being representable as a quadrilateral with a slanted inner edge. | v0.3 |
| **FR-10** | SHALL generate a graded triangular mesh resolving the wall Debye length against the reservoir scale, isotropically by default, aborting with the worst element and its location reported when quality gates fail. | v0.3 |
| **FR-11** | MAY generate structured boundary layers along the pore wall as an element-count optimisation. | post-1.0 |
| **FR-12** | SHALL derive protonation states and partial charges at a configurable pH and force field, and record the net charge Q_net. | v0.4 |
| **FR-13** | SHALL assemble the axisymmetric fixed-charge density from per-atom Gaussians in 3D Cartesian space, averaged exactly over the azimuth and deposited on the deployed finite-element mesh with each atom's charge conserved (PHY-16 to PHY-18; §8.2.4 D2). The closed form is the limit of the exact-annular-volume construction and is regular on the axis. | v0.4 |
| **FR-14** | SHALL assert charge conservation on the deployed finite-element mesh and check per-z-slice cumulative charge against the source charge list. | v0.4 |
| **FR-15** | SHALL build the dielectric field and the ion-exclusion surface from the same density field, with independently configurable protein permittivity and exclusion offset. | v0.4 |
| **FR-16** | SHALL implement each empirical correction as a named component registered by string, its fit coefficients held in versioned data files, so a new electrolyte or surface is a data file rather than a code change. | v0.2 |
| **FR-17** | SHALL solve the steady 2D-axisymmetric ePNP-NS system across 0.005–5 M and ±200 mV with all corrections active, via a continuation ladder, without negative concentrations at any nonlinear iterate. | v0.2 |
| **FR-18** | SHALL provide PHY-21's models `epnp-ns`, `pnp-ns`, `pnp` and `poisson`, each selected by name in the case file. | v0.2 |
| **FR-19** | SHALL provide PHY-21's equilibrium models `pb` and `pb-linear`. | v0.4 |
| **FR-20** | SHALL admit a new physics model as one implementation of a documented interface (field set, weak-form contributions, boundary-condition vocabulary, default solve strategy), with no change to the mesh, geometry, charge, sweep, provenance or interface layers; from v0.7 the interface is FR-40's composition of registered terms (§8.2.53 BC1). | v0.4 |
| **FR-21** | SHALL support a rigid analyte body of revolution on the pore axis, subtracted from the fluid domain and treated as a hard dielectric with no ion flux, no-slip and a dielectric jump, charged as either a surface density or a smeared volumetric charge. | v0.14, Phase 11 (§8.2.51 BA5; RUL-p1150-7) |
| **FR-22** | SHALL compute F^em(z), F^hd(z), their sum, and ΔU(z) = −∫F dz with barriers and minima in kT, and the ionic current at each position beside the open pore's, over a series of axial analyte positions. | v0.14, Phase 11 (§8.2.51 BA5; §8.2.53 BC18; RUL-p1150-7) |
| **FR-23** | SHALL extract ionic current, cation and anion transport numbers, rectification ratio and EOF rate by two independent routes whose agreement is checked automatically. | v0.2 |
| **FR-24** | SHALL sweep any case-file field, dispatch the points as independent jobs, warm-start each solve from a converged neighbour, and collect results into one dataset. | v0.2 |
| **FR-25** | SHALL emit with every result a provenance manifest recording input hashes, library versions, mesh hash, solver settings and the thread count the solve ran with, stabilisation mode, correction parameter file versions, and every switch set away from the validated default (§5.3.3). | v0.2 |
| **FR-26** | SHALL round-trip a case file, a written and re-read case yielding a semantically identical run configuration. | v0.2 |
| **FR-27** | SHALL make every stage independently invocable, cancellable, progress-reporting and introspectable, emitting a typed, serialisable, content-hashed artefact that may be inspected, exported, edited and substituted by hand. | v0.2 |
| **FR-28** | SHALL export fields and the originating case file from a completed run, and SHALL save the numbers a plot group of a project's results draws, in SI under their stored keys with each run's manifest, case and mesh hashes: a plot's as CSV or NPZ, a map's as NPZ or as VTU on its run's own nodes (`Project.results.export_data`, `nanopnp project data`); its figures are FR-44's. | v0.8 (§8.2.49 AY6; §8.2.53 BC7; WP8.24) |
| **FR-29** | MAY perform goal-oriented (dual-weighted-residual) mesh adaptivity targeting the ionic current; the estimate of a quantity's mesh error comes first, as FR-46. | post-1.0 |
| **FR-30** | (a) SHALL draw a figure of the artefact of every stage that declares one, of the solve's Newton and continuation history, and of a sweep's collected results, from the stored artefacts alone, in SI units and the model frame, through an optional extra the default import path does not load; (b) SHALL draw a solved potential in mV on a colour scale centred at 0 mV whose reach the caller may set, a concentration relative to the bulk the solve imposed on that species, on a logarithmic scale, the signed axial velocity with streamlines in the lumen, the lumen being read from the pore wall of the mesh, and a mesh as its element edges and its whole domain beside its lumen with λ_D/5 marked; (c) SHALL draw an axial or radial cutline of any solved field from the stored nodes; and (d) SHALL let a notebook display any artefact and run result, as its stage's figure where one is declared. | v0.5 |
| **FR-31** | SHALL provide the workbench as tools that build a project's molecular, continuum and physics models and tools that use them in studies and analyses, each tool's settings beside its live view. The tools that edit a continuum model's values over the molecular model it is built over add no kind of model, and a value or a problem opens the tool whose pane sets it. The suites, the project rail, the changed-from-default count, the run queue and their layout are the workbench design's, whose rows bind them (§8.2.17 S2; §8.2.42 AR8; §8.2.43 AS1, AS3; WB-01 to WB-03, WB-05, WB-07, WB-29, WB-34; §8.2.53 BC16). | v0.6 |
| **FR-32** | SHALL keep a workbench project as a plain folder of named molecular, continuum and physics models, studies pairing one of each kind, a tree of results in one file whose data include comparisons of two runs, each shown mirrored or side by side on one scale or as the difference of their fields over the overlap of their fluid domains, runs each with its resolved case file and manifest, the store, and a project file holding no physics; and SHALL export it as a portable copy of readable files (§8.2.17 S11; WB-04, WB-11, WB-13, WB-34, WB-54, WB-60, WB-63). | v0.6; the tree of results v0.9 (§8.2.47 AW1; §8.2.49 AY1; §8.2.53 BC7) |
| **FR-33** | SHALL link, both ways and until unlinked, a residue and the charge map, a geometry and its parameters, a field and its probes and cuts, and a run and its result (§8.2.17 S6; WB-06). | v0.6 |
| **FR-34** | SHALL mark every value set away from its default and every study override where it is shown, count them on screen, and list them in one table grouped by model and study, each with its value, default, unit and reset and leading to its field, every tool pane and the settings filtering to the values so set; and SHALL keep every setting of a tool on its pane, guarded against being changed by accident (FR-25; WB-03, WB-28, WB-32, WB-36). | v0.6 |
| **FR-35** | SHALL refuse a value at its field, naming the rule, the value entered, the case path and a remedy, and SHALL list each refusal of a later build in a problems list that leads to its field (QR-12; WB-12, WB-25). | v0.6 |
| **FR-36** | SHALL offer QR-10's guided run as a route through the suites from a clean project, a layer that lifts the next control, fills defaults, marks a changed value, refuses a missing or out-of-range value at its step, and may be left at any step (WB-08). | v0.9 (§8.2.47 AW1; §8.2.49 AY1; §8.2.53 BC7) |
| **FR-37** | SHALL prepare a structure: estimate its pore axis, choose its chains, and let the user set the flip and the membrane's place, with no rule specific to one pore, as a library capability (v0.5) before the workbench surfaces it (v0.6) (§8.2.17 S4; WB-14). | v0.5, v0.6 |
| **FR-38** | SHALL set a titratable residue's protonation state, change a titratable residue's net charge by an integer placed on its titratable group, or scale a residue's atom radii, at stage 7's PQR step on every chain, and save the result as a variant of its molecular model, recorded with its parent and its difference from it and never as a deviation (§8.2.17 S4; WB-04). | v0.6 |
| **FR-39** | (a) SHALL let a study override any value of the molecular, continuum and physics models it names, the values each model declares as exposed, each with its name, unit, range and default, listed first, recording each override beside the model's value in the manifest; (b) sweep over its values, over variables the case defines and over the library's models, an axis over `models.molecular`, `models.continuum` or `models.physics` resolving the study again at each point under its own values and its overrides; and (c) reuse each built molecular, continuum and physics model in every study that names it without rebuilding it, rebuilding only the stages a changed value or a molecular variant moves, and resolving a study to the one complete case file its run writes, which keys and runs as the same case written inline; (d) SHALL let a variable be a value with its unit or an expression of other variables, parsed without running code, refusing at the field a variable whose dimension differs from the field's and converting one whose dimension agrees; (e) SHALL key stages and identity by the values the variables resolve to, recording the variables as written in the resolved case file and the manifest; and (f) SHALL forecast, before a sweep runs, the stages each swept value rebuilds and the number of builds, as a warning (WB-11, WB-16, WB-29, WB-34, WB-35; §8.2.19 U2, U4). | v0.6 |
| **FR-40** | SHALL compose a physics model from registered terms, in `physics/` with its own Tier 1 and Tier 2 tests, a term found in any installed package, and its architecture leaving room for equations the user writes; SHALL offer the composition as a tool of the workbench (§8.2.17 S3; §8.2.53 BC1, BC5, BC6). | v0.7, the library; v0.9, the tool (§8.2.53 BC1, BC6, BC7) |
| **FR-41** | SHALL replace a residue's side chain in 3D and rebuild the density, the contour, the mesh and the charge from it, library first with a vetted dependency (§8.2.17 S4). | v0.16, Phase 9 (§8.2.49 AY2; RUL-p1150-7) |
| **FR-42** | SHALL draw the (r, z) domain by hand with lines, arcs, booleans and named boundaries, meshed by the library, the solve staying 2D axisymmetric (§8.2.17 S5; N4). | v0.17, Phase 10 (§8.2.49 AY2; RUL-p1150-7) |
| **FR-43** | MAY assign each titratable group, as a switch away from the validated default of PHY-16 step 3, its charge averaged over its protonation states at the pH, from its pKa; its physics in a solve is written into §4 with its library package. The workbench draws a frame's net charge so averaged against pH, for display alone, from v0.9, as PHY-16 step 3's NOTE on the averaged net charge defines it (RUL-P8.4-9). | v0.13, Phase 13 (§8.2.51 BA9; RUL-p1150-3); the display v0.9 (RUL-P8.4-9) |
| **FR-44** | SHALL draw from the command line, to a PNG, SVG or PDF file, the declared figure of a stage of a case, of a completed run and of a sweep's collected dataset, through FR-30's figures and their optional extra, and SHALL refuse before any stage runs a suffix it does not write or a stage that declares no figure. SHALL draw any plot group of a project's results with Matplotlib, on white, 85 or 175 mm wide, a PNG at 300 or 600 dpi in whole pixels, each drawn run's manifest, case and mesh hashes in the file's metadata (`Project.results.export_figure`, `nanopnp project figure`, a group's *Export* in Analysis; RUL-8.24-3). | v0.5; v0.8 (WP8.24) |
| **FR-45** | SHALL publish a verification ledger, generated from the tests, that maps each registered term and correction to the analytic case that proves it and to the error measured there, and SHALL mark in the manifest a term that has no such case as unverified, which refuses nothing. | v0.8 (§8.2.53 BC9) |
| **FR-46** | SHALL report a quantity on request with an estimate of its mesh error, its observed order and an error bar, from a ladder of finer meshes, the reported value staying the case mesh's; first on the benchmarks whose quantity is exact and on the idealised pore. | v0.8 (§8.2.53 BC9) |
| **FR-47** | SHALL compute the sensitivity of a quantity to each atomic charge, at fixed atoms, by one adjoint solve at the converged state. | v0.13, Phase 13 (§8.2.53 BC17; RUL-p1150-3) |
| **FR-48** | MAY give each reservoir its own bulk concentration, as a switch away from the validated default, with the reversal potential as a quantity; its physics is written into §4 with its library package. | v0.8 (§8.2.53 BC21) |
| **FR-49** | SHALL class each run in its record as validated, extrapolated or outside the range that validation measured, with the reason, as its NOTE defines the three. | v0.11, Phase 12 (§8.2.53 BC19; RUL-p1150-3; RUL-P12.1-6) |
| **FR-50** | SHALL keep a library of models from three sources, the project's own, the user's own library shared by the user's projects, and read-only presets shipped with the package; SHALL copy a model taken from outside the project into it with its source and version recorded, so that the project stays a self-contained folder (FR-32), and SHALL offer a newer version at that source, listing each value it would change, without applying it unasked; SHALL let a model of any kind be forked, the fork holding only the values it changes and reading the rest from its source, following a source in the project at once and one outside it only as an offered update, sending its changes back only when asked after naming each study they would change, and saving a fork of a preset to the user's library; SHALL mark a study's runs stale when its models changed after they ran, each run keeping the values it recorded (FR-25); and SHALL answer which studies use a model, what it is built on and which runs an edit would leave stale in the library itself, which the workbench, the console and the command line share (QR-13; §8.2.39 AO3; WB-134 to WB-137, WB-139). | v0.9 (RUL-P8.6-2) |
| **FR-51** | SHALL solve the chemical reactions a case declares among its species, a species being dissolved or a site that does not move, each reaction with its stoichiometry and its rate law: mass action by default, a law the case writes as an expression in the grammar of a study's variables, parsed without running code (§5.3.1's NOTE on `variables:`), or a law an installed package registers, which its library package adds to QR-14's list; SHALL refuse a reaction whose stoichiometry does not conserve charge; SHALL have water's self-ionisation, a buffer's protonation and a titratable group's protonation as its first users; and SHALL offer a buffer's equilibrium reduction only inside the regime its guard names, refusing it outside. A law that a case writes or a package registers reads unverified where no analytic case proves it (FR-45; N1). Its physics, the reaction term in PHY-04's species balance among it, is written into §4 with its library package. | v0.13, Phase 13 (RUL-p1150-11, RUL-p1150-20) |
| **FR-52** | MAY regulate the charge of each titratable group of the pore by the local pH the solve computes, as a reaction of FR-51 between the proton and a fixed site, a switch away from the validated default of PHY-16 step 3, which stays the default; SHALL then report the local pH and the regulated charge as fields and record the switch with the run (FR-25); and MAY regulate an analyte's groups the same way (FR-21). FR-43's average at one declared pH stays the switch of a case that declares no regulation. Its physics is written into §4 with its library package. | v0.13, Phase 13; an analyte's groups v0.14, Phase 11 (RUL-p1150-12) |
| **FR-53** | SHALL accept an electrolyte of any number of species with each reservoir declaring its own composition, electroneutral by a check of the case, and SHALL read a correction file that holds more than one salt. The concentration that drives a mixture's properties (PHY-01) and the reservoirs' boundary data (PHY-09) are written into §4 with its library package, at whose plan the author rules the driver; the validated default, NaCl between equal reservoirs under PHY-01's mean, does not change. | v0.13, Phase 13 (RUL-p1150-2) |
| **FR-54** | SHALL provide, as registered models beside `epnp-ns`, which stays the validated default (FR-18): a model whose fluxes and body forces derive from one free energy, so that the fluid is at rest where every species is in equilibrium; and that model with the friction between the ions of the main salt, its coefficients from the measured conductivity, transport number, salt diffusivity and activity where measurements exist. Its physics is written into §4 with its library package. | v0.13, Phase 13 (RUL-p1150-2, RUL-p1150-15) |
| **FR-55** | SHALL compute an analyte's overdamped trajectories through the pore from the forces, the drag and the currents that a series of steady solves tabulates over its positions (FR-22), and SHALL report rankings and trends with voltage and pH, with a band on every absolute dwell time and on any current trace reconstructed from a trajectory; an estimate from the open pore's fields alone is a preview and SHALL say so. | v0.15, Phase 14 (RUL-p1150-5) |
| **FR-56** | SHALL provide an agent interface over the Python API, a command-line skill and a server that an assistant connects to, which inspects, checks, forecasts and compares runs, states with each run what its record says of how far to trust it, edits a project's files and deletes in it through `nanopnp.api` as the workbench's console does, and starts a solve only after the user confirms it and within a budget the user sets, a time and a number of solves; SHALL write on request a notebook that opens chosen stored runs; SHALL record every action it takes; SHALL compute no physical number of its own (QR-13); and SHALL open no route into the workbench's server. | v0.10, Phase 15 (RUL-p1150-16; RUL-P15.1-2, RUL-P15.1-5, RUL-P15.1-6, RUL-P15.1-10) |
| **FR-57** | SHALL offer an assistant inside the workbench as a plugin that is off until the user enables it for the open project, that reaches only the model endpoint the user names, a local one or an organisation's own among them (CON-15), that makes each edit through the workbench, so that the session's undo takes it back, and that shows a number as a result only as read from a stored run, marking every number that neither a run nor the project's settings hold. | v0.10, Phase 15 (RUL-p1150-16; RUL-P15.1-9, RUL-P15.1-11) |
| **FR-58** | SHALL let a user set each aspect of a plot group's figure, its axes, scales, ranges, colours, lines, labels and key among them, kept with the project's results; SHALL export a figure of the 3D revolution with the figures of FR-44; and SHALL publish a sweep of a project as a self-contained interactive page that fetches nothing from another host. | v0.12, Phase 16 (RUL-p1150-9, RUL-p1150-20) |
| **FR-59** | SHALL accept a pore that no structure defines, with a surface charge density on its wall given as an expression of the position along it, and SHALL class each of its runs outside the validated range (FR-49). | v0.17, Phase 10 (RUL-p1150-20) |
| **FR-60** | SHALL provide an installer for Windows, macOS and Linux that installs the workbench without a terminal and compiles nothing on the user's machine (CON-07), beside the one documented command of §8.2.17 S12, which stays. | v0.18, Phase 17 (RUL-p1150-20) |
| **FR-61** | SHALL report on request, on the mesh of any pore that names its wall, the averages over the pore's inside: each ion's mean concentration, the mobile charge with the parts within 0.5 nm of the wall and beyond it, and the electric potential averaged over each cross-section with its extrema; and the water flow over the bias. Each is an integral with the `2πr` of the volume (NUM-27). | v0.11, Phase 12 (RUL-P12.1-1, RUL-P12.1-7) |

NOTE (FR-49, the three classes; RUL-P12.1-6, RUL-P12.1-7, RUL-P12.1-10): a run is *validated* where it solves the
validated default physics with no deviation (FR-25), in NaCl at 298.15 K, with the salt and the bias inside the
validated range of §7.5, on a pore whose measured currents set that range. It is *extrapolated* where the physics and
the salt are the same, the condition lies no further than the solves that match the published simulation (VAL-16), and
either the pore is another one or the condition lies beyond the validated range. It is *outside* in every other case, on
any pore: a switch set away from the default, unequal reservoirs (FR-48), another salt, or a concentration or a bias
beyond every compared one. The reason SHALL name what was compared at the nearest checked condition, or what took the
run out of the class above. §7.5's NOTE on how the range is drawn says when a salt and a bias lie inside the validated
range and inside that of the solves that match, where points between them miss (RUL-12.03-2). The range is data, read from
the comparison's record and written in no code. A stored run
keeps the class it was given, with the range that gave it.

NOTE (FR-56, the user's yes and the budget; RUL-P15.1-1, RUL-P15.1-5, RUL-P15.1-6; RUL-15.03-1 to RUL-15.03-3): the
user's confirmation is an answer that the user gives to a question naming the study, what the run would build and its
estimated time, or that no estimate exists. It is given in the assistant's own program where that program can show a
server's question, or by *Approve* in a workbench that has the project open. Where neither can ask, the server SHALL
start nothing and SHALL give the command that runs the study. A yes that the assistant reports SHALL start nothing, and
a yes SHALL hold only for the study as the question showed it: where the study has changed before its solve starts,
nothing is solved. Where the program cannot ask, the server writes the request into the project folder, naming the study
and what of it is to run. It stays there until the user answers it in a workbench, also after the server has ended, or
until an assistant withdraws it. The workbench works out what the run would build itself, as the study is then, and on
*Approve* runs it in its own queue, so no confirmation passes between the two programs (RUL-15.03-3). It says there
where the estimated time is more than the time left, which does not hold the approval; it asks before it clears a budget
that solves run on; and it tells the user, and not only the assistant, which solves the budget stopped, and why. The budget is a
time and a number of solves, whichever is reached first, and until the user has set both no solve starts. The user sets
them for each project with `nanopnp agent budget` or in the workbench, and they are kept in the user's own settings
folder, outside the project (RUL-15.03-1). A budget lasts until it is used up or set again: what is spent is kept with
it, whatever is started anew (RUL-15.03-2). No action offered to an assistant sets or raises either. The time of solves
that run at once is added up. A sweep, and the ladder of FR-46, asks once and counts each of its points. A solve that
reaches the time SHALL be stopped, and a request beyond the number SHALL be refused before it starts. These rules bind
the server and the assistant of FR-57. They cannot bind a command typed in a terminal: the skill tells an assistant to
state the forecast, ask the user and pass a time limit, and the permission of the program that holds the terminal
stays the guard there.

NOTE (FR-56, what the server reads and changes; RUL-P15.1-2, RUL-P15.1-10; RUL-15.02-1 to RUL-15.02-3): what is said of a run's trustworthiness is
read from its record: the agreement of the two current routes (FR-23), the charge's conservation (FR-14), the
azimuthal variance (FR-06), the switches set away from the validated default (FR-25), the terms with no analytic case
(FR-45), the mesh error where it was estimated (FR-46) and the run's class (FR-49). What the record does not hold is
said to be not measured. A mesh error is held by a sweep and by no run, so it is read for the run whose stored solve
the ladder's first point names, from each sweep of the project that holds one. The list of the project names for each
study the newest single run of the study as it stands now, or that there is none, because a value that the study sets
itself leaves its earlier runs up to date with their models; it says nothing of a sweep. The server's changes are those that the
library's project calls make, the deletion of studies and models and the clearing of stored results among them, and it
offers no way to run code. It offers each changing and deleting call of the project and of its parts as a named
action, the window's state, the results file, a plugin's items and the user's library among them, save the download of a
structure (CON-15), a call that takes or returns what has no written form, and a call that withholds no change of the project that the server was started for: the opening and the
reading again of the project, the making of another project, the taking away of an empty one, and the removal that
the clearing of deleted studies makes itself. The two actions that start a solve, of a study with its sweep and its
mesh check, and of a run whose stored solve was removed, take the user's yes and the budget (the NOTE above); a third
gives the budget with the state of each solve that the server started and of each request in the project, and a fourth
stops such a solve or withdraws a request that still waits for the user. The state of a solve
that the budget's time stopped is its own, apart from one that was cancelled. An action that takes a file's path reads or writes the file where the
path says, outside the project folder too, and a relative path is taken from the project folder (RUL-15.02-1). The
changes are outside the workbench's undo history (ADR-004), so a deletion is final; the record of actions names what
was changed or deleted, and each path outside the project. The record is `agent/actions.jsonl` in the project folder,
one line for each action, and an exported copy of the project carries it (RUL-15.02-2). A call whose record cannot be
opened does not act, and one whose line then fails to be written once it has run answers that it was done and not
recorded. Neither does a call act whose record is a link, since a project from someone else could then have
each call write to any file of the user's. The skill ships in the wheel: `nanopnp agent skill` copies it to the folder
that the user names, and the server offers it to a program that takes a skill from a server (RUL-15.02-3), and
offers its actions without it where the installed library, which calls that part provisional, does not take it.

NOTE (FR-57, what leaves the computer, and the key; RUL-P15.1-7, RUL-P15.1-8, RUL-P15.1-11; RUL-15.05-1; RUL-15.05-9): the user enables the
assistant for each project apart. Before that, nothing is sent. The setting shows the address that will be reached, and
a changed address asks again. A list shows all that was sent. A structure file, a whole field and a folder's path SHALL
NOT be sent. The workbench's server reaches the endpoint and the page never does (ADR-004), in one of two formats, the
chat format of OpenAI and the message format of Anthropic, both written by the project. A key is held in the server's
memory or read from an environment variable. It SHALL be written to no file, log, export or answer to the page, and SHALL
NOT be passed to a process that the server starts. From WP15.04 the address, the format, the model's name and the switch
are kept for each project in the user's own settings folder, outside the project, where no action offered to an assistant
reaches them, so a project received from someone else is switched off. The address SHALL be an `https` one, or an `http`
one on the user's own computer, no redirect is followed, and a pasted key goes to no other address than the one it was
pasted for. The variable is `NANOPNP_ASSISTANT_KEY`. Three things are sent: the instructions with the forms of the
offered actions, the user's own words, and the answers of the actions that the model called. In each, a path outside the
project is cut to its file's name, and the path of a folder is replaced by fixed words, its last name with it, since that
may be the user's own. One gap is known: in a sentence without quotation marks, the path of a folder that is neither the
project's, the user's own nor a linked input's, nor above one of these, ends where the sentence seems to go on, so the
last words of a folder's name that holds a space can be sent, as *and Jones* of *Smith and Jones*. A conversation, which
holds all that was sent, is kept in the user's own settings folder until the user deletes it, after which an answer still
awaited does not write it back, and is in no project and no export. From WP15.05 the address, the format, the model, the
key and the switch stand in the section *Assistant* of the settings window, for the open project alone, and the
assistant's column leads there (RUL-15.05-9).

NOTE (FR-57, numbers and solves; RUL-P15.1-6, RUL-P15.1-9; RUL-15.05-1 to RUL-15.05-5): a number read from a stored run,
or from the project's settings, is written by the workbench as the library gives it and linked to where it was read. Any
other number in the assistant's text SHALL carry a mark that says it is not from the project. A solve that the assistant asks for takes the
user's yes in the page and the budget of FR-56, and then runs in the workbench's own queue. From WP15.04 the model gives
a stored number by a reference to the answer that held it, and a number that the model writes itself is marked also where
it equals a stored one. In a list of several entries that have names, such as the values of a study, a reference gives
the entry's name. Where entries share a name, as the mesh errors of one quantity do in a sweep over several lines of
points, the reference gives the name with the entry's line, and the name alone is marked. An entry's place is no
reference there and is marked, because a model that counts wrongly would have another stored number written as the one
that it means. A setting's number that is no longer the project's when the text is written carries a label that
says so. The marking finds each digit, superscript and fraction of any script and a number written out in
English or Dutch, but for the Dutch *een* without its accents, which is mostly the article. One written out in another
language is a known gap. Each edit SHALL be one step of the workbench's history. The
assistant SHALL be offered no action whose changes that history does not take back byte for byte, and a deletion waits
for the user's press. A solve that it asks for waits as a request in the project (the NOTE on the user's yes and the
budget). Such a request is no edit: the history holds neither it nor its withdrawal, and until the user has answered it,
the user or the assistant can withdraw it. An edit takes effect at once, and the page shows each value before and after
it with its undo. An answer appears whole, and after a solve has ended the assistant goes on only at the user's word
(RUL-15.05-1). From WP15.05 the assistant stands in a column beside the views, folded until the user opens it, and what
waits for the user, or an answer not yet seen, is told on its button while it is folded (RUL-15.05-2, RUL-15.05-5), and
what waits is told there also while the open column shows another of its pages. The
page SHALL draw no image and no link that the assistant's text holds, since fetching one would send what its address
holds to another host. A comparison of two runs that the assistant made is added to the project's results only at the
user's press, as one step of the history (RUL-15.05-4).

Rationale (FR-23): continuous-Galerkin fluxes are not pointwise conservative, so a current obtained
by integrating flux over an interior cross-section varies between cross-sections by amounts that
can exceed the rectification signal at low bias.

Rationale (FR-26): "semantically identical" is asserted on the content hash of the validated case
document and on the resolved run configuration it produces, never on the YAML text. A case file
written by hand omits defaults, orders keys freely and carries comments, none of which survive a
round trip and none of which change the run; requiring textual identity would test the serialiser
instead of the schema (VER-09).

NOTE (FR-05, FR-06): the n rotated copies are averaged in the
angular harmonic basis. There the average keeps the harmonics that are multiples of n, so it leaves
the azimuthal mean unchanged and defines FR-06's residual variance. The binning weights are exact
cell–annulus overlaps. §5.2's NOTE on stage 3 is the contract.

### 3.3 Quality of service

| ID | Requirement | Class |
|---|---|---|
| **QR-01** | Tier-2 analytic benchmarks SHALL pass, including Maxwell–Hall access conductance to better than 2 % and MMS convergence at O(h³) in L² for P2 on the full coupled axisymmetric system. | Correctness |
| **QR-02** | By v0.11 (Phase 12; §8.2.51 BA5; RUL-p1150-3), the current–voltage relationships and in-pore averages computed in the validated configuration on the reference inputs SHALL agree with the published ePNP-NS results within the tolerances VAL-16 and VAL-17 state. A field comparison against exported COMSOL solutions, where exports exist, SHALL agree to better than 1 % relative L² error on fields and 0.5 % on integrated QoIs once the matching stabilised mode exists and meshes are convergence-matched; it is not required. Until a comparison is gated, differences SHALL be recorded and attributed, not gated on. | Correctness |
| **QR-03** | Assembled fixed charge SHALL be conserved to better than 0.1 % of Q_net on the deployed mesh. | Correctness |
| **QR-04** | The two current-extraction routes of FR-23 SHALL agree within a stated tolerance, checked in CI. | Correctness |
| **QR-05** | The currents computed on a validated pore in the validated configuration SHALL be compared with the measured ones point by point against the marks of §7.5, and the salts and voltages that pass SHALL be the validated range of FR-49; a miss SHALL be reported with its size (RUL-P12.1-7). | Correctness |
| **QR-06** | A full-envelope sweep of 3,675 solves SHOULD complete within a day-scale wall-clock time, throughput scaling linearly with the number of independent workers. | Performance |
| **QR-07** | The whole solve of a production-sized problem (about 1.2 × 10⁵ cells, five fields, every correction on) SHALL complete within the seconds and the peak memory its NOTE states, on the machine it names. | Performance |
| **QR-08** | Re-running a case file with the recorded library versions SHALL reproduce every scalar QoI to within the solver tolerance, the FR-25 manifest sufficing to reconstruct the run. A stage key that a library revision counter alone moved SHALL be reported with the counter's two values and SHALL NOT fail the reproduction: the numbers and the mesh's content hash decide (§5.3.2's NOTE on reproduction). | Reproducibility |
| **QR-09** | SHALL install from binary wheels on Windows, macOS and Linux for Python 3.12–3.14, with no compilation on the target machine. | Portability |
| **QR-10** | A nanopore experimentalist without Python knowledge SHALL be able to install the workbench, load a structure, accept defaults and obtain a conductance prediction and a field visualisation in it unaided. | Usability |
| **QR-11** | Withdrawn (§8.2.53 BC11); the identifier is not reused. A capability is built and tested in the library first, and IF-09, FR-31 and §8.1 require the workbench. | Usability |
| **QR-12** | Every automatic gate failure SHALL abort the run with a diagnostic naming the gate, the offending quantity and its location. | Usability |
| **QR-13** | The ePNP-NS weak forms SHALL be expressed once and SHALL NOT be duplicated per backend. They are expressed as terms of the kernel that name no backend, every registered model's residual composed from them (§5.4.4; §8.2.62 BL6); the subpackages that import NGSolve or Netgen SHALL stay within a recorded set, which may shrink and grows only by the author's ruling (§5.4.1 NOTE). | Maintainability |
| **QR-14** | Adding a correction parameterisation SHALL require only a data file; adding a physics model SHALL require only the registration of a list of terms (FR-20; §5.4.4); adding a mesher, a linear solver or a stabilisation mode SHALL require only a registration, with no file of the package edited (§5.5; §8.2.8 H7). An installed package SHALL add a physics model, a term appended to a coupled model, a correction model, a steric model, a stabilisation mode, a linear solver, a mesher or an output through one entry point of the group `nanopnp.extensions` and the registrar it hands, with no file of the package edited (§5.5's NOTE on an installed package). | Maintainability |
| **QR-15** | v0.11 (Phase 12; §8.2.51 BA5; RUL-p1150-3) SHALL ship user documentation, tutorials and a DOI-archived release on PyPI, and v1.0 a JOSS submission (RUL-P12.1-5). | Maintainability |
| **QR-16** | The workbench SHALL meet WCAG 2.2 AA in its shipped light and dark themes with each of their accents, the contrast of controls, focus rings and colour bars included, and SHALL be operable by keyboard alone, every action on a canvas having a keyboard path; a theme a user makes sets its own contrast (WB-19, WB-24). | Usability |

NOTE (QR-12, the remedy): a diagnostic that names a remedy SHALL name a setting the
run reads. The wall-distance gate of NUM-34 names `numerics.mesh.wall_h_nm` for a mesh stage 6
generates, and for a supplied mesh the file it reads and its generator (`nanopnp mesh
--wall-h-nm`), `numerics.mesh` being refused beside `inputs.mesh`. Where a document states one quantity
twice, a refusal of their disagreement SHALL name both keys. The rule for a field document's own
charge is the §5.3.1 NOTE on `inputs.charge`.

NOTE (FR-35, QR-12, the words; WB-42): a refusal's text, a gate's diagnostic and the workbench's own
messages SHALL follow the writing rules of ASD-STE100, Issue 9: an instruction in the imperative of at
most 20 words, a description of at most 25, one topic to a sentence, the active voice and the simple
tenses, *must* for an obligation and *can* for an ability, and no noun cluster of more than three
words. The next NOTE replaces these writing rules for the texts that the workbench's own code builds.
The rule, the value, the case path and the remedy that FR-35 and QR-12 ask for stay in the text,
each case path and value as the case writes it. The rule is stated in words, and no text a user reads names a
requirement, ruling or finding identifier or a section number: the identifier moves to the error's `rule`
field, a comment at the line that builds the text or the documentation, so a test and an agent still match a
refusal to its clause (RUL-p801-1). A text is plain words, never a value as Python writes it: no braces,
brackets or quoted keys; a constraint is a short formula where that is clearer, as *Value > 0.*
(RUL-p801-2). The same rules hold the library's and its tools' warnings, the command line's own
refusals, its help text and the exit codes' meanings, each in whole sentences (RUL-7.14-1); VER-88 (e) counts
what can be counted (RUL-7.14-3). (§8.2.47 AW1; §8.2.49 AY1; §8.2.50 AZ3; §8.2.53 BC7.)

NOTE (FR-35, the workbench's voice; REV-15.05-3; RUL-p1264-1, RUL-p1264-2, RUL-p1281-1 to
RUL-p1281-4): a text that the workbench shows SHALL be written in one of three voices, chosen by what
its reader is doing: *Short* by default, *Plain* where the reader has to act before the work goes on,
and *Explained* where the reader meets something that they may not know, or is about to change more
than what is in front of them without having asked to. The skill `.claude/skills/np-voice/SKILL.md`
holds how each is written and the pairs that the author marked. The texts that the workbench shows
are those built under `gui/` and `web/`, and those that a module outside them builds for the page
without raising them, such as the names on the assistant's cards. This voice replaces ASD-STE100 for
these texts, the refusals and gate diagnostics built under `gui/` among them: a sentence holds at
most 25 words and no semicolon, and the passive voice and modal verbs are allowed. They SHALL call
the program *nanopnp*, not *the workbench*, and a dialog's title that names a thing SHALL put the
name between quotation marks. What the assistant's model alone reads SHALL name the program *nanopnp*
too. The NOTE above keeps the rest of its requirements, the rule, value, case path and remedy and the
ban on identifiers and Python representations, for these texts too. A text that the library raises,
which the command line shows as well, keeps ASD-STE100. A reader who knows no more than a user reads
each new screen text before the author sees the screen (§8.4.5).

NOTE (QR-16, the keyboard; §8.2.47 AW1, AW8): v0.6 shipped with three keyboard gaps, which the workbench does not
have, each closed by the Phase 8 package that rebuilt its screen. A chord is unbound in Settings (WP8.04; REV-236);
Continuum's grips are chosen by `[` and `]` and stepped by the arrows (WP8.07; WB-87; REV-245); and Meso's Outline
chooses a vertex by `[` and `]`, steps it by the arrows, and adds and deletes one by Insert and Delete, which are
also controls of the map's strip (WP8.26; RUL-8.26-2), no longer of its form (WP8.09; VER-107 (i); REV-266)
(§8.2.49 AY1; §8.2.53 BC7; RUL-P8.3-4).

NOTE (QR-07; §8.2.53 BC12; RUL-7.16-2): the problem is user-testing session 03's tube, `wall-0175.case.yaml`, at
`numerics.mesh` `maxh_nm` and `wall_h_nm` 0.068: 108,512 cells, about 10⁶ unknowns, its run timed from the case to its
quantities. The seconds are its run's times 1.25 and the peak its peak resident memory times 1.10, each rounded up to
two significant figures, on the development container named by its processor, cores and memory. That container is an
Intel Xeon at 2.30 GHz, 4 cores and 15.7 GiB, no thread count pinned; there the whole solve SHALL take at most
**2,000 s** and **9.6 GiB** of peak resident memory. WP7.16 measured 1,570 s of wall and 8,872 MiB, 1,000,560 unknowns
at the last stage, with UMFPACK (`docs/project/speed-up.json`, `whole`; `python -m nanopnp_dev.speedup whole`).
It is measured again at each phase's close, recorded and not gated.

NOTE (QR-07, threads; RUL-7.16-3; RUL-7.16-5; RUL-p888-1): a solve builds its equations in NGSolve's task manager on
the count `--threads`, a sweep's worker or the workbench's threads per solve pinned, and on every core where none was
pinned; the threaded assembly agrees with the serial one's Jacobian and residual at rounding, not bit for bit: on four
cores two solves of one case, from one bit-identical start, assemble a first Jacobian and residual that differ in their
last digits, so a result's last digits move with the thread count and from one threaded run to the next. On the charged
tube each scalar quantity stayed within QR-08's tolerance (RUL-p888-1, which keeps the threaded assembly); a quantity
near zero compared relative to itself is not shown to. Inside the task manager the BLAS under the direct solver is held
to one thread at run time (threadpoolctl, §2.6): its threads oversubscribe the cores the task manager holds, which made
the quick-start example's solve 2.8 times slower on four cores, and on the tube they buy nothing.

NOTE (QR-10): QR-10 is observed on v1.0's release candidate, Phase 17's release (§8.2.47 AW2; RUL-p1150-21).

NOTE (QR-15): the user documentation and worked examples are delivered from v0.2 by the
documentation track of §8.1, each phase documenting what it ships. VER-45 and VER-46 demonstrate the
documentation part at every release, not the PyPI, DOI or JOSS parts. The JOSS paper is written in Phase 17 and submitted with
v1.0. JOSS asked on 29 December 2026 for more than six months of public history, evidence of use in research and a
statement on the use of AI, and the repository was created on 19 August 2026 (RUL-P12.1-5).

Rationale (QR-02): the reference implementation uses linear velocity and pressure on a mesh from a
different generator with stabilisation active, so two correct codes disagree at the per-cent level
until those differences are matched. The comparison against the published results is the one a
user relies on, because those are the numbers the model is cited for. It needs no licence and no
export, and its reference cannot lapse. It localises a discrepancy less well than a field
comparison would, which is why the Tier-2 benchmarks, which localise to a single term, come first
(§7.1).

### 3.4 Design and implementation constraints

| ID | Constraint |
|---|---|
| **CON-01** | v1 SHALL be restricted to 2D-axisymmetric, steady-state solution. The architecture SHALL NOT preclude a later 3D or transient extension. |
| **CON-02** | Consequent on CON-01, an analyte SHALL be a body of revolution centred on the pore axis (sphere, spheroid, cylinder or revolved profile). |
| **CON-03** | Consequent on CON-01, only the axial force component is meaningful; radial force is zero by symmetry, and the radial stiffness of an electro-osmotic trap SHALL NOT be reported. |
| **CON-04** | Consequent on CON-01, azimuthal averaging of a Cₙ structure systematically widens the constriction, the most conductance-sensitive geometric parameter; residual azimuthal variance SHALL therefore accompany every reduced geometry (FR-06). |
| **CON-05** | All concentration-dependent parameters are driven by one local mean concentration `⟨c⟩` (PHY-01) rather than by each ion's own concentration, as in the source model. This breaks down inside double layers, where local electroneutrality is violated, and SHALL be documented as the origin of residual discrepancy below 0.05 M. |
| **CON-06** | The single production FEM backend SHALL be NGSolve/Netgen 6.2.2608+ (LGPL-2.1); its reach SHALL stay within QR-13's recorded set, so that a second backend stays bounded work (§5.4.1 NOTE). |
| **CON-07** | No component on the end-user execution path SHALL require a C++ compiler, a source build or a JIT toolchain on the end-user machine. |
| **CON-08** | The distributed wheels are serial-only and ship without MUMPS. The default path SHALL need no closed-source component and SHALL use UMFPACK, as NGSolve's wheel provides it, or scipy SuperLU. A solver of Intel's MKL, as the reference model's PARDISO, MAY be registered by a user where the engine can load it (§5.5) and SHALL NOT be a default (§8.2.53 BC12). |
| **CON-09** | The core library SHALL be licensed BSD-3-Clause. LGPL dependencies are acceptable under dynamic linking (NGSolve/Netgen LGPL-2.1, MDAnalysis LGPLv3, PROPKA LGPL-2.1). MPL-2.0 dependencies are acceptable used unmodified as separate packages (gemmi, the mmCIF reader of the `structure` extra). A dependency of the workbench's front end SHALL be under a permissive licence, or under the LGPL or the MPL-2.0 redistributed **unmodified and as a separate file** loaded at run time, beside its licence texts and a notice naming its corresponding source, which the repository and the source distribution carry verbatim; nothing in the library SHALL be linked against it. PyQt SHALL NOT be used, being GPL-3 or commercial only. |
| **CON-10** | Gmsh (GPLv2+) SHALL be an optional backend only; the default path SHALL NOT link Gmsh, and the core library SHALL remain functional without it. |
| **CON-11** | SuiteSparse UMFPACK is GPL-2+, so an installation defaulting to UMFPACK carries GPL obligations even though the library does not. The core library SHALL remain BSD-3 and SHALL NOT itself depend on UMFPACK, which it reaches only through NGSolve's wheel; an installed workbench SHALL default to NGSolve's UMFPACK, scipy SuperLU remaining selectable at runtime, and `nanopnp --env` SHALL state the resulting GPL-2+ obligation. The default follows the §6.6 measurement: SuperLU did not factorise the reference-sized problem at all, so a SuperLU-default installation could not run the published case. |
| **CON-12** | Meshing components with distribution-restricting licences SHALL NOT be depended upon, specifically Triangle (and MeshPy, which wraps it) and TetGen 1.5 (AGPLv3). |
| **CON-13** | SHALL support Windows, macOS and Linux on desktop hardware, and Linux for headless and HPC execution. |
| **CON-14** | The repository SHALL carry a `CITATION.cff` pointing at the Nanoscale paper and the software DOI. |
| **CON-15** | The library, the command line and the workbench SHALL reach no host other than the user's own machine but through a command or a setting that the user gave for that purpose, and SHALL send no telemetry (WB-109; RUL-P8.4-10; RUL-p1150-16). |

NOTE (CON-01, what stands for the 3D extension; §8.2.53 BC5; §8.2.62 BL4; RUL-P6.19-1 to RUL-P6.19-3): that
the architecture does not preclude 3D is held by benchmarks of Tier 2 that solve on a 3D mesh, each under a planar
3D measure: VER-13's cylinder, VER-83; VER-17's uncharged pore with the potential and the ions and no flow, VER-84;
and the flow: the double layer and the Stokes flow held to VER-14's Rice and Whitehead profile on a 3D tube,
VER-86, and the five fields of `pnp-ns` on the small charged pore held to its axisymmetric twin, VER-87. 3D is
reached by those benchmarks alone: the case schema offers no 3D geometry, stage 6's adapters refuse a 3D mesh of a
case, and a measure SHALL refuse a mesh of another dimension than its symmetry's wherever it is given one, the
axisymmetric measure a 3D mesh. No kept test solves the forces or the corrections in 3D, and the forces refuse any
measure but the axisymmetric one. A trial measured the
cost: `pnp-ns` solves on a 3D mesh with no change to the code, a solve on VER-17's pore at `R/6` taking 117 s and
1.6 GiB and one step at `R/12` 54 s and 3.1 GiB (`knowledge/06-numerics-fem/06-linear-solvers.md` §6.3);
`epnp-ns` runs there, its wall distance converging only as the wall's mesh is refined and its solve taking 13 times
`pnp-ns`'s on one mesh. The corrections' price is kept for the round that plans N4 (RUL-P6.19-2).

NOTE (CON-07, an optional accelerator; FR-55; RUL-p1150-5): the trajectory kernel of FR-55 is written in NumPy,
which is complete on its own and is what an install provides, so CON-07 is met: no component that the end-user path
requires needs a compiler, a source build or a JIT toolchain. The kernel MAY use a just-in-time compiler where the
user has installed one, as the author chose on 18 December 2026; that path SHALL NOT be a default, and a test SHALL
hold the two paths together from one seed, within the tolerance and with the source of the noise that Phase 14's plan
names.

NOTE (CON-09, a font; WB-21; WP0.1299's plan, D8): a font that the workbench's front end ships SHALL be under a
permissive licence or under the SIL Open Font Licence 1.1 (OFL-1.1), which asks that the font is not sold by itself and
that its licence goes with it. It SHALL be redistributed unmodified, as the file that a named release or package holds,
beside its licence text and a notice that gives its source and its checksum. The OFL-1.1 licenses the font alone, so
the library stays under the BSD-3-Clause.

NOTE (CON-08, CON-11): the library's default is `numerics/linear.py:DEFAULT_SOLVER`, `"umfpack"`; the
workbench ships no bundle (§8.2.17 S12). `src/nanopnp/THIRD-PARTY-LICENSES.md` is the installation's licence
notice, `nanopnp --env` names its path (REV-141), and `nanopnp gui --selftest` fails naming it where it is
missing.

### 3.5 Exclusions

Outside the scope of v1.

| ID | Exclusion |
|---|---|
| N1 | Physics outside electrolyte transport in nanopores, shipped or validated by the project. The kernel and the registrar are neutral to the physics: an installed package may register terms and models of another physics (FR-40), which bring their own tests, a term stating the case that verifies it or reading unverified (FR-45). The project ships, documents and validates electrolyte transport in nanopores alone, and generalises nothing before a second domain brings its own case (RUL-6.17-4; RUL-P7.1-4). The reaction mechanism of FR-51 is general in the same sense: the mechanism ships, the project validates the chemistry of the electrolyte, its buffers and the pore's titratable groups alone, and a rate law that a case writes or an installed package registers brings its own tests or reads unverified (FR-45; RUL-p1150-11). |
| N2 | Molecular dynamics. MD is an input; the product consumes trajectories and does not produce them. |
| N3 | Time-dependent or transient solution of the continuum fields, which stay steady (CON-01), and an event trace computed from one. One time-dependent result is admitted from Phase 14's release: an analyte's overdamped trajectory computed from the forces and currents that a series of steady solves tabulates, with the dwell times, the trends and any current trace reconstructed from it, each with its band (FR-55; RUL-p1150-5). |
| N4 | Full 3D solution. The architecture must not preclude it; v1 does not ship it. Benchmarks of Tier 2 solve in 3D, the flow among them from WP6.18, and no case file offers it (CON-01's NOTE; §8.2.62 BL4; RUL-P6.19-1). |
| N5 | Flexible or deforming analytes, and analytes off the symmetry axis. |
| N6 | Parameterisation of corrections from MD. The product consumes correction parameter files; deriving new ones is a separate, later tool. |
| N7 | COMSOL file import or export. |
