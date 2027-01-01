---
type: Specification
title: "5.3.5 Project folder"
description: "Specifies the workbench project: a plain folder of models, studies, inputs, runs and sweeps, and how a case file imports into it and a project exports."
---

#### 5.3.5 Project folder

NOTE (the project, FR-32, FR-34, FR-35, FR-39, IF-02, QR-08; §8.2.17 S11; §8.2.31 AG6; WB-54, WB-60; §8.2.33 AI9
to AI14; §8.2.38 AN5; §8.2.45 AU3; WP5.19, WP5.21; WB-13, WP8.04): a workbench
**project** is a folder: `nanopnp-project.yaml` (`nanopnp/project/v0.10`, which holds the item index, the open items, the current item,
the workbench's `workspace` (the frame's sizes and folds, the assistant's column among them only where it was opened or moved, the suite shown and each suite's dock, a tree of view ids), the project's settings and the molecular model each continuum model
is built alone over where one was chosen (`built_with`; §5.3.1's NOTE on model files), each molecular model's
layers where they were set (`layers`, one to eight a model, which a rename carries, a deletion drops, an export
holds and the history undoes, a file without the key reading as one with none; a layer's `shown` is written only where
it is `false`, which hides the layer; WB-125, WB-163; RUL-8.14-4, RUL-0.1201-2), each study that is gone while runs of its own are kept (`deleted`, below, written only where
it holds a name), the project's identity (`identity`, below), and no physics), `models/molecular/`,
`models/continuum/`, `models/physics/`, `studies/`, `results.yaml` (below),
`plugins/<plugin>/<noun>/` (the items of a kind a workbench plugin adds, below), `inputs/`, `runs/<study>/<run>/`, `sweeps/`, `store/` and `notebooks/` (the Marimo notebooks the workbench writes, `<group>.py`, below; WP8.25; and those of chosen runs, `<name>.py`, below; WP15.03) and `agent/actions.jsonl` (the record of an assistant's actions, below; WP15.02), and `agent/requests/` (the solves that an assistant asks for, below; WP15.03). An item's name is its file's stem and its `name:`, and matches `[A-Za-z0-9][A-Za-z0-9._-]{0,63}`; a project file
whose index holds any other name is refused on reading, since such a name could lead out of the folder (RUL-p957-6).
A project file under `nanopnp/project/v0.6` or `nanopnp/project/v0.9` SHALL be refused, naming the file, that identifier
and the present one, and what to edit: copy the folder, declare the present identifier, and delete each of
`library.comparisons`, `layout` and a comparison among the open and the current items that the file holds. Where
`library.comparisons` names any, the refusal first says to open the project's results once in version 0.9.0, which reads
both identifiers and moves the comparisons into `results.yaml`; this version neither reads nor changes a `comparisons/`
folder. No byte of the project changes. The user's own library, below, is such a project and is refused in the same
words, the project's models and the presets still listed. The workbench, started with no project named, passes over a last project that does not read,
gives the refusal in the log and starts with none (RUL-0.1151-5; VER-109).
`renames.yaml`, beside the project file, lists each rename of a model as `{kind, from, to}`, in the order they were
made: `Project.models.rename` appends to it, an export copies it, and the history does not track it, so an undone
rename leaves it. By it a run, whose record keeps the name its model had, finds the model: the one of that name where
the project holds one, else the first held one the renames lead to from it, else the nearest they lead to in either
direction (FR-50; WP8.31). The **user's own library** of models is a project folder that holds models, their inputs and
no study: `$NANOPNP_LIBRARY`, else the folder the user's setting `library_folder` names, else `library/` in the user's
nanopnp folder (`$NANOPNP_CONFIG`, else the operating system's configuration folder). A settings file that does not
read, or a folder in it that is not absolute, counts as no setting. The window, the command line and Python read the
same (`core/paths.py:library_root`; RUL-8.31-1; WP8.32). While the variable is set, the setting is drawn held with its
reason, and a write of it is refused.
The folder is the truth: a file the index lacks is appended on opening, in memory alone where the caller asks to write
nothing (`Project.open(…, index=False)`), and an indexed name without its
file is a problem, never a refusal to open. A workbench plugin's kind of item, `<plugin>:<noun>` (§5.5), is files of the project as a model is
(RUL-8.23-1; WP8.23): an item is `plugins/<plugin>/<noun>/<name>.yaml`, its `name:` its stem, indexed by kind under
the project file's `library.plugins`, which a kind with no item leaves unwritten. `Project.plugin_items` makes it of the
kind's template, clones, renames (with its place among the open items and the current one, its views leaving the
saved dock) and deletes it, and writes it once the kind's model, where the kind gives one, takes it. An indexed name
with no file and a file the kind's model refuses are each a problem in the kind's suite; an export and a move copy
each item's file as it is, gathering no input file it names; the workbench's history tracks it as it tracks a model.
A project opened without the plugin keeps the files and their index, indexes a file found in such a folder, lists
none of them and accepts no change of one. A run is `runs/<study>/<short key>`, and
`upto-<stage>-<short key>` when its walk stopped early. A study lists a run only where its record reads
(§5.3.3's NOTE on the run record): a run an earlier version wrote is absent to every screen, to the store's
clean-up and to the export, and running its study again writes the new record over it (RUL-7.03-1). A continuum model's charge built alone in the
meso suite (`Project.models.charge_case`) writes its record in the store, as
`store/runs/<model>-upto-charge-<short key>`, from which its deployed charge is drawn; the store's
clean-up keeps it while its key is the model's (§8.2.42 AR8). A sweep's workers hold the project's store with its
`runs/` and `sweeps/`, so its runs lie in `runs/` however many workers ran it. A run that an earlier
release's parallel sweep left in `store/runs/` is no run of the project, and nothing looks for one (RUL-0.1151-5).
`api.Project` is the library's whole
interface to it; the command line and the workbench add none.
A change of a project, of its project file, an item or its results, SHALL hold the project's lock,
`store/.locks/project`, an exclusive file lock as the store's (§5.3.2), and read the project file again first, so two
programs with one project open both keep their changes; where both set the same key the later wins (RUL-p957-3). A
change that raises leaves the file, and one that changes nothing writes nothing. The operating system frees the lock of
a killed program; a change waits 10 s for another program's, then is refused; where the folder or its file system
gives no lock, the change goes on after its read. A project file that does not read refuses each change, naming the
file, is never replaced, and is the first of `Project.problems`, with no item. A rename and a deletion remove the old
file only once the index is saved, under the same lock. A save to the user's library holds the library's lock too, from
its look at the name to the library's index saved, and a save that fails leaves the library and the project as they were;
only a library that the save itself made is taken away, and a save that had opened it, still empty, makes it again.
A copy may take minutes, so no copy of a file SHALL be made while the lock is held: an import, an embed, a model taken
from a library, saved to it or updated from it, `Project.inputs.add` and `Project.results.add_dataset` first copy each
input file into `inputs/` under a hidden name (`.<file>.<process>.<token>.partial`) and hash it, and under the lock
give the copy its name. A file that has the name already is hashed before the lock too, and again under it only where
its size or modification time changed.
An import that is refused or stopped removes the copies and the files it placed, and no other program's. A copy that a
killed program left under such a name is no input, no export takes it, and the next import clears it once it is 24 h old.
One that an earlier release left under a name without a token is not looked for, and is exported as any other file of
`inputs/` (RUL-0.1151-5).
A case file **imports** into a project (`Project.import_case`, `nanopnp project import`) split by the
ownership table of §5.3.1's `models:` NOTE into a molecular model, a continuum model, a physics model and a study, and the
study resolves to the case it was split from, so every stage's key but the first is the original's.
A value the case writes as an expression stays in the study, and the model that owns it holds its resolved
number, so the models form a case alone.
A case whose `models:` names files imports those files too, each under its `name:`: an identical file
is reused, a different file of a taken name is stored as `<name>-2`, and the study names the copies. An
input file is **copied** into `inputs/` and written relative to the item, or **linked** where it lies
(`link=True`) and written absolute; `Project.inputs.embed` copies a linked input in and rewrites each item that
names it. A CSV of points that a study's sweep names (§5.3.4) is an input too (RUL-8.29-2; WP8.29; VER-123):
`Project.inputs.linked` SHALL list one outside `inputs/`, whether or not the file is there, and `embed` SHALL copy it in and
write the sweep's `csv:` as `../inputs/<name>`. An input is copied whole before it takes its name, as above, so a copy that fails leaves no file. The copy, and each model and
study written, is flushed to the disk before it takes its name, as a store entry is (§5.3.2). A different file of a
taken input name is refused, naming both. A key hashes an input's
contents and not its path (§5.3.2), so neither choice moves a key. `Project.inputs.fetch` (`nanopnp
project fetch`, WP8.14, WP8.19; WB-109; RUL-8.19-8) downloads an entry by its PDB ID, four characters, a digit then three letters or
digits, from `$NANOPNP_STRUCTURE_SERVER` (by default `https://files.rcsb.org/download`) into `inputs/` as
`<id>.cif.gz` or `<id>.pdb.gz`, whole or not at all, and none over 1 GiB as sent. With `assembly=k` it takes the entry's biological
assembly *k*, as mmCIF alone, written `<id>-assembly<k>.cif.gz`. With `source="opm"` it takes the entry's file from the
OPM database, `<id>.pdb` at `$NANOPNP_OPM_SERVER` (by default `https://biomembhub.org/shared/opm-assets/pdb`), and writes
it compressed as `<id>.opm.pdb.gz`, its text unchanged; the file is the whole protein placed in its membrane, whose centre is z = 0 and whose normal is z.
RCSB SHALL be the default. A choice that the source does not hold is refused before any request, and a fetch from OPM
SHALL ask the user to cite the database's paper.
A preparation SHALL take the height of the registration centroid (FR-37), 0 where none is given, or keep the source
file's: z = 0 of the prepared file is then the point where the pore axis, through the centroid of the C-alphas kept, crosses the source
file's plane z = 0, whichever end is *cis* (WP8.19; RUL-8.19-8; VER-116 (a)). A height given with a kept one, 0 included, and an
axis within 10⁻³ rad of level are refused. The preparation record holds the height that resulted and whether it was `typed` or the `file`'s.
The workbench SHALL keep the height of a file from OPM, known by its name's ending `.opm.pdb.gz`, until the user types one, show the height that
results, and keep the file's again where the typed one is removed; of any other file it takes the membrane's centre (WP8.19; VER-116 (n)).
It SHALL warn where a file from OPM keeps its height and the membrane of the study that names the model is not centred at z = 0.
A prepared structure (FR-37) names each chain by one character, as a PDB file's chain column holds one (WP8.19;
REV-8.14-1; VER-116 (a)). Where every chain kept has a name of one character, the names stand. Otherwise each protein chain of the source
file, those left out included, SHALL take a character of its own in file order, as stage 1's export gives them, and the
preparation record's `chain_names` gives the source's name by character; a file of more than 62 such chains is refused. A molecular
model that names a prepared file names its chains, `structure.source.chains`, as that file does. The workbench SHALL write them so in the
write that names the file, show and tick them by the source file's names, and give them those names again where the model comes to name another file. It
SHALL do the same, in that write, to the chains of each linked variant that holds chains of its own and reads the file through the model, one
refused for another value included; every file is written or none. `all` names the chains that the model's own file holds: the
workbench SHALL tick those alone, and SHALL write chains ticked beyond a prepared file's by name, which stage 1 refuses until the
structure is prepared again.
A study is made by `Project.studies.new`, which pairs one model of each kind by name, and edited value by
value: `Project.studies.set_value` sets a key the study owns, an override of a value its model gives, or
`models.<kind>` to another model of the project by its name; `Project.studies.set_variable` defines a variable
by its value or its expression, with its unit; `None` removes each. Each writes the study only when it
reads as a case, so a refused value leaves the file's bytes. A file written by hand may hold two refused values: a study
already refused at the path set is written where only another path is refused after, so that each is corrected in turn.
A value its models cannot run with is written and listed among the problems at its path. `Project.first_study` makes
the first study of one structure file, in a project that holds no model and no study (WB-139, WB-151; RUL-8.17-2;
WP8.17; VER-126 (a)): the file copied into `inputs/`, a molecular model of it with the point group C*n* of its *n*
protein chains, a continuum model of the defaults, the shipped physics model `epnp-ns-nacl` taken as from the Library, and
the study of the three. The study and the first two models take the file's name less a final `.gz` and its last suffix, each
character that no item name admits written `-`, cut to begin at its first letter or digit and to hold at most 64
characters, or `structure` where none is left. It is one change, and it SHALL be refused with nothing written over a
project that holds a model or a study, a file that does not read as a structure or holds no protein chain, a PQR file,
which gives no outline, and the name of a deleted study whose runs are kept. `Project.studies.values` lists what the Study suite
shows: each model's exposed values in model order, then each key the study sets, then each other
override, each with its owner, unit, range, the model's value and the study's. `Project.studies.preflight` says what a
run of a study would do (WP8.28; VER-121 (c)): the stages it would build and those the store holds, by the keys a run
takes, the seconds the newest of its runs that built them all took for them, the case paths its file sets, and its
outputs. No stage runs and nothing is written, and a study or a stage a check refuses raises that refusal. A model is edited
in the same way: `Project.models.set_value` sets one value, and `Project.models.set_values` several in one write
checked once with all of them in place (WP8.14; RUL-8.14-5), so a new molecular model's first structure file and its
point group, neither of which forms a case alone, are written together; a refused write leaves the file's bytes,
with the exception made for a study.
The project answers who uses a model (FR-50; WP8.31): `Project.models.used_by` names its studies, the studies whose sweep
names it, its forks and the continuum models paired with it (`built_with`), a copy being no user; `built_on` names what
it follows, was copied from, was taken from and is built alone over; `studies_of` names the studies that name it or a
fork of it, by a sweep too. A model is **in use** where a study or a study's sweep names it, a fork in use follows it, or a
continuum model in use is paired with it, and `unused` lists the others. `delete` refuses a model with any user, naming
each. `tidy` deletes the models it is given in one step, or refuses them all, naming each that a study, a sweep, or a
fork or a pairing of a model not given names.
The project also says which runs are out of date (FR-50; WP8.31). `Project.runs.staleness` reads the models a run
recorded as they are now, under the values its study gave, and a run is **stale** where that is no longer the case it
recorded: a value differs, a model is gone, no longer reads or no longer forms a case with the others, or a parameter
set the run read from a file has other text or is gone. It names each, and raises for none of them; `refused` holds those
of its changes whose value now is a refusal, so that no text a value holds is read as one. In a project moved or
exported a set of the project's own is read at its place there, and a model file that a study names outside the project,
one of another project included, is read where the run recorded it: a model is the project's own only where the run's case stood in
the project that the model stands in. A value the run's
study overrides or writes, or its sweep's point sets, stays the study's whatever its model now holds; any other input
counts by its path; and a change that moves no value, such as a rename, a model's exposed list, the models or the
values of the study now, or the project's place, leaves the run current. A sweep's point is read against the models of
its own run. `Project.runs.stale` lists a study's finished runs that are stale, its sweeps' points among them. A sweep is a
study's where its base is the study's file, or where its plan records the study as `study`, whatever the sweep's own
`name:`; one over another case, as `Session.sweep` writes beside its plan, is the study's whose name it has.
`Project.runs.standing` gives the newest whole run of a study as its files are now: every value of its case, those the
study sets itself among them, is the one the run recorded, and each input file has the text it had. A run whose manifest
does not state the ions' unknown (`log_variables` of the Solver group, §5.3.3) SHALL NOT stand, because the version that
solved it read an unset unknown as the concentrations, under the same case hash (NUM-02; WP12.01). The guided route
takes a run for done by it (FR-36; WP8.17).
`Project.models.impact` names, before an edit, the model's studies and the finished runs that recorded the model or a
fork of it and are not stale, whichever models their studies name now; with the values of the edit, only those it
would make stale. It writes nothing. `Project.models.studies_by_model` and `Project.models.impacts` give every model
what `studies_of` and `impact` give it, the project's files and each run read once; a model whose runs do not all
read is left out of the second (WP8.32).
Two models of a kind are compared, and a study is copied, by calls of the library (FR-50; WP8.32).
`Project.library.differences` lists each case path at which a model of the project and one of the project, the user's
library or the shipped models read apart, with both values: a fork is read with its source's values, and a value a
model leaves out as the schema's default. `Project.library.take` with a study names the taken model in it in the same
change, and takes nothing where the study refuses it. `Project.studies.clone` copies a study and its sweep under a new
name: the same three models and values, and no run; a clone that fails leaves every file as it was. The copied sweep
varies the copy where the source's sweep varies the source, and otherwise the case the source's sweep varies, so that
its points stay the source's. A study made over,
or given, a physics model that admits no ladder, and which sets no `numerics.continuation`, is given `none` with it,
since it could not run otherwise, also where another value of it is refused. No later change of model removes that key; `Project.studies.ladder_off` says where a
study sets `none` under a model that admits the default ladder (RUL-8.32-5).
A study is **deleted** apart from its runs (WP8.17; RUL-8.17-4; WB-153). `Project.studies.delete` removes the study's
file, its sweep's file and its place among the open items, and leaves every run, sweep and stored result. A run is a
study's own where its manifest names the study's file as its case, and a sweep where its plan varies that file, each
known by its last two parts, `studies/<name>.yaml`, since a project may have moved; the points of such a sweep are
among the study's runs. A project's mesh check varies a copy of the study's file, so its plan records the study, as
`study`, and it is the study's own by that record (`ProjectStudies.plan_mesh_check`; WP15.01). A run of another case,
and a sweep of one, a library's sweep of a case held in memory included, are no study's own, whatever name they bear;
such a sweep's plan records no study, and neither does one that an earlier build wrote. While a run or a sweep of its
own is kept, the project file's `deleted` names the study. `Project.studies.relist` takes off a name that is a study again and lists a study whose file
went by another way, as an undo's; `Project.runs.deleted` gives each listed study with what it keeps, and
`Project.runs.kept_of` the same of any name. A new study, a clone and an imported case are each refused a listed name,
since the runs would show as theirs. `Project.storage.clear_deleted` removes the listed studies' own runs and sweeps
and the stored results that nothing else names, holding the store as every clean-up does, and frees the names. A run
that another study's sweep names stays, and so does a stored result that nothing named before (VER-126). The
workbench's history holds the list in no step: an undo or a redo that takes a study away or brings one back relists it,
and the clean-up is no step and empties no history, so the study still comes back after it, without its runs. The
workbench refuses to delete a study, or to undo its creation, while a run of it waits or runs in its queue.
A project that the workbench makes in a folder, the user's library included, starts with nothing that it held for an
earlier project there: that project's queue is stopped and dropped with its log, its undo history, its console and its
notebook server go, and so does each value held for the folder or by an item's name, a plugin's holders' among them
(RUL-8.17-7; VER-126; WP8.17). The project is made only once what the earlier one was solving has ended, since a solve
writes into its project's folder until then; where that takes over 15 s, the project is refused and nothing is made.
So does a project that another program made in a folder where the workbench had one open (REV-8.17-1; WP8.19). A
project's file holds its `identity`, a random hexadecimal string that the library writes when the project is made, and
writes anew in an export, which is a project of its own. Where the workbench opens a folder whose file holds another
identity than the project that it last opened there, the earlier one's solves are ended and all that is held for the
folder is forgotten first, within the same 15 s, or the opening is refused. A file without the key, as an earlier
build wrote, opens as the project held before, and gains none.
The server marks each project that it makes, and a browser tab that shows an earlier project of the folder reloads where
it reads another mark: it then shows nothing that the tab kept of the earlier one, and saves nothing of it into the new
project (RUL-8.17-8). Each write of a page also carries the mark of the project that the page shows, so a tab that has
heard of no change, as one whose connection was lost, writes nothing into the new project: the server refuses the write
before it starts, with "This tab shows another project. Reload it.", and what was typed stays in its box (RUL-8.17-9).
The queue's writes name their project too, since an entry's number names another entry in another project's queue.
A write without a mark, as a script's, names its project by the folder alone.
`nanopnp model` gives these reads, the forks and the library of §5.3.1's NOTE on model files from the command line, each
action a call of the library that takes `--json`; `send-back`, `tidy` and `update` say what they change and write only
with `--yes`, and `list` names a library that is refused beside the models of the others (QR-13; RUL-0.1151-5).
`updates`, and `Project.library.updates` behind it, names what it could not read beside the models whose source has
changed: each library that is refused, whether or not a model was taken from it, and each model that is refused itself or
whose source is. With `--json` both commands give the reasons under `refused`, by the library's name or by
`<kind>/<name>` of the project's model, and the command says that no update is offered only where it read everything
(RUL-0.1151-9).
A project **exports** (`Project.export`, `nanopnp project export`) into a missing or empty folder as
readable files: the project file, with an identity of its own, the items, each `notebooks/*.py` as it is, `inputs/` with each input at its path there and each linked
input copied in and its items rewritten, a sweep's CSV of points copied in as one and its sweep file rewritten,
where one beside the sweep files stays with them and one that is gone refuses the export, each listed run's record, resolved case, manifest and own correction files
(§5.3.2) with its `results/`, each result at its path in the stored report it belongs to, and each sweep's records, each member's run
folder named at its place in the copy, in its member record and its sweep's dataset alike (RUL-8.12-12). The
copied run record names the copy's directory and files, and the copy's store, which goes only with
`store=True`, and keeps the original record's time, by which a study's newest run is found. A result is taken from
the project's own store or run folder, at its place under the one the record names, so a moved project exports whole;
one held nowhere is left out with a warning that names it. The copied run's case
names each input under the project's folder at its place in the copy, in its `case.yaml` and in the case its manifest
embeds alike; the manifest's hash covers neither and is unchanged, and its Inputs group keeps the original's paths
and hashes (RUL-8.12-8). A run read where its record was not written (`pipeline/run/reopen.py:read_run`) takes each input its
case names under the folder its record names, less the run's place there, from the folder the run stands in, where
the file is there, so a moved project's run reads the inputs copied into it; an input found only where the case
names it is read there. The folder where the project stood is read from the paths of the store and the
case that the run recorded too, and from its models' where its case names no project; a run that stands in its project where its record was
written is read as its case names each input, one of another project included. The project is the one that the caller names, else the one above the path given
for the run, else above the place that path leads to, so that a moved project whose `runs/`, and whose `store/`, are
linked elsewhere has its runs read, and exported, from the inputs that it holds (REV-8.31-1). A sweep's member names its run folder absolute, which `ProjectRuns.member` reads as the
project's own `runs/<folder>/<run>` of the same place where that holds a run record, and else as written, so a moved
project's sweep reads its own runs (RUL-8.12-12). `ProjectRuns.sweep_points(sweep)` gives one `SweepPoint` per point
of the sweep's `plan.json`, in its order: its index, id, assignments and wave, its member's status, error, numbers,
seconds and run folder, and whether a failed member was refused by its case or by a check. A point with no member file
is *not run*, and one whose file is no member record is *unread*, which refuses nothing; a plan that does not read is
refused (`SweepPlanError`; VER-121). An input the project cannot find, and two inputs that take one path in the copy, are
refused, naming both, before anything is written. The copy is written beside the destination and moved
into place whole, so a refused or failed export leaves nothing.
`agent/actions.jsonl` is the **record of actions** (FR-56; RUL-15.02-2; WP15.02; VER-140), made at the first call of an
action, and written by nothing else but a workbench, as the user approves or declines a request, below (WP15.03), and for each call of the assistant in its page, one of an action that the page does not offer among them (WP15.04): one JSON object on a line for each call, UTF-8, each line ended by a line feed. A
line holds `schema` (`nanopnp/actions/v0.11`), `at` (UTC, to the second), `actor` (the assistant's program, *the user, in nanopnp*, or, for the assistant in the page, *the assistant in nanopnp* and its model's name; a line written before RUL-p1281-1 says *in the workbench* in both), `action` (`approve-request` or
`decline-request` for the user's own answer, whose `arguments` name what was asked for),
`kind` (`read`, `change`, `delete` or `solve`, the last for an action that starts a solve, and null for a name that is
no action), `arguments` and `outcome` (`done`, `refused`, `failed` or `asked`, the last for a call that ended with its
question to the user still open, in the assistant's program or as a request in the project; WP15.03), and where they
apply `message`, `item`, `before`, `removed`, `outside`, `also` (each other
item that the call made or changed and that its arguments do not name) and `request` (the request, below, that the call
left, withdrew or answered). A line is added under the project's lock and never
changed. The record is no item and no part of the history, and an open workbench does not
follow it. An export SHALL copy it byte for byte, so whoever receives the copy reads each action, its time and the program's
name. A record that is a link, or lies in a folder that is one, is not the project's own: an action refuses it, an export
leaves it out, and `nanopnp agent record`, which prints the record, refuses it too.
`agent/requests/` holds the **requests** (FR-56; RUL-15.03-3; WP15.03; VER-145): the solves that an assistant asks for
where its program cannot show the user a question. Each request has an `id` of 16 hexadecimal digits and up to three
files, each a JSON object with `schema`, `id` and `at` (UTC). `<id>.json` (`nanopnp/request/v0.11`) is the request: the
`actor`, the `study`, `what` of it is to run (`study`, `sweep`, `mesh-check` or `rebuild`), for a rebuild the `run`, and
`call`, 16 hexadecimal digits that each further call for the same run renews, so that one request stands for each. It
says nothing of what the run would build, which the workbench works out. `<id>.shown.json`
(`nanopnp/request-shown/v0.11`) names the `call` whose request a page has read, and answers nothing. `<id>.answer.json`
(`nanopnp/request-answer/v0.11`) is the answer that the user gave in a workbench: `actor`, `study` and `what` as the
request had them, `state`, and where they apply `run`, `sweep` and `message`. Its state is first `declined` or `queued`,
written under the project's lock in the same hold that removes the request and its shown file, so of two answers one is
taken, and goes on from `queued` to `running`, `finished`, `failed` or `stopped`. The 20 newest answers that have ended
are kept, and one that is `queued` or `running` while no workbench holds the budget becomes `stopped` as a workbench
opens the project. None of these files starts a solve. A file that does not read, that names another `id` than its name
does, that names for a rebuild another study than the folder that holds the `run`, or that is or lies behind a link is
passed over. The requests are no item and no part of the history, and an export leaves them out.
A **comparison** is an entry of the results file, below: two run folders of the project, first then second. Its
difference (`post.fields.field_difference`) samples both runs onto one cell-centred
(r, z) grid of about 10⁶ cells over the overlap of their fluids' boxes, each run on the set its quantity
is solved on, and is NaN where either fluid lacks a cell's centre. The difference that a map draws and a project
saves (`plot.data.difference_grid`) samples the same box on cells of two sizes: 250,000 near-square cells over the
close-up of the pore, and beyond it cells as small as 750,000 in all allow, never smaller than the close-up's, about
1 nm across in a reservoir of 250 nm (RUL-8.16-9). Its colours are read from the close-up's cells
alone, which are of one size: centred on zero whatever the values' signs, and reaching the 99th percentile of their
sizes on each side, on the map and in a saved figure alike, unless a range is typed, which is kept (RUL-8.16-16). Its scale is `linear` or `symlog`, since a logarithmic
scale holds no zero: a group whose `scale` is `log` draws its difference and its relative difference on `symlog`, on
the map and in a saved figure, and its form offers and shows that (RUL-8.19-6). The map draws the difference's own contours
(`plot.data.grid_contours`), and the first run's arrows and streamlines, as a saved figure does; it draws no mesh, and
its form offers none. The
saved data hold the cells' edges, `r_edges_nm` and `z_edges_nm`, beside their
centres, `r_nm` and `z_nm`, because an area or an integral over them needs each cell's own widths. From that package, the project's **results**
are one file, `results.yaml` (`nanopnp/results/v0.9`, the release that ships it: §8.2.7 G6; §8.2.47 AW1; §8.2.49 AY1; §8.2.53 BC7) beside the project file, holding no physics: the tree
of results' data (a run, which may follow its study's or the project's newest, a sweep's runs, two runs compared, a
revolution about the axis, a set of runs overlaid, a measured file), definitions (constants with their units, and variables from the library's
list or as expressions parsed as a study's variables are, which read a run's fields, its record's numbers and its
study's variables by name: §3.1's NOTE on a definition over a solved run), probes and cuts, the quantities shown in their
order, and plot groups, each naming its data; a variable is evaluated by the library at each sampled point (QR-13; WB-54,
WB-58, WB-60, WB-61). The file's branches are `data` (each entry an `id`, its `kind` and a `label`: `run`, a
`study` and its `run` folder, or none to follow the newest of the study's runs that reached their quantities, by its record's time (`ProjectRuns.newest_first`, a walk stopped before its solve passed over, as the Study screen's runs are), or with no `study` the newest such run of the project's studies (WB-115);
`sweep`, its folder; `comparison`, two run folders, first then second; `revolution`, `of` a run entry's id; `set`,
`runs`, two or more distinct run folders; `dataset`, a `file` in the project and its columns by header, `x` and `y`
each a `column`, a record `key` (`bias_V`, `current_A` or `conductance_S`) and a `unit`, and `error`, a `column` and a
`unit`, or none: WP8.24),
`definitions` (`shown`, the library's names listed, and `own`, the user's constants and expressions by name, each a
value or an expression with its unit), `probes` (`r_nm`, `z_nm`), `cuts` (`axis` `r` or `z` with `at_nm`, or
`points` with `ends_nm`, two distinct `(r_nm, z_nm)` ends at r ≥ 0, sampled from the first; an `r` cut given at
negative r, the first run's half of a mirrored map, is read at |r|), `quantities`
(record keys in the order shown), `plot_groups` and `defaults_written`, false until the defaults below are written.
A plot group is a `map` (its `data`, `quantity`, `view`, `colour_map`, `range`, `mesh`, `layers`, each of `surface`,
`contours` and `outline` on and `arrows` and `streamlines` a vector's key or none, `relative_floor`, a positive
floor in SI or none, `scale`, `linear`, `log` or `symlog`, and, read where it draws a revolution, `materials`, by a material's name in the mesh its `opacity` from 0 to 1 and a `colour` `#rrggbb` or none, drawn where the field does not map the material and grey where none, each material not named opaque, and `boundary`, the fluid's boundary swept about the axis, the same two keys with the opacity 0.7: WB-118), a `line`
(its `data`, a `cut` and its `quantities`), a `point` (a sweep entry's points as its `data`, a `quantity` and the
`probes` read), a `global` (run, sweep, set and dataset entries as its `data`, record keys as its `quantities`, and
`residuals`, on) or a `section` (its `data`, `quantities`, `measure`, `average` or `integral`, and `current`, off);
every group holds `export`: `figure` `pdf`, `svg` or `png`, `width_mm` 85 or 175, `dpi` 300 or 600, and `data`
`csv`, `npz` or `vtu` (a map's alone), or none, CSV for a plot and NPZ for a map (WP8.24). Each key
added since the file's first release has a default, and a file holding none of them reads as it did. A group
naming an entry, a cut or a probe the file lacks, a `point` group over no sweep, a `global` one over an entry
that is neither a run, a sweep, a set nor a dataset, a map over a set, any group but a global one over a dataset and a
section group over a revolution are refused (WP8.12; WP8.24); a line group over a revolution reads its run's cut. An id matches the item names' pattern and is used once in its list; a folder is relative to the
project; a view is set on a group that draws two runs compared (`mirrored`, `side_by_side`, `difference` or `relative`) and on no
other. The id `shown` is the shown run's: a file's entry `shown` that is no run is renamed `shown-comparison` (then `-2`,
`-3`) at its read, with its map
group and each group naming it, each rename said in the log, and no entry made of a run's or a sweep's folder takes
it (RUL-8.12-13). `Project.results.read` reads the file, an empty one where the project holds
none; `write` replaces it only once the text reads back equal; a file its reader refuses is never written over: each call
raises, naming the file, and the project still opens. `write` also refuses where the file changed since
the caller last read or wrote it through the same object, by another program or another method; `changing()` holds the project's lock over a read and its write, so that both
changes stay (RUL-p957-3). `set_definition` checks a definition's name, unit and grammar
with no run before writing it, and refuses `r`, `z` and `F`, which every run takes. `runs_of` gives an entry's run folders; `problems` lists, apart from
`Project.problems`, each entry whose run holds no record this version reads, each sweep entry whose folder holds no
sweep, each run entry naming a study the project does not index, a set once for each of its runs with no record and a
dataset whose file the project lacks, and none for a run entry following a study not
yet run, which reads no run until it is run; a set gives its runs in order and a dataset none. `definitions(run)` and `values(entry, name, r_nm, z_nm)` evaluate the file's definitions over a run (§3.1's NOTE
on a definition over a solved run). `fields(run)` gives a run's fields, writing its fields file where it is not written from the
project's store and else from the store its record names, so a moved project reads its own. A store that lost the
record of the case's own correction file (§5.3.2) is passed over like one that lost the solve. `definitions` and
`values` read through it. `scale_of(entry, quantity)` gives the lowest and highest nodal value over an entry's runs
in SI, the one scale a map over a sweep keeps at each point. `defaults()` writes the tree's defaults once, where a
run reached its quantities and `defaults_written` is false, from the newest such run's study and what its model
declares (`post.outputs.provided`): the run entry `shown` naming no study, so that it follows the project's newest run (WB-115), an entry per sweep of that study, a map of
the potential, of each ion's concentration where an output needing transport is offered and of `u_z` with the
arrows of `u_m_s` where one needing flow is, the cut `axis` and its line `axial`, the `global` group `current-bias`
over the sweeps whose points vary the bias, and those of `current_A`, `conductance_S`, `transport_number`,
`currents_A` and `bias_V` the run records; it keeps each id the file holds. `api.results.differences` lists each
path at which two runs' recorded cases differ, with each run's value, and `api.results.quantity_differences` each
number both runs record and each species' current (`currents_A.<species>`), in the first record's order, with
both values, the difference and its share of the first's size, none where that is zero (QR-13).
`api.results.compare_runs` gives the comparison of IF-02's NOTE on reading, each run read and checked as
`Session.read` reads it, and its quantity rows are the ones `quantity_differences` selects from.
`api.results.manifest_differences` lists each path under the manifest's groups (§5.3.3) at which two runs' manifests
differ, with each run's value, None where one lacks it (VER-121). `add_dataset(path, x=, y=, error=, id=, label=)` reads a measured file where it lies
(`post.datasets.read_dataset`: the header the first row that is neither blank nor a `#` comment, the cells split by
a comma, a semicolon or a tab, each column converted to SI and refused, naming the column, where the header names it
more than once, where a cell holds no finite number, its unit is of another dimension or an error bar is not above zero, and naming the line, where a quote
opened in a cell does not close there, since that cell would take the points after it, or where a row holds a value past
the header's last named column, since its cells are shifted, while a short row and empty extra cells read), then copies it into `inputs/`
and adds its entry, removing a copy it made where the entry is refused, so a refused file leaves nothing and a
corrected one of its name is taken; `dataset(entry)` reads it. `residuals(group)` gives, for each dataset of a
global group whose `y` the group draws and each line of its sweeps over the dataset's `x`, the line's `ok`
points at the cis-referenced bias (NUM-24's NOTE), read straight between them and never beyond its ends, less
the measured, with their RMSE, MAE, largest size and, where the file gives error bars, χ²; a point beyond the
line's ends is counted as left out and in no sum (WP8.24). An export copies `results.yaml` as it is. `data(group, point=)` gives a plot group's numbers by name, array for array what `export_data` writes as NPZ, and `figure(group, point=, positive=)` its Matplotlib figure, as `export_figure` saves it. A saved map takes its group's `scale`, and over a sweep the one range of all its points (`scale_of`), as the screen's does. On a signed map whose group names no colour map, `positive`, `blue` by default or `red`, is the colour of a positive value: a figure saved from the workbench takes it from the setting *Charge colours*, `nanopnp project figure` from `--positive`, and a copied script and a notebook name it (RUL-8.19-3). `script(group, point=, positive=)` gives a short script that opens the project by its folder, prints the names and shapes of `data`'s arrays and saves the figure by `export_figure` in the folder it runs in, each by the group's id, so it follows the group as the results file holds it when it runs (RUL-8.25-1); `notebook(group, point=, positive=)` gives a Marimo notebook of the same calls in four cells, which opens the project two folders above its own file, names the first run the group draws, relative to the project, and its study, reads that run's fields and ends in the figure, and which runs as a script too (WB-121; WP8.25).
`write_notebook(name, runs)` writes `notebooks/<name>.py`, a Marimo notebook that opens chosen stored runs and also runs
as a script (FR-56; RUL-P15.1-2; WP15.03). It opens the project two folders above its own file and names each run by its
path in the project. It tables each quantity of each run's record as recorded, gives each run's trust summary, compares
the first two runs by `compare_runs` where it names two, and opens the first run's fields. Each cell reads through the
library and none computes (QR-13). The call writes over no file. It refuses, before anything is written, a name that no
item may have, the name of a plot group in any case, whose own notebook has that file, and the name of a Python module
that is installed, which a notebook beside the others hides from each of them that is run as `python <file>`. A plot
group that is given the name later has its *Open in Marimo* refused while that file stands, since its own notebook would
have the same file. It also refuses a run outside the project, a folder without a run record, a run named twice and an empty list. `Project.runs.sweeps` lists a study's
sweeps. `Project.runs.state` is `solved` while a run's solve is in the store, `removed` once a clean-up
took it, and `unsolved` for a walk that stopped short of it. `Project.runs.rebuild` reproduces a run into
the project's store (§5.3.2's NOTE on reproduction), so its stage keys and every scalar it recorded come
back, compared at 10⁻⁶; a drift is returned, naming each value.
`Project.changes` lists each value of an item away from its default (the schema's, or a switch's
validated one) and each study override, with its kind, value, default and the model's value;
`Project.reset` removes the key from the item that sets it. A correction that no file sets is off, so a new physics
model's file sets the six validated corrections and leaves the salt and the bias to the user, `Project.changes` lists each
correction that a physics model's equations read and its file leaves unset, as `none`, and a reset of a correction that
the model reads writes the validated one, in the model or, through a study, in the model that the study reads. A fork's
own value goes back to its source's instead, and the changes of a variant, a fork or a full copy with its parent
beside it, stay its differences from that parent (RUL-8.17-5; WB-154; VER-126; WP8.17). `Project.problems` lists a project file that does not read, each missing file,
mismatched name and item refused on loading, and each study whose case does not resolve, as a study
its own physics model cannot run with (FR-35), with the case path of the refusal and the suite that
owns it. The workbench shows both and computes neither (VER-60).

NOTE (a project's settings, VER-78; WP5.15; §8.2.34 AJ9; §8.2.38 AN2, AN3): the workbench's settings are
one declared list (`nanopnp.gui.web.settings.SETTINGS`): each setting has its section, its scope (the
user's, the project's, or both), its default, its description and search words, and when it applies. A
later package or a plugin adds to the list. From WP8.14 the section *Network* holds *Fetch structures by PDB ID*
(`fetch_structures`), the user's and off by default: only while it is on does Prepare structure offer a PDB ID with its
source and biological assembly, and its fetch, and the server refuses the fetch otherwise, so the workbench reaches no address beyond the loopback unasked
(WB-109; RUL-P8.4-10). From WP8.23 an installed plugin declares its settings through
`workbench_plugin` (§5.5), each `<plugin>.<name>`, listed in a section of its own headed by the plugin's title and read by
the plugin's `context.setting` (RUL-P8.4-1). A user's values, key bindings and themes are per user, in
`workbench.yaml` under `NANOPNP_CONFIG`, else the operating system's configuration folder; each entry is
checked alone, and one that fails, or names no setting, is dropped with a warning, except a value `<plugin>.<name>`
no plugin declares, which is kept as read and written back by each save, so that a plugin removed for a while finds
its values again. A file that does not read as a whole gives the defaults with a warning, and the next save keeps it as
`workbench.yaml.bak` rather than writing over it. A project carries its
own values under `settings:` in its project file, and the project's value wins where the setting's scope
allows; in v0.6 only the store's size cap, the significant figures and the number style allow it. The
project file carries the values and does not check them; the workbench does. The recent projects are per
user, newest first, in `recent-projects` beside `workbench.yaml`. The layout is per project, in
`workspace`, and with no project open in the browser tab's `sessionStorage`; the selection is per tab. The server holds one project for every tab: each write of
the rebuilt workbench's `frame` that acts on the project open, its workspace, a project's setting, a reset, an
import, an export or the open item, SHALL name the folder of the project its page laid out, and the server
SHALL refuse one that names another or none, telling the tab to reload, and act on nothing; opening or
creating a project, a user's setting, dropping a queued entry and *Quit* are not checked (REV-8.04-7). From
WP8.06 a served tool's write, which the host sends for a plugin's form, and a write a view sends with its scene's
context name that folder too, and a plugin's side that changes the project refuses one that names another. `keys`
binds the workbench's commands by their ids, `<owner>:<name>`, and `""` unbinds a command.
