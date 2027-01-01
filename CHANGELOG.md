# Changelog

Every notable change to nanopnp, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the versions are the git tags of
[SPECIFICATION.md](SPECIFICATION.md) §2.7:

- a **release** `vX.Y.Z` closes a phase. A version counts releases in the order they merge, and a
  phase's close takes the next minor version, whichever phase it is (§8.2.67 BQ4). Up to v0.7 one minor
  version is one phase: v0.1 is Phase 0, v0.2 is Phase 1, v0.3 is Phase 2, v0.4 is Phase 3, v0.5 is
  Phase 4 (polish and user testing), v0.6 is Phase 5 (the graphical interface) and v0.7 is Phase 6
  (the cleanup and the kernel) (§8.2.6; §8.2.49; §8.2.51; §8.2.53);
- a **work-package pre-release** `vX.Y.Z-alpha.N` marks a merged work package, which the repository
  tags itself, N counting the merged packages of the open series in merge order (§8.4.1; §8.2.67 BQ11).
  Up to `v0.7.0-alpha.16`, N was the package's number within its phase from Phase 5 (`WP5.02` is
  `v0.6.0-alpha.2`), and a package merged before the previous release took no tag.

The package version comes from the tag (hatch-vcs). A commit between two tags installs as a
development version that names it, for example `0.2.0a11.dev3+g1a2b3c4`, and that is the version
every provenance manifest records (FR-25). The versions were renumbered on 30 September 2026
(`SPECIFICATION.md` §8.2.4 D1): Phase 1's tags were `v0.5.0-alpha.1` to `v0.5.0` and
Phase 2's were `v0.9.0-alpha.1` to `v0.9.0-alpha.9`, names that Phase 8 takes again (§8.2.49 AY2). A
manifest written before then records the old version, told from a later one by its `created_at`, and this file's sections carry the new names. Each entry names the requirements it discharges. The
evidence is in the work package's plan under [records/plans/](records/plans), not here.

## [Unreleased]

The entries of changes not yet folded are notes in [`changelog.d/`](changelog.d/README.md), one per
change; a phase's close folds them into their sections here (`SPECIFICATION.md` §8.2.67 BQ9).

## [0.10.0]

WP15.06: the agent interface tried on a real model, and closed (FR-56, FR-57, IF-02; VER-151 and VER-153,
amended; RUL-15.06-1 to RUL-15.06-7). The last package of the agent interface. No equation, stored result or computed
number changes. The [plan](records/plans/phase-15/wp15.06-the-close.md) records the work.

Twelve tasks with known answers were given to Claude Sonnet 5.6, once in Claude Code over `nanopnp agent serve` and once
in the workbench's assistant. Claude Code did all twelve. The workbench's assistant gave one wrong number in its first
round. After the fix below it did eleven of twelve in the second, with no wrong number, and again in the third, which
tried the changes of the release's review. No solve started without a yes.
[The report](records/project/assistant-trial/report.md) gives each answer.

- **Added**
  - `nanopnp project list` names the newest run that matches each study as it is now, or says that there is none. An
    assistant reads the same, so that it does not give an old current as the present one. This covers single runs and not
    sweeps.
- **Changed**
  - The workbench's assistant is no longer marked *Preview*.
  - `nanopnp project list` says *up to date with its models* where it said *up to date*, because a value set on the study
    itself does not make a run out of date.
  - The questions before a study or a model is deleted say that you can undo it until you quit nanopnp.
  - The message for a value outside its bounds gives the value with its unit, and the message for an unknown choice names
    what you can use.
- **Fixed**
  - The workbench's assistant could give the wrong setting of a study, because the model had miscounted a list. It now
    names the entry that it means, and a number that it gives by its place in such a list is not linked.
  - Numbers that the assistant writes out as words are marked in Dutch too, and so is a Dutch sign or unit beside a number
    that it links.
  - A press on a step's card of the guided route could be lost while the step's screen was still being drawn, because the
    card then moved. It now shows only once its button or field stands still, or after 4 s. Earlier versions have this
    fault too.
  - A structure whose last residue names its oxygens as GROMACS does (`OC1` and `OC2`, or `O1` and `O2`) no longer stops
    at the protonation. Where nanopnp computes the density, it still refuses these names
    ([REV-15.06-3](records/project/review/REV-15.06-3.md)).

## [0.10.0-alpha.12]

WP12.02: the water keeps its mass, the averages inside the pore, and the public reference files (PHY-07, FR-61; VER-154 to
VER-157, new; RUL-12.02-1 to RUL-12.02-7; OPN-01 and REV-7.09-1 closed). The stored check numbers move by at most 0.036 % in
a water flow and 0.007 % in a current. The
[plan](records/plans/phase-12/wp12.02-the-pores-averages-and-the-reference-files.md) records the work.

- **Changed**
  - The flowing water keeps its mass by default. Where a case solves the flow with a density that varies with the salt,
    `physics.density_continuity` is on unless the case states `false`, which keeps the water's volume instead and gives the
    earlier numbers. A stated `false` is now recorded as a departure from the validated default.
  - Such a case is solved again when it is next asked for. A study whose model states the term off is also run again; its
    stored solution is found and used.
  - `nanopnp reproduce` compares a list number by number, within the tolerance. A run whose recorded case states the term
    off, as an earlier version wrote it for each study and sweep, is still reproduced by its numbers.
  - A solve under `willems2020` with the term on is not taken from a store that an earlier version filled, because its
    grad-div term has changed.
  - The continuation ladder accepts `physics.density_continuity: true`. It refused the setting before.
  - The refusal of a supplied charge map that is finer than the mesh names `inputs.charge.deposit` as the way out.
  - The command line and the figures' tables print a list of more than eight values as its length.
  - In the workbench, Study's *Differences* names each number as Analysis does, *current* where it wrote `current_A`, with
    the key in the tooltip.
  - For extensions that register a stabilisation mode: the record `FlowState` that the mode is given has a new field,
    `dilation`, the continuity's residual over the density. The grad-div term of `willems2020` penalises it, so that it no
    longer pulls a flow that keeps its mass off its solution.

- **Added**
  - Four words of `outputs`, none on by default. `pore_averages` gives each ion's mean concentration inside the pore,
    `pore_charge` the ions' charge there with its parts beside the wall and beyond it, `pore_potential` the potential
    averaged over each cross-section with its peaks, and `water_conductance` the water flow over the bias, which is `null`
    between reservoirs of unequal salt. The first three
    work on any pore whose mesh names its `wall`.
  - `inputs.charge.deposit: true` hands the charge of each grid point of a supplied map to the mesh cell that holds it, so
    that a map finer than the mesh keeps its whole charge. It is off by default.
  - The published ClyA-AS model's results, the measured currents and the pore's fixed charge, in
    `data/reference/clya-as/`, each with its source, units and signs. The measured currents name who collected and who
    analysed them. The page beside them asks a reader to cite the paper.

- **Fixed**
  - A structure no longer stops at the protonation stage where PDB2PQR turns a side chain to clear a clash with a
    hydrogen that it added, as it does to `GLU 246` of the prepared 2WCD at pH 4.5 (PHY-16, VER-57). The side chain is
    used where PDB2PQR put it, in a produced frame and in a supplied `inputs.pqr`, and the run warns and records each
    turned residue. A turn that pulls the terminal oxygen of a chain's last residue out of place is refused by name, now
    also where PDB2PQR rebuilt that side chain from Cβ, which passed unseen before.

## [0.10.0-alpha.11]

WP15.05: the screens of the assistant in the workbench (FR-57, QR-16; VER-153, new; RUL-15.05-1 to RUL-15.05-9). The
fifth package of the agent interface. No equation, stored result or computed number changes. The
[plan](records/plans/phase-15/wp15.05-the-assistants-screens.md) records the work.

- **Added**
  - An assistant in `nanopnp gui`, in a column at the right of the views. The button *Assistant* in the title bar opens it.
    You ask about the open project, and it reads runs, compares them and edits studies and models. It is marked *Preview*
    until it has passed a trial with a real model service. The
    [guide's new page](docs/guide/workbench/assistant.md) says how to set it up.
  - The section *Assistant* of the settings, with the address, the format, the model and the key of your model service, a
    list of what is sent, and the switch for the open project. The assistant is off until you use the switch, and nothing
    is sent before that.
  - A card for each edit, with the value before and after and *Undo*. A deletion waits for *Delete* or *Keep*, and a solve
    for *Approve* or *Decline*, on a card of its own too.
  - A link on each number that comes from a stored run or a setting, and a mark on every number that the model wrote
    itself.
  - *Compare in Analysis*, which adds a comparison that the assistant made to the project's results.
  - The view *Sent data*, which lists every request of a conversation with the exact text that was sent.
  - A dot on the button *Assistant*, which says that the assistant has answered or needs your approval.
- **Changed**
  - A project that was saved with the assistant open, or with its width changed, cannot be opened by an earlier version
    of `nanopnp`.
  - The dialog and the tab for an assistant's requests, and the question that `nanopnp agent serve` shows before a solve,
    use plainer words. They name each stage in words, such as *quantities* where they said *qoi*.
- **Fixed**
  - A link to one section of the settings opens it without drawing the other sections first.
  - *Show value* puts the focus in the field also where it first has to unfold the properties.

## [0.10.0-alpha.10]

WP0.1127: interactive explainers in the documentation, and migration as a term with a switch (FR-23, FR-25, FR-40,
QR-12, QR-13, QR-15; VER-130 to VER-133, new; PHY-04, PHY-22, NUM-24, NUM-26 and VER-46 amended; RUL-0.1127-1 to
RUL-0.1127-26). The documentation gains two pages that a reader operates. The
[plan](records/plans/standalone/wp0.1127-interactive-explainers.md) records the work.

- **Added**
  - *Explore*, a section of the documentation with two interactive pages on a ClyA pore. *Equations and current* switches
    parts of the model off, and *Voltage and salt* moves the conditions. Each shows the current, what carries it, and the
    maps of ions, potential and water, from solves made in advance. The numbers are an illustration and not a prediction,
    and each page names its mesh and the version that computed it. A guide says how to add a page.
  - The README and the documentation's front page show an animated figure of a voltage sweep through ClyA: the maps of the
    ions, the potential and the water beside the current–voltage curve. It rests at each solved voltage and interpolates
    between them, and stands still for a reader who asks for reduced motion.
  - The case key `physics.migration`, true by default. False removes the drift of the ions in the electric field, for
    teaching. It is a deviation in the manifest, the continuation ladder refuses it, and the electrostatic models take it
    true alone. *Equations* in `nanopnp gui` has its switch.
  - `by_term=True` for `section_currents`, on a run and in a project: the current that each term of an ion's flux
    carries, such as diffusion or migration.
  - A sweep's record of a refused member holds the check, its value and its place, beside the message.
- **Changed**
  - The README names the switches of the model that the program has, and says that the rectification takes a voltage
    sweep.
  - The schemas are `nanopnp/case/v0.10` and `nanopnp/physics-model/v0.10`. Files under `v0.6` and `v0.8` still read. A
    case's own hash moves once with the identifier. No stored result does, and a state that an earlier version solved
    still opens.
  - The term *Nernst–Planck* holds the ion equation and its diffusion, and the drift is a term of its own, *Migration*.
    *Migration*: a list of `physics.terms` in an earlier file is read as naming it. Where you change the `schema` line
    yourself, add `Migration` after `Nernst–Planck`. A sweep's axis over `physics.terms` is not changed for you: add the
    name to each of its lists.
  - A package that declares a whole model with `ModelDeclaration` states the new switch too. *Migration*: add
    `"migration": (True, False)` to its `switches`, or `(True,)` where the model needs the drift. A package that registers
    a variant or a single term changes nothing.
  - Where nothing drives an ion, as without migration between equal reservoirs, a sweep gives a note in place of the
    rectification ratio, and the conductance, the transport number and the slope conductance are null, because the
    currents are round-off.

WP0.1151: the code base tidied before the next phases (IF-03, IF-05, FR-32, QR-13, QR-14; VER-134, new; VER-29, VER-47,
VER-49, VER-93, VER-109, VER-112, VER-115 and VER-133 amended; RUL-0.1151-1 to RUL-0.1151-15). Files of earlier versions are
refused and no longer converted, the repository's own tools leave the installed package, and every long module of the library
and of the workbench's front end is split. The author then had seven open points settled (RUL-0.1151-8 to RUL-0.1151-14) and
two faults of the map fixed. No equation, stored result or computed number changes. The [plan](records/plans/standalone/wp0.1151-tidy-codebase.md) records the work.

- **Added**
  - The refusal of a file from an earlier version names the identifier that the file declares, the present one and the lines to
    edit, and leaves the file as it is. *Files from earlier versions*, a section of the guide, gives the steps for a case, a
    physics model, a project, your own library and a finished run.
  - `Staleness.unread`, the refusal of a run that this version cannot read. `Project.runs.stale` lists such a run as out of
    date, and the other runs of its study still compare.
  - Checks that stop a change to this repository: a warning that no filter names fails its test, unused code fails the front
    end's build, ruff and mypy report more kinds of fault, and a source file holds at most 1,000 lines, except three
    development tools that a list names, which may not grow. `CONTRIBUTING.md` describes them.
  - `Project.library.updates()`, the project's models whose library source has changed, with the reason for each library or
    model that could not be read.
  - A field document may name a CCP4 file with the suffix `.map`, which was refused before.
- **Changed**
  - CCP4 and MRC density maps are read with gemmi, because the reader before it relies on a setting that a later NumPy will
    drop. Every map keeps the values, origin and spacing that it had. *Migration*: six kinds of file that opened are now refused,
    each with its reason: complex numbers, a map word whose fourth byte is no space, axes that are not 1, 2 and 3 once each, an
    extended header over 4 MB, a compressed file whose name does not end in `.gz`, and a field document's data file whose
    `format` is not what the file holds. Maps are written as before.
  - The workbench keeps the trailing zeros of a number that a build or a run computed or recorded: a current of 48.00 pA stands
    beside 47.99 pA, where it read 48 pA. A value that you typed is shown as before in the forms, and
    a run's own record of one, such as its bias, keeps the zeros too. A plugin's `look.text` and `look.words` keep the zeros
    too, unless it passes `exact=True`.
  - The glossary's *Switch* is now *Changed setting*, with the same meaning. A plugin that names the term's id writes
    `changed-setting` in place of `switch`.
  - `nanopnp model updates` names each library and each model that it could not read, also under `refused` with `--json`, and
    says that no update is offered only where it read them all.
  - The project file's schema is `nanopnp/project/v0.10`, without the key `library.comparisons`. *Migration*: a project made
    with 0.10.0-alpha.1 or earlier is refused. Copy its folder, set the `schema` line and delete the keys that the refusal
    names. Your own library of models is a project folder too, so it needs the same edit. Until then the Library shows the
    project's own and the shipped models without it.
  - *Migration*: a case or a physics model under `v0.6` or `v0.8`, made with 0.9.0 or earlier, is refused. Set the `schema` line
    to `v0.10`, and add `Migration` after `Nernst–Planck` where the file lists `physics.terms`. Cases and physics models made
    with 0.10.0-alpha.1 still open.
  - A run solved from a case of 0.9.0 or earlier is refused too, and no longer stands for its study. Open it in the version
    that solved it, or solve its study again.
  - Where the last project is refused, `nanopnp gui` starts with no project and gives the refusal in the log.
  - `nanopnp model list` reads the project's models, your library and the shipped models apart. A library that is refused is
    named, and the others are still listed. With `--json` the refusals stand under the new key `refused`.
  - The workbench's server is the module `nanopnp.gui.workbench.server`, which was `nanopnp.gui.web.server`. *Migration*: a
    script or a desktop wrapper that runs `python -m nanopnp.gui.web.server` runs
    `python -m nanopnp.gui.workbench.server` instead. `nanopnp gui` is unchanged.
  - 31 long modules, such as `nanopnp.io.case` and `nanopnp.pipeline.run`, are now packages of the same name. Every name in the
    Python reference is still imported from where it was. The front end's seven long files are split too, with no change in
    what the screens do.
- **Fixed**
  - The workbench's map no longer says that its marks were refused when a newer read of them has succeeded.
- **Removed**
  - The conversion of cases, physics models and projects of 0.9.0 and earlier, and of the comparison files in a project's
    `comparisons/` folder. To keep such comparisons, open the project's results once in version 0.9.0 first, which moves them
    into `results.yaml`.
  - `nanopnp project adopt-runs`, and `adopt` and `strays` of `Project.runs`, which moved the runs that a parallel sweep of an
    earlier version left in `store/runs/`. *Migration*: run the command in version 0.9.0 before you edit the project file, or
    solve that sweep again.
  - `nanopnp.cli.reference` and 17 modules of `nanopnp.validation`, the tools that only this repository's tests, scripts and
    documentation use: `apbs`, `case_leaves`, `charge`, `costs`, `errors`, `examples`, `findings`, `geometry`, `ledger`, `logs`,
    `mms`, `modularity`, `okf`, `paper`, `speedup`, `stability` and `terms`. They are now in `src/nanopnp_dev/`, which is not
    installed. `nanopnp validate` is unchanged.
  - `nanopnp.gui.workbench.jobs`, which is now `nanopnp.gui.web.jobs`. `nanopnp.gui.workbench.forms` and
    `nanopnp.gui.workbench.interface` still export every name that the plugin guide documents.

WP0.1173: the development records apart from the documentation (VER-79 amended; RUL-0.1173-1, RUL-0.1173-2). The program
and its results do not change. The [plan](records/plans/standalone/wp0.1173-separate-development-records.md) records
the work.

- **Changed**
  - The plans, code reviews, review items and design rounds that the development sessions write are in a folder of their
    own, `records/`, and `docs/` holds only documentation. The website keeps every page and its menu, and no longer
    carries about 54 MB of design files that no menu showed. A link from outside to one of these files at its old address
    on `main` stops working.
  - The design rounds' 344 screenshots are on the branch `design-rounds`, so a checkout falls from 172 MB to 76 MB. A full
    clone stays as large as it was. GitHub's "Source code" download leaves out the whole of `records/`.

WP0.1201: the workbench's screens lose the small faults that earlier reviews left (FR-31, FR-32, IF-09, QR-13, QR-16; VER-142,
new; VER-102, VER-103, VER-106, VER-107, VER-112, VER-114, VER-116, VER-117, VER-121 and VER-125 amended; RUL-0.1201-1 to
RUL-0.1201-3). A layer list takes one line a layer, views stand one under another in a narrow window, Analysis opens on a plot,
and technical names explain themselves. No equation, stored result or computed number changes. The
[plan](records/plans/standalone/wp0.1201-screen-items.md) records the work.

- **Added**
  - A layer of a structure can be hidden. It keeps its values, draws nothing and adds no colour bar.
  - The (i) symbol beside a technical name in a form gives its meaning, with *Read more*, a link to the guide's section. The
    glossary has 17 new entries.
  - The table *Numbers* in Analysis: the quantities that differ between two compared runs, with both values, the difference
    and its share of the first. It replaces the sentences in the comparison's form.
  - *Open in Runs* in the form of a plot group that draws one run.
  - The mark of a blocked tool says why it is blocked, in the tree, on the project map and in the tool's form.
  - The drawer of a narrow window has a *Close* button, and leaves the title bar and the suite bar in sight.
  - The charge map draws the pore's outline.
  - In the plugin interface, still version 0: a table's row takes `folds`, `swatch` and `shown`, which make it one line that
    opens in place, over its fields and then its actions; a form's field takes `term`, the glossary entry that its label
    names; a map's lines layer takes `cased`, which draws an edge along its lines; a tree's read may hold `closed`, the note
    shown while no view is open; the command `app:settings` takes `search`; and a layout is given `shown()`, which says
    whether its suite is still shown.
- **Changed**
  - The project file holds the key `shown: false` for a layer that is hidden, and is written as before where none is.
    *Migration*: an earlier version refuses a project that holds the key. Show the layer again before you open the project
    there.
  - The list of layers takes one line a layer: a switch, its colour, and what it draws. The line opens in place for the
    other values.
  - Below 768 px, views laid side by side stand one under another, and the wide arrangement returns with the width. *Split
    right* is not offered there. A plugin's own layout is arranged as in a wide window and then stacked. Picking a tool there
    folds the tree to its title.
  - Analysis opens on a plot group, the selected one or the first, and offers the first again once every view is closed.
  - A run and a built stage show their time in one form, such as `2026-12-22T13:40:06+01:00`, in the local time of the computer
    that runs the workbench.
  - *Prepare structure* has the three ways to give a structure in one section, *Structure file*, and names the file that a
    fetch replaces.
  - The lines on Meso's maps have an edge in the background's colour, the probe radius is dashed and the lumen radius dotted.
    The pore is drawn larger in the views of the structure beside them.
  - New names: *Run remaining* (was *Run all not run*), *Sweep type* (*Combine rows as*), *Builds* (*Stages it builds*),
    *Boundary ring* (*Boundary ring, of the interior's largest*), *Save prepared* (*Save prepared structure*), *Build* (*Build
    ensemble*, in *Prepare structure* alone) and *Chains in file* (*Chains*, the table). *Show panel*, *Hide panel*, *Hide
    project tree* and *Hide properties* lose the word *the*.
  - A swept list of values has the row's whole width, *Points* says *nothing new* of a point whose stages are all stored, and
    *Solves at once* links to its setting.
  - In the plugin interface, the state `none` with an empty `word` draws no mark, where it drew a dash. With a word it is a dash
    that gives the word as its reason. The `tip` of a `blocked` tool gives the reason of the block.
  - `qoi_rows` of `nanopnp.plot.data` takes `zeros=True`, which keeps the trailing zeros of a recorded number.
- **Fixed**
  - A run's quantities in Analysis keep their trailing zeros and a true minus sign, as its other tables do: a bias reads
    50.00 mV, where it read 50 mV.
  - A long choice in a form is shown whole, on as many lines as it needs, where it was cut.
  - A narrow plot of several curves has its key under the curves, where the key left them little width.
  - Analysis' tree scrolls under its title, and an ion's current has one name in every table.
  - The link to the user guide in the help opens the guide, where it led to a page that does not exist.
  - *Lay out as tiles* opens no view of Analysis in another suite that you go to before the tiles are laid out.
  - The *+* at the head of a branch stays inside a narrow tree where the page has a wide font.

WP0.1202: the trial of Dockview in Lumino's place, after which Lumino stays (RSK-20; ADR-004; RUL-p1150-22, RUL-0.1202-1 to
RUL-0.1202-4). The program and its results do not change. The
[plan](records/plans/standalone/wp0.1202-dockview-trial.md) records the work, and the
[report](records/design/dock-trial/report.md) the comparison.

- **Added**
  - The workbench's measuring script checks again that the arrangement of the views comes back after a reload, and now also
    that a saved arrangement is read and written in its own form.
- **Fixed**
  - The measure of Physics by keyboard alone takes Advection out again. It had switched off migration instead since that switch
    was added before Advection.

WP12.01: the water at rest (VER-138, new; NUM-02 to NUM-04, NUM-07, NUM-14, NUM-18, NUM-22; IF-07; VER-62, VER-80, VER-91;
RUL-12.01-1 to RUL-12.01-11). The classical model now holds the water still at 0 mV between equal reservoirs. The stored check
numbers move, most of them by less than 0.04 %. The
[plan](records/plans/phase-12/wp12.01-the-water-at-rest.md) records the work.

- **Fixed**
  - At 0 mV the classical model (`pnp-ns`) moved the water beside a charged wall, at up to 1.9 mm/s in ClyA on the default
    mesh. The fastest water there is now 0.0007 % of its speed at +10 mV. The solver finds the pressure less the ions'
    osmotic part, and every result still gives the physical pressure.

- **Changed**
  - The stabilisation mode that copies the solver settings of the published model is named `willems2020`. Its old name,
    `reference`, is refused as any unknown mode is, and the message lists the modes that exist. A case that states the
    mode needs the new name.
  - A case that solves the water's flow solves for the logarithms of the ions' concentrations unless it states
    `numerics.log_variables: false`. A case that cannot, because it has the dielectric-gradient forces, or asks for
    `analyte_force` beside a fitted permittivity, uses third-order elements for the potential and the ions, which takes
    about twice the time and memory. A case with the stabilisation `willems2020` keeps the concentrations.
  - Every axisymmetric equation of every model is summed one quadrature order more precisely.
  - Every stored run is solved again when it is next asked for. The workbench's guided route takes no run of an earlier
    version for a study's result.
  - A sweep starts no point from another that solves for a different unknown of the ions.
  - The file of a run's solved fields and the exported fields are written under `nanopnp/solved-fields/v0.10` and
    `nanopnp/export/v0.10`. Each field states a new number, `osmotic_Pa_m3_mol`, which is not 0 on a pressure alone. The
    fields of a run of an earlier version are not read: solve its study again, or open the run in the version that solved
    it.
  - The continuation ladder accepts `numerics.log_variables: true`, and solves for the logarithms of the concentrations
    from its first step with ions on. It refused the key before.
  - `numerics.log_variables`, and `phi` and `c` under `numerics.elements`, may be left unset. The manifest's solver group
    states the element orders and `log_variables` as the run solved them.
  - The norms of a concentration in a run's record are of the concentration also where the run solved for its logarithm.

WP15.01: a project worked on from the command line (IF-01, IF-02, FR-39, FR-46, FR-56, CON-15; VER-135 to VER-137, new;
RUL-15.01-1 to RUL-15.01-3). The first package of the agent interface. No equation, stored result or computed number
changes. The [plan](records/plans/phase-15/wp15.01-the-project-from-the-command-line.md) records the work.

- **Added**
  - Five commands on a project folder. `nanopnp project list` names its models, studies, runs, sweeps and problems, `get`
    reads the values of a study or a model, `set` changes or resets one and names each problem that this causes, and
    `forecast` says what a run would build and how long it took before, and writes nothing.
  - `nanopnp project run`, which solves a study, or with `--sweep` its sweep and with `--mesh-check` its mesh check.
    `--time-limit` counts everything from the command's start. A run that reaches it is stopped within 15 seconds, keeps no
    result and exits with 130; a sweep keeps the points that finished, also where it fails, and the command names their
    dataset.
  - The trust summary: seven lines on how far to trust a run, read from the run's own record, at the end of `nanopnp run`,
    `nanopnp inspect <run>` and `nanopnp project run`. `nanopnp inspect <run> --section trust` prints them alone. What the
    record lacks reads *not measured*.
  - In Python, `Project.studies.run`, `plan_sweep`, `plan_mesh_check` and `sweep_estimate`, `Project.runs.trust` and
    `Project.value`, `Project.problems_since`, `StudyValue.own`, and `Project.open(..., index=False)`, which writes
    nothing to the project. `Session.sweep`, `Session.mesh_error` and `Sweep.run` take `progress` and `cancel`.
  - `RunResult.replaced` and `Finished.replaced`, which say whether a run wrote over a run directory that was there
    already, and `SweepPlan.study`, the study that a project's mesh check belongs to. A deleted study keeps its mesh check
    until the clean-up of deleted studies, which removes it.
  - Twelve public names: `case_schema`, `RunData`, `compare_runs`, `RunComparison`, `trust_summary`, `TrustSummary`,
    `Estimate`, `Sweep`, `SolverProcess`, `RunRequest`, `SolveOutcome` and `follow_solve`.
  - A check that no process of the library, the command line or the workbench's server reaches another computer unasked. It
    sees what Python sends, and not what a compiled library might send by itself.
- **Changed**
  - `ProjectStudies.set_variable` without `unit` keeps the unit that the variable has. A new variable is dimensionless,
    as before.
  - The log records of a solve in a process of its own reach the program that started it, so `-v` and `--log-file` hold
    them for `nanopnp project run`, as they do for `nanopnp run`.
  - The JSON of `nanopnp run` has one more entry, `trust`. The JSON of `nanopnp inspect` is as it was.
  - The modules `nanopnp.gui.solver` and `nanopnp.gui.processes` are `nanopnp.api.solver` and `nanopnp.api.processes`.
  - The finer meshes of a mesh check no longer raise the time that the workbench estimates for a study's sweep.
- **Fixed**
  - A sweep on several workers could stand still after the operating system had killed a worker, until another point ended.
  - A run cancelled in its first second ended about five seconds late.
  - `nanopnp mesh-error` refused a case that also asks for `rectification` or `reversal_crossing`. It now leaves both out
    of its ladder, which is at one bias.
  - An edit of a study or a model that is refused names the item's own file, and no longer a temporary one that is
    already deleted.
  - A study that sets a value to nothing, over a model that gives one, showed the model's value in the workbench. It now
    shows none, as the run takes it.
  - A value set inside a list, a single value or an empty block of a model's or a study's file is refused in words. It
    ended in an unexpected error. A reset of a path that names no field is refused, and no longer passed over.

WP15.02: an AI assistant works on a project, through a skill or a server (FR-56, IF-02, CON-15; VER-139 to VER-141, new;
VER-137; RUL-15.02-1 to RUL-15.02-3). The second package of the agent interface. No equation, stored result or computed
number changes. The [plan](records/plans/phase-15/wp15.02-the-skill-and-the-server-that-reads-and-edits.md) records
the work.

- **Added**
  - `nanopnp agent serve <project>`, a server for assistant programs over standard input and output, with the Model
    Context Protocol. It offers 62 named actions on one project: 17 read, 39 change and 6 delete. It starts no solve and
    downloads nothing. A deletion is final, and an action that takes a file's path reaches outside the project folder.
  - The extra `mcp`, which the server needs. On a Mac with an Intel processor it holds `cryptography` below 49, whose
    later releases have no wheel there.
  - A skill that teaches an assistant nanopnp's commands. `nanopnp agent skill` lists the folders where assistant programs
    look for one and copies it to the one that you choose, and the server offers it to a program that takes a skill from a
    server.
  - A record of the server's actions, `agent/actions.jsonl` in the project: one line for each call, done, refused or
    failed, with what stood before a changed value, what a deletion took and each path outside the project.
    `nanopnp agent record` prints it.
  - A page of the guide on AI assistants, and the server's part of the security policy.
  - In Python, `ProjectRuns.dataset`, which reads a sweep's dataset, `ProjectStudies.files`, `ProjectLibrary.source_files`
    and `case_files`. `ProjectLibrary.take`, `save` and `take_update` take `around`. `nanopnp.api.project` exports the
    types that these calls take.
- **Changed**
  - `nanopnp project export` copies the record of actions with the project, so whoever receives the copy can read it. It
    leaves out a record that is a link.

WP15.03: an assistant's solves, after the user's own yes and within a budget (FR-56, IF-02, FR-46, CON-15; VER-143 to
VER-146, new; VER-137, VER-139 to VER-141; RUL-15.03-1 to RUL-15.03-5). The third package of the agent interface. No
equation, stored result or computed number changes. The
[plan](records/plans/phase-15/wp15.03-the-servers-solves.md) records the work.

- **Added**
  - `nanopnp agent serve` can solve. An assistant asks for a study, its sweep, its mesh check, or the rebuild of a run
    whose stored solve was removed, and the server puts the question to the user in the assistant's program. Only the
    user's own yes starts it, and only for the study as the question showed it. The assistant follows its solves and
    cancels them. The server now offers 67 actions: 18 read, 41 change, 6 delete and 2 solve.
  - `nanopnp agent budget <project> --time-limit <time> --solves <n>`, which sets the total time and the number of solves
    that an assistant may use. Nothing starts until both are set, and what is spent is remembered. No action of the
    server reaches the budget. A solve that is running when the time is used up is stopped.
  - A request that waits. Where the assistant's program cannot show the question, the request stays in the project until
    the user answers it in the workbench: in the dialog *Assistant's requests…* of the menu *File*, which a notice opens,
    or in the new tab *Requests* of the bottom panel. The workbench works out what the run builds as the study is then,
    and an approved run goes into its own queue. The budget can be set in both places too. The workbench says where an
    estimate is longer than the time left, asks before it clears a budget that solves run on, and tells you which solves
    the budget stopped, and why.
  - A notebook of chosen runs, `ProjectResults.write_notebook`, which an assistant can also write: the runs' quantities in
    a table, how far to trust each, a comparison of the first two and the fields of the first.
  - In Python, `ProjectStudies.agreed_key` and the argument `agreed` of `ProjectStudies.run`, which solve a study only as
    it was agreed to, and `ProjectRuns.rebuild_apart` and `rebuild_forecast`.
- **Changed**
  - The record of actions has a kind `solve` and an outcome `asked`, for a call that ended before the user's answer. What
    the user approves or declines in the workbench has a line of its own.
  - A notice stands above the open bottom panel. It covered the panel's lower right corner.
  - The queue names the solves of a mesh check as such, and no longer as points of a sweep.

WP15.04: the workings of an assistant inside the workbench, which no screen offers yet (FR-57, CON-15; VER-147 to
VER-152, new; VER-137). The fourth package of the agent interface. No equation, stored result or computed number
changes. The [plan](records/plans/phase-15/wp15.04-the-assistants-design-round-and-its-workings.md) records the work,
and the [design round](records/design/reviews/2026-12-30-assistant.md) shows how the screens could look.

- **Added**
  - The server's side of an assistant in `nanopnp gui`. It stays off until you name a model service and switch it on for
    a project, and a changed address asks again. It speaks OpenAI's chat format and Anthropic's message format, with
    nothing new to install, so the service can be a model on your own computer. The screens that reach it come with the
    next package.
  - The key of the service is pasted, or given as `NANOPNP_ASSISTANT_KEY`. It is held in memory alone, and no program
    that the workbench starts gets it. [`SECURITY.md`](SECURITY.md) says who can read the variable.
  - A list of what was sent, exactly as it was sent. Structure files, long lists of numbers and the paths of folders are
    left out. A conversation stays in your own settings folder until you delete it.
  - 33 actions, which read runs, compare them and change studies and models. Each edit is one step that *Undo* takes back
    exactly, a deletion waits for your yes, and a solve waits as a request under the budget of `nanopnp agent budget`.
  - A run's number in the assistant's text is written by nanopnp and linked to its run or setting. Every other number is
    marked.
  - `project.models.tidy(models, check=True)` says whether the models could be deleted, and deletes nothing.
- **Changed**
  - `assistant` is now the name of one of the workbench's own plugins, so an extension of that name has to take another.

The documentation's figures are redrawn in one house style, several of them from a run on ClyA (PDB 2WCD), and the
errors that a review of the documentation overhaul found are corrected (QR-15, VER-45); the
[figure style](docs/design/figures.md) records the rules.

- **Added**
  - `nanopnp.plot.style` and `nanopnp.plot.glyphs`: palettes for light and dark pages, lettering, range-frame axes,
    direct labels and the drawn parts of a pore, for figures.
- **Changed**
  - The 12 documentation figures carry their labels and equations beside what they describe, and each page gives a
    one-sentence caption under its figure.

The follow-ups of the interactive pages: a press in the workbench is no longer lost when a field is saved under it, the
documentation's figures share one axis style, and its site shows the keyboard's focus (VER-102 (aa), WB-161; RUL-p1142-1
to RUL-p1142-3). The [figure style](docs/design/figures.md#axes) records the rules for the axes.

- **Added**
  - `nanopnp.plot.style.range_axes` takes `x_parts` and `y_parts`, the places of short ticks without labels.
- **Changed**
  - Every documentation figure with axes has round ticks evenly apart and a tick at both ends, and states the unit in the
    axis's title alone. `house_style` draws an axis and its ticks in the darker grey `second`.
  - The page *The equations at work* is called *Equations and current*, and its address stays. Headings across the
    documentation are plain names, and COMSOL is named only where a reader needs it.
- **Fixed**
  - In a tool's form, a button pressed straight after a value was typed did nothing where the saved value or its refusal
    added a line above the button. The form now changes once the button is released.
  - In the sketch of the simulation domain, the membrane stands at its place on the pore, 3 nm lower on it than before.
  - On the documentation site, the keyboard's focus can be seen in the header, the tabs, the footer and a phone's menu,
    and the tabs and breadcrumbs are 24 px high.

## [0.9.0]

WP8.19: the close of Phase 8 (FR-23, FR-25, FR-31, FR-32; QR-08, QR-13, QR-16; VER-45, VER-48, VER-78 and
VER-102 to VER-126 where the fixes reach them; RUL-8.19-1 to RUL-8.19-9). It fixes the open review items that no later
phase or package owns, measures every screen and every speed of the workbench again, and reports the phase. The
[plan](records/plans/phase-8/wp8.19-the-close.md) records the work, [the audit](records/design/audit/wp8.19.json) the
measures, and [the phase's plan](records/plans/phase-8/phase-8-the-workbench-rebuilt.md) the end-of-phase report.

- **Added**
  - `nanopnp project fetch` and `Project.inputs.fetch` take a biological assembly (`--assembly`) and a file from the
    OPM database (`--source opm`). The command names the paper to cite for an OPM file, and `nanopnp --env` prints OPM's
    address, `NANOPNP_OPM_SERVER`.
  - In the workbench, *Prepare structure* fetches a biological assembly, or a structure placed in its membrane from OPM.
    It keeps OPM's height unless you type one.
  - `nanopnp prepare --keep-height`, and `keep_height` of `orient_pore`, keep the height that a file came with.
  - `read_run`, `open_run` and `Session.read` take `project=`, the folder in which a run's inputs are read.
  - A project's file holds an `identity`, also read as `Project.identity`, so that a new project in an old one's folder
    is not taken for it.
  - `nanopnp validate`'s attribution report gains `incomplete`.
  - In the plugin interface, still version 0: `state.shared` holds a preference for every project, a field may hold
    `lists`, and a line drawn on a map a `label`.
- **Changed**
  - A saved figure follows the setting *Charge colours*: blue for a positive value by default. `figure` and
    `export_figure` take `positive`, and `nanopnp project figure` takes `--positive blue|red`.
  - A difference of two runs offers the scales *Linear* and *Symmetric log* alone, and draws its contours, arrows and
    streamlines.
  - A prepared file keeps every chain of a biological assembly, each under one character. Its record's `chain_names`
    holds the original names, and the workbench writes a model's `chains` to match.
  - The undo history holds at most 1 GB or 1,000 steps, whichever is reached first.
  - `nanopnp reproduce` forgives a stage key that only a library revision counter moved, and reports the counter's two
    values. `--strict-environment` refuses it.
  - An unnamed surface and an unnamed curve of one number in a supplied mesh are read as `surface-<n>` and `curve-<n>`. A
    case that maps such a group in `inputs.mesh.groups` must name it so.
  - `nanopnp mesh --out` takes a `.msh` name only.
  - Ctrl+Z in a box undoes the edit once its text is committed.
  - A map's colour bar takes less of its width, and its key stands under the plot. In a low view its notes scroll, and a
    saved picture holds them all. Names in Analysis's tree of results wrap, and a long list of values in a sweep wraps
    in its box.
  - *Delete* in Analysis's tree of results asks nothing first, since undo takes it back.
  - In Meso, the button of a picture or a table that is not built reads *Go to Build* where the tool that builds it is
    already shown.
  - The compact density and the tight spacing reach the guided route's card, the status line and a form's switches. A
    table's chevron follows *Reduced motion*. The tables *Built*, *Charges* and *Record* have no column head.
  - A difference's map says which run is the first and which the second, where its colours end, and that its arrows and
    streamlines are the first run's. A comparison's differences leave out the case's name and show each value with its
    unit, and a worst plane's label on the charge map names its side.
  - `nanopnp gui <new folder>` makes no project where the front end is not built.
  - In the plugin interface, still version 0, what a plugin keeps through `state.get` is held by project. Use
    `state.shared` for a value that every project shares.
- **Fixed**
  - In a box that finds a choice as you type, such as *Residue* in *Charge edit*, text typed as the form was drawn could
    be added after the choice already held. It then matched nothing, and Enter kept the choice held in place of the one
    typed. A choice read again while you type no longer replaces your text either.
  - On Windows, a structure's file stayed open after it was read, so a first study made from a file that you had sent to
    the workbench failed, and *Prepare structure* held a model's input open. The file is now closed once it is read
    (VER-48, VER-126). A trajectory that is refused, for its number of atoms or because it cannot be read, is closed
    too.
  - Where a model's prepared file holds only some of a structure's chains, *Prepare structure* ticks those alone. A
    further chain that you tick is no longer left out of the build without a word: the build stops with a message that
    names it, until you save the prepared structure again.
  - A run that ended just as the workbench read its state could be said, until the next read, to have failed or not to
    have started in the guided route, to have no record in *Runs*, or to be *not run* in a sweep. A stage just built
    could be said not to be built. The results themselves were right (VER-126).
  - A run whose study names another project's model is no longer always out of date.
  - A run that asks for a quantity that only a sweep gives is refused before its first stage.
  - A Gmsh file saved with all elements is refused, with how to save it.
  - *Runs* lists a run made outside the workbench at once, and a click on a map is shown before the views beside it are
    read again.
  - *Open in Marimo* answers before its server stands. A killed workbench leaves no notebook server behind, and on Windows
    neither does a `--dev` server that stops slowly.
  - A write to a closed pipe no longer ends a process that used Gmsh, and Ctrl-C says that the command was interrupted.
  - The check that an outline does not cross itself is about 20 times faster at 2,000 points.
  - A sweep's warning of an axis solved from scratch is in plain words, and a message quotes an expression as it was
    typed. The command palette finds the store's size cap by "GB".
  - On a narrow page, at 200 % and under wide text spacing, stacked areas keep their height, a map's key and a plot's
    title stay whole, and a chooser of runs and the console's box fit their view. A focus ring in the settings is whole.
- **Removed**
  - `nanopnp sweep collect` no longer takes `--store`, which it never read. A cluster script written earlier calls it with
    the option: take the option out of the script's last command, or write the script again.

## [0.9.0-alpha.30]

WP8.18: the composer's tool (FR-40, FR-45, FR-25; VER-127 to VER-129, new; WB-156 to WB-158; the Phase 8 plan's
criteria 4, 10 and 12; RUL-8.18-1 to RUL-8.18-6). A physics model can be put together from its terms, in a case file
and in the workbench. The [plan](records/plans/phase-8/wp8.18-the-composers-tool.md) records the work, and
[the audit](records/design/audit/wp8.18.json) the measures.

- **Added**
  - The case key `physics.terms`, the names of the terms that a coupled model solves. *Advection* and *Body force* can be
    left out, which no switch did, and a single term from an installed package can be added. A list that names every term
    of its model solves as the model does, under the same key. A composed model takes `numerics.continuation: none` alone,
    and the manifest names the terms left out and added.
  - `Registrar.term`, by which a package registers a single term. A case can mix the terms of several packages.
    `KernelTerm.essential` marks a term without which its equation cannot be solved.
  - In `nanopnp gui`, *Equations* shows a card for each equation with a chip for each of its terms. A press takes a term
    out or turns its switch, and a locked chip gives its reason. The column *Terms you can add* holds every other term,
    with its equation, its package and whether a test case verifies it. The form says which terms differ from the
    registered model, and one button puts them all back. The Library's description and the summary before a run name them
    too.
  - A sentence under the momentum equation names every force that the solve applies there, a package's among them.
  - The terms reference has a column *Switched by*, and lists the single terms that installed packages register.
  - To the plugin interface: `EquationBlock` takes `terms`, `switches` and `marked`, `EquationsScene` takes `offers`,
    `writes` and `context`, and `scenes.equations` builds them from `terms=`, `switches=`, `unsolved=`, `order=`,
    `offers=`, `switch=` and `context=`.
- **Changed**
  - The switches *Flow*, *Inertia*, *Variable density*, *Density continuity* and *Dielectric forces* leave the form of
    *Equations*, and stand at the equation that each changes.
  - An equation that the model does not solve keeps its card, which says why.
  - A package's variant is refused when it registers a term that its base can never solve, such as a force added to
    `pnp`. *Migration*: build such a model from `pnp-ns` or `epnp-ns`. Until then nanopnp stops at the start, wherever the
    package is installed, and names the term.
  - A package's variant is also refused when it adds a term whose `Term` and `KernelTerm` have two names, or whose name
    is that of another registered term. *Migration*: give both records one name, and each term a name of its own.
- **Fixed**
  - With *Body force* out, the momentum equation was shown with a zero force while the solve applied a package's own.
  - The tooltip of a button at the foot of the window opened below the window. It opens above the button.

## [0.9.0-alpha.29]

WP0.1015: most browser tests moved to fast component tests (VER-122, new; VER-79 (d); VER-102 to VER-108, VER-112,
VER-115 to VER-118, VER-120, VER-121 (i) to (m) and VER-123 (m), whose claims about the page change their place and not their content;
§7.1; §7.6; RUL-0.1015-1 to RUL-0.1015-4). The
[plan](records/plans/standalone/wp0.1015-browser-tests-to-component-tests.md) records the work and its measures.

- **Added**: for contributors, component tests of the workbench's front end in `web/tests/`, run by `uv run just
  web-test`. Each draws one view, or the whole page, in a headless Chromium over answers recorded from the workbench's
  server, with no server running. `vitest`, `@vitest/browser-playwright` and `playwright` join the development
  dependencies of `web/`; no build and no wheel holds them.
- **Added**: for contributors, `uv run just web-answers <suite>/<state>` records the server's answers again, and a
  Tier 1 test fails where a recorded answer's keys, fields, tools, columns, titles or labels, or its model, differ from
  what the server gives now. A component test also fails where the page sends a write that the server would refuse, by
  its name or an argument; `uv run just web-answers writes` records what each write takes.
- **Changed**: for contributors, 298 of the 364 browser test functions are component tests under the same names. The 66
  that stay in `tests/gui/` need the page and the server together, and run in two CI legs, `tests (gui-1)` and `tests
  (gui-2)`, where eight ran. What the moved tests asserted of a file, a scene or the library stands in
  `tests/tier1/gui/`.
- **Changed**: for contributors, a pull request that is ready runs the component tests in two legs of their own,
  `tests (web-1)` and `tests (web-2)`, cut by each file's recorded time. The push gate runs those of at most 3 s where a
  change reaches the workbench; a slower one carries the tag `ci`.

WP8.02: the alternative measured (QR-16; RUL-P8.2-12; RUL-8.02-1, RUL-8.02-2; REV-8.01-1, REV-8.01-2). The
[plan](records/plans/phase-8/wp8.02-the-alternative-measured.md) records the work, and
[the report](records/design/trial/map-report.md) the map drawn by vtk.js and by a canvas of the project's own beside
Plotly's three routes.

- **Changed** (development): the kit's measures take the two new routes. `frames.cjs` times `canvas` and `vtk`;
  `kit.sh` reads `NANOPNP_KIT_ROUTES` and `NANOPNP_KIT_ROUTE`; a frozen page names its files within the artifact
  host's limits (`np-gui/publish.md`). Nothing a user runs changes.
- **Added** (documentation): the map's report, its criteria's walk on each new route, the results of the container
  and T4 runs and the renders of the map on three routes in both themes, under `docs/design/trial/`.

WP8.03: the ground of the rebuilt workbench (ADR-004; VER-101; §2.7, §5.5, §7.6; RUL-P8.3-3, RUL-P8.3-6;
RUL-8.03-1, RUL-8.03-2). The [plan](records/plans/phase-8/wp8.03-the-ground.md) records the work. No user's
default changes: the rebuilt workbench opens only by `nanopnp gui --next`, under construction until WP8.04.

- **Added**: the rebuilt workbench's front end, TypeScript in `web/` built by `uv run just web` into the
  package, which the sdist and the wheel carry; the release refuses a wheel without it, and the bundled scripts'
  licences are listed in `THIRD-PARTY-LICENSES.md`.
- **Added**: `nanopnp gui --next`, a window that loads plugins and lists them with the project's own plugin
  `about`; without built files it refuses, naming `uv run just web`. A tab keeps its own state.
- **Added**: the plugin interface, `WorkbenchApi` version 0, and the extension door
  `Registrar.workbench_plugin`, which registers a plugin's front end and its Python side's named reads and
  writes. A plugin that fails as the page loads it is refused by name, what it registered is removed, and the
  workbench and the other plugins carry on.
- **Added** (documentation): the guide's page [Plugins](docs/guide/plugins.md), with a view's accessibility
  duty, and the example `examples/plugin/`, a TypeScript plugin that the project's checks build and load at
  every change.
- **Changed** (development): the push gate and CI's `tier1` shard need Node 22.12 or later and build the front
  end; the kit's scripts read the page through `window.__nanopnp`.

WP8.04: the frame of the rebuilt workbench (ADR-004 and its NOTE on the background server; IF-09, FR-31, FR-34;
QR-16; §5.3.5; VER-78, VER-101, VER-102; WB-64 to WB-73; RUL-8.04-1 to RUL-8.04-5; REV-235 to REV-237, REV-273,
REV-275). The [plan](records/plans/phase-8/wp8.04-the-frame.md) records the work, [the round's
record](records/design/reviews/2026-12-07-wp8.04-frame.md) the author's rulings on the layout, and [the
audit](records/design/audit/wp8.04-criteria.md) the frame against WCAG 2.2.

- **Changed** (breaking): `nanopnp gui` opens the rebuilt workbench, which holds the frame and no suite yet; the
  suites move into it from WP8.05. `nanopnp gui --classic` opens today's workbench with its six suites, and
  `--next` is gone. Without built files the default refuses, naming `uv run just web` and `--classic`: an install
  from `git+https` builds no front end and opens its workbench with `--classic` alone.
- **Changed** (breaking): the project file is `nanopnp/project/v0.9`, with the frame's sizes, folds and each
  suite's views in its `workspace`. A `v0.6` file reads as its upgrade; a project saved by this version is
  refused by 0.8.
- **Changed** (breaking, the plugin interface, still version 0; [Plugins](docs/guide/plugins.md)): `Form` and
  `Field` replace `ViewProperty`. A view's `properties()` returns a `Form`, sections of fields of four kinds,
  each with its unit, default, changed mark, reset and refusal, drawn by the host; a `set` that rejects with
  `{refusal}` shows it at the field. Change a list of `ViewProperty` into
  `{ sections: [{ fields: [...] }] }`, each field with `kind: "number"`. `frame`, `app` and `workspace` are
  reserved: no plugin takes those names, and the host's commands are owned by `app` and `workspace`.
- **Added** (the plugin interface): `tools.register(tool)`, a tool listed in a suite whose pane is a `Form`;
  `notify(text, link)`, a notice with a link that runs a command, which the log keeps; `term(id, text)`, a
  glossary marker for a view's own words.
- **Added**: the frame (WB-65 to WB-73): a title bar with its menus, the changed count and the palette; the
  suites' bar; the project tree, its selection driving the properties pane's one form; a view area of splits and
  tabs, laid out per suite and kept in the project; a bottom panel of the queue, the log, filtered by entry, the
  problems and the changed values; a settings window with a keys list that changes, unbinds or resets a chord;
  the command palette; the project dialogs; a help page with the glossary. Below 960 px wide the frame stacks
  its regions and the page scrolls (WCAG 2.2 1.4.10).
- **Added**: `nanopnp gui --detach` starts the server in the background and returns once it is ready;
  `nanopnp gui` finds a running one and opens it, `nanopnp gui --stop` ends it with its runs, and *Quit* in its
  page does the same. Another computer reaches it through the user's own `ssh -L` forward of its port
  ([the guide](docs/guide/workbench.md)); no login, relay or wider listening is built.
- **Changed**: the glossary's meanings are written once, in `nanopnp.gui.web.glossary`, from which the
  documentation build renders the design document's *Glossary*; each term the frame uses is marked on screen.
- **Changed** (documentation): the install pages give the release's wheel first and the install from the
  source beneath it.
- **Changed** (development): the front end is React 19.3.1 and React Aria Components 1.23.0, and Biome 2.6.10
  checks `web/` and `examples/plugin/` inside `uv run just web`; `render_workbench.py` shoots the frame, and
  with `--kit` measures it against criterion 4.

WP8.05: the shared views of the rebuilt workbench (ADR-004's *Plugins* and *Renderers*; IF-09; QR-13, QR-16;
CON-07, CON-09; VER-103; WB-26, WB-57, WB-65, WB-74; RUL-8.05-1, RUL-8.05-2; REV-267, REV-275). The
[plan](records/plans/phase-8/wp8.05-the-shared-views.md) records the work, [the record of the
measures](records/design/audit/wp8.05.json) each mark, and [the audit](records/design/audit/wp8.05-criteria.md)
the views against WCAG 2.2.

- **Added** (the plugin interface, version 0; [Plugins](docs/guide/plugins.md), *The shared views*): the
  workbench's own plugin `views` registers four kinds of view that any plugin opens with a subject whose
  `source` names a read: `views:map`, the pore's (r, z) plane; `views:plot`, a plot with a table of its
  values; `views:molecule`, a structure as Mol* draws it; `views:equations`, a model's equations as KaTeX
  writes them. The read returns a scene built by `nanopnp.gui.workbench.scenes` (`field`, `from_plane`,
  `marks`, `plot`, `molecule`, `equations`), whose types the built workbench carries as `scenes.d.ts`; a plot's
  `Chart`, `Panel`, `Axis`, `Series`, `Band` and `Rule` are imported from it too. A map's `lines` layer is
  drawn in its own `colour` where the scene gives one, else in its role's, and named in the map's key where it
  is `keyed`; a `regions` layer is filled in its `fill`, and a `cells` layer recedes but for its `focus`, a
  picked material, or is washed but for its `outlined` cells, a quality band, so that `from_plane` draws each
  of a plane's layers as the classic view does.
- **Added** (the plugin interface): `Context.look`, the user's significant figures, number style and charge
  colours, in which a scene writes each number it shows. A plugin's `plugin.json` may list `styles` and
  `copy`, files the build copies into the plugin's folder.
- **Added**: a map draws a field's values at the solve's own points, with its contours, outline and mesh as
  layers, its axes and an outlined colour bar drawn by the workbench; a click places a probe or a cut, and a
  probe's, a cut's and a table's values are the library's. A cut's line is dragged, and a plot that follows
  the cut redraws as it moves (RUL-8.05-1); the arrow keys and a typed value move it too. A layer is hidden by
  its toggle, a field's colour map chosen and its range typed. The mesh's map names each material inside it, a
  layer of its own.
- **Added** (the plugin interface): a map's `marks` give an outline's `vertices` in their order, `closed`
  where the last joins the first, and `layer`, the scene's layer that draws the outline; while a corner is
  dragged, its two edges follow it, drawn from the marks, until the scene is read again with the corner
  written (`scenes.marks(..., closed=, outline=)`).
- **Added**: each view's tools above it are Lucide's icons, each named in a tooltip with its key on hover and
  on the keyboard's focus. The map's four pan buttons are one *Pan* mode, in which a drag moves the map
  wherever it starts and a click centres it there; Escape leaves it.
- **Added**: the example plugin opens `views:plot` over a read of its own, *Plot Debye length*.
- **Changed** (development): vtk.js 38.2.13 and `plotly.js-dist-min` 4.3.1 are pinned in `web/`, each a chunk
  the `views` plugin loads at its view's first mount, and `lucide-static` 1.89.0 (ISC), whose strip icons
  alone are bundled; the build's licence guard reads the packages a build bundled, not those npm installed,
  and accepts an SPDX `OR` when one side is allowed. The wheel grows by about 3.5 MB.
  `render_workbench.py --kit` measures the views over `views.states.json`, and `gallery/clips.py` shoots
  their moving pictures.
- **Changed**: today's Conditions view leaves out the mesh's material names, so `nanopnp gui --classic`
  looks as it did.
- **Fixed**: a separator moved by the arrow keys is saved in the project's file; the save missed a move made
  more than 0.3 s after the last change of the layout.

WP8.06: Physics, the first suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-31, FR-34, FR-35;
QR-13, QR-16; VER-102 (j), (k); VER-104; WB-75 to WB-77; RUL-8.06-1 to RUL-8.06-3; REV-255, REV-262,
REV-8.05-3). The [plan](records/plans/phase-8/wp8.06-physics.md) records the work, [the record of the
measures](records/design/audit/wp8.06.json) each mark, and [the audit](records/design/audit/wp8.06-criteria.md)
Physics against WCAG 2.2.

- **Added**: Physics in `nanopnp gui`. Under each physics model the project tree lists its five tools, Equations,
  Electrolyte, Conditions, Variable names and Exposed values; selecting one shows its form alone and brings its
  views forward: the equations set as mathematics, the electrolyte's plot with a table of its values, the boundaries
  on the pore's (r, z) map, and two tables. Conditions opens on the whole region, a boundary picked on the map by a
  click or by `[`, `]` and Enter, the pick said; a study its model refuses draws its continuum model's region. An
  exposed value keeps its short name, its field's label shown first (RUL-8.06-2), and Exposed values' view is a
  table of name, the model's value, unit and range (RUL-8.06-3). *Shown in*, the picked boundary and *Show mesh* are
  kept by the server while it runs, shared by every tab. `nanopnp gui --classic` keeps today's Physics.
- **Added**: a link in the problems or the changed values names the field by its label and selects the tool that
  holds it, the field focused: the command `app:show-field {item, path}`.
- **Added** (the plugin interface, version 0; [Plugins](docs/guide/plugins.md), *A suite's tools*): a tool may
  be `served: {read, write}`, its form the plain data its plugin's read returns
  (`nanopnp.gui.workbench.forms.ServedForm`), called with `item` and `tool`; the write takes `{root, item, tool}`
  and one of `{field, value}`, `{field, reset: true}` or `{action}`, a refusal shown at the field or, for an action,
  in a notice. A tool's `paths` are the case paths its form holds and its `topics` the writes that make it read
  again. A field gains `hint`, `held` with its reason, `aside`, a refusal's `tone` (`blocks` or `preview`, the
  warning colour with ●) and a `held` reason per choice; a section gains `notes` (`Note`, with `terms`, a `list`
  and `actions`), `tables` (`Table` of `Row`s, a row `pressed` where it is a toggle) and `actions`; an `Action`
  may name an `icon`, `remove` or `delete`, drawn as the icon alone with its label in a tooltip. A sentence
  writes its mathematics between `$` signs; `WorkbenchApi.math(latex, display)` sets LaTeX with the host's KaTeX,
  as HTML and MathML.
- **Added** (the plugin interface; [Plugins](docs/guide/plugins.md), *The shared views*): `views:table`, a table
  alone (`scenes.table`, `TableScene`); a map's `lines` and `regions` layers may name a `pick`, written by a click
  within 6 px or by the keys where the marks give `writes.pick`; `Marks.context`, values the map sends back with
  each write; `EquationsScene` gains `lists` and `tables` of sentences. A map with no layer writes its first note in its body and disables its tools.
- **Changed** (a break of the plugin interface, version 0): `Tool.pane()` becomes `pane?(item)`, which may return
  a promise, and `Tool.views`, a list of view kinds, becomes `views?(item)`, a list of `ViewRef`s, each a kind and a
  subject. `Field.value` may be `null`, an unset value drawn empty, and `Field.set` is optional, a served tool's
  field written through its write, a text box's on Enter or on leaving the box, no longer at each key. `Form.sections` are `Section`s. The properties pane shows the selected tool's
  form alone, where it stacked every tool of the item's kind. `ProblemView` and `ChangeView` gain `label` and
  `target`, the item whose form holds the path.
- **Changed**: the frame's icons, the suites' bar's and the tree's, are Lucide's (`lucide-static` 1.89.0, ISC):
  Atom, Layers, Triangle, Sigma, FlaskConical and ChartLine. KaTeX is the host's, copied to `static/katex/` with its
  licence in `static/licences/`; `views:equations` sets its mathematics through `workbench.math`.
- **Changed** (development): `render_workbench.py --kit` measures Physics over `physics.states.json`, whose steps
  may write through the server and whose states may name their viewport.
- **Fixed**: a switch focused low in the properties no longer scrolls the page; the pane keeps its focused field
  in view as a note is added above it or the bottom panel opens; a field in a form's table keeps its cell's width;
  Undo, Dismiss, Stop exposing, Reset and the bottom panel's fold leave the focus on a control; a control is
  described by its hint, held reason, aside, help and refusal; the electrolyte plot's operating line names itself
  inside the plot; a map's hint and its keys name only the keys it takes; a switch's default reads on or off; a plot of
  two panels keys each series once in each panel's own key, beside the panel.
- **Changed** (the author's verdicts on the digest, [the record](records/design/reviews/2026-12-09-physics.md)): a
  form's label stands beside its control where the pane is 220 px wide or more, the words under them across its
  width; a reset is an icon beside its box, named in a tooltip; a table whose rows hold two fields or more lays
  each row out as a small form, its label beside its first field, its other fields after their heads; a row's
  sentences and its held reason, said once, take the table's width; a table's title the same as its section's is
  left out. The tree sets a tool's row in under its item's name, with a guide line. No message the workbench shows
  names a requirement identifier, and the equations name no clause and no verifying case; a value the schema
  refuses is said as what it asks, as `Value > 0.`

WP8.07: Continuum, the second suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-31, FR-34; QR-13,
QR-16; VER-102 (l); VER-103 (j), (k); VER-105; WB-87 to WB-89; RUL-8.07-1 to RUL-8.07-3; REV-245, REV-262). The
[plan](records/plans/phase-8/wp8.07-continuum.md) records the work, [the record of the
measures](records/design/audit/wp8.07.json) each mark, and [the audit](records/design/audit/wp8.07-criteria.md)
Continuum against WCAG 2.2.

- **Added**: Continuum in `nanopnp gui`. Under each continuum model the project tree lists its three tools, Region,
  Mesh and Exposed values, each row saying whether its part is built, building, not built or blocked, with a bar
  while it builds; a build says "stage k of N", its stage and its start. Region draws the region's domains on its
  (r, z) map, each named inside its area; the membrane's faces, the reservoir's edge and an idealised pore's wall
  are grips, dragged, chosen by `[` and `]` and stepped by the arrows (0.01 nm, 0.1 nm with Shift) or moved by a
  click, each move saved as a typed value and the region rebuilt half a second after the last, a later move
  cancelling that build (RUL-8.07-1). Until a build ends the map draws the outline and the grips from the values.
  Mesh draws the elements by material, SICN or gamma, a probe saying its element's two qualities; *Mesh parts* is
  a table per group, each part's size box in its row and its name a toggle that draws the part (RUL-8.07-2); the
  quality plot is a stepped histogram with the floor's rule, each band a row that outlines its elements. Exposed
  values is as Physics'. What is shown is kept by the server while it runs, shared by every tab.
  `nanopnp gui --classic` keeps today's Continuum.
- **Added**: Continuum's grips have a keyboard path, which closes that gap of QR-16's NOTE in the rebuilt
  workbench.
- **Added**: `nanopnp.plot.data.region_faces(record)`, each named face of a stage-5 region as its closed rings in
  nm, read from the region's own shape. The workbench draws Region's domains from it, where it cut them from the
  outlines before, overshooting the reservoir's edge by five per cent.
- **Added**: SICN and gamma in the glossary.
- **Added** (the plugin interface, version 0; [Plugins](docs/guide/plugins.md)): an `Action` may be `primary`,
  drawn in the accent, or `held` with its reason, drawn disabled; a served tool may name a read `states`, which
  returns a `ToolState`, `{state, word}`, by tool id, drawn on the tool's row; a map's marks may list `handles`
  (`HandleMark`), each moved by the write `handle` with `{id, at_nm}`; a plot's series may be drawn as `steps`;
  a form's table may set `folds`, its title a button that folds its rows away; an `Action` may name a `field`,
  drawn as a link that shows that field; a `Note` may hold a `detail`, folded under *Details*. No part of version
  0 breaks.
- **Added**: a gate's error, and the `Refusal` a build reports, carry the check that failed and what it measured,
  `criterion` and `numbers`, for the region's, the wall's and the mesh quality's checks. The region's check that
  the pore lies inside the reservoir now names `geometry.reservoir.radius_nm`.
- **Changed** (development): `render_workbench.py --kit` measures Continuum over `continuum.states.json`; the
  states file's `measures` may name a `grip`, which `frames.cjs` drags to time P2; `shoot.cjs` takes `{focus:
  <selector>}`.
- **Changed**: a build of Continuum's region or mesh that a check stops says so in the workbench's own words: a
  plain title, what is wrong with its numbers rounded, what to change, and a link to that value, the library's
  message folded under *Details* (RUL-8.07-3). It read "Region blocked by a check" over the library's message.
- **Changed**: a form says a held reason once, at its first field or action held for it; the others keep it for a
  screen reader alone. Mesh's part tables and its quality bands fold. A choice with no value reads *Choose one*,
  not "Select an item". A changed value's mark stands centred on its box's line. A name on the (r, z) map that
  would overlap another moves above or below it, with a thin line to its place. Continuum's form no longer
  repeats under *Built over* what the model is built over.
- **Fixed**: Mesh's key names the materials in the domains' order, as Region's does.
- **Fixed**: *Build region* and *Build mesh* give the focus to *Cancel* while they build and take it back; a domain
  picked on Mesh's map is drawn picked there; the cis and trans grips say their labels first; a held choice with no
  value reads *None*; a tool that builds nothing reads with no empty word; a build blocked by a check counts its
  problems at once; a chosen grip's label stays inside the plot, and a grip's segment within it.

WP8.08: Molecular, the third suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-31, FR-34; QR-13,
QR-16; VER-102 (m); VER-103 (l), (m); VER-106; WB-90 to WB-92; RUL-8.08-1 to RUL-8.08-3; REV-241, REV-262). The
[plan](records/plans/phase-8/wp8.08-molecular.md) records the work, [the record of the
measures](records/design/audit/wp8.08.json) each mark, and [the audit](records/design/audit/wp8.08-criteria.md)
Molecular against WCAG 2.2.

- **Added**: Molecular in `nanopnp gui`. Under each molecular model the project tree lists its six tools, Prepare
  structure, Ensemble, Protonation, Charge edit, View and Exposed values, each building row saying whether its part
  is built; a model that reads a PQR file builds nothing, and says so. A structure file is taken from the
  workbench's computer or from the user's, at most 64 MB, and copied into the project's inputs. Prepare draws the
  structure side on with its axis and the membrane's leaflets, estimates and flips its orientation, and saves the
  prepared structure, which builds the ensemble. The other four tools share one molecule, drawn once and kept as
  the tools change; a residue is picked by a click or typed in *Find a residue*, drawn picked on every chain in
  Charge edit and named in the readout under the molecule. *Titratable groups* is a table beside the molecule,
  with a filter, its rows and the molecule's picks linked both ways (RUL-8.08-1). Charge edit stages its edits
  until *Save as variant*, linked or a full copy, which selects the new variant. View sets the 3D background and
  the charge colours for one model's views, each first *As in the settings* (RUL-8.08-3). Exposed values is as
  Physics'. `nanopnp gui --classic` keeps today's Molecular.
- **Added**: a build stopped by one of the structure's seven checks says, in the workbench's words, what is wrong
  with its numbers, what to change and a link to the value, the library's message under *Details*
  (RUL-8.08-2). Each check's `SymmetryGateError` carries its `criterion` and `numbers`.
- **Added**: pKa, titration, point group, cis and trans and the registration residues in the glossary, each
  marked on the fields that use it.
- **Added** (the plugin interface, version 0; [Plugins](docs/guide/plugins.md)): a `file` field, with its
  `accepts` and `folder`, written as a path or as `{name, data}` in base64; a write may answer `{select}`, the
  item the workbench selects; a view may open `beside` another; a read may return `interface.Text`, sent as it
  is; a `MoleculeScene` gains `picked`, a `bar`, a `theme` background and a `pick` write with its `context`; a
  `TableScene` gains `keys`, `picked`, `filter` and a `pick` write. No part of version 0 breaks.
- **Changed** (development): `render_workbench.py --kit` measures Molecular over `molecular.states.json`, on a
  project built by `.claude/scripts/gui/pore.py` from chains A to L of 2WCD; `kit.cjs`'s `viewsP1` takes a suite's
  served molecule and times its table's first draw.
- **Fixed**: the plot's table and the table view shared a class, so every table view was set in the monospace
  with its row heads over its head; the degree stands against its number, 22.926°; Prepare's angles and centre and
  Charge edit's radius scale no longer snap the value shown to a step, which showed an estimated tilt of 22.978°
  as 23.0; a primary button keeps its fill when
  hovered or pressed; the folded project tree names its project; a build whose process is still starting is no
  longer taken for one that stopped.

WP8.09: Meso, the fourth suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-31, FR-33, FR-34; QR-13,
QR-16; VER-102 (n), (o); VER-103 (n) to (p); VER-106 (m); VER-107; WB-93 to WB-97; RUL-8.09-1 to RUL-8.09-5; REV-266,
REV-274, REV-8.08-2, REV-8.09-2, REV-8.09-3). The [plan](records/plans/phase-8/wp8.09-meso.md) records the work, [the
record of the measures](records/design/audit/wp8.09.json) each mark, and [the audit](records/design/audit/wp8.09-criteria.md)
Meso against WCAG 2.2.

- **Added**: Meso in `nanopnp gui`. Under each continuum model the project tree lists its three tools, Density,
  Outline and Charge map, each building row saying whether its part is built. The three share *Structure*, the
  molecule side on with its near half cut away, *Map*, the (r, z) map at its right, and *Residues*, a table under the
  molecule (RUL-8.09-1); the views stay drawn as the tools change and follow the tool shown. Density lists the five
  residues nearest a point probed on the map by a click or the keys. Outline edits the outline by the keyboard as by
  the mouse: a vertex chosen by a click or `[` and `]`, dragged, stepped by the arrows or typed, inserted by Insert, a
  double click on an edge or the form, and deleted by Delete or the form; *Measure* marks each failed check's place on
  the map, *Residues* lists the residues the edit moves, and *Discard edit…* asks first. Charge map builds the charge
  through the queue, *Conservation* first in its form with every figure of the record; the map's scale opens on the
  90th percentile, *Map range* changes it, and the overlay has a key. *One subunit* cuts the overlay to the subunit's
  wedge of the ring, and the form says so (RUL-8.09-2). A residue picked in the molecule, a row or a point of the map
  is picked in the other two, every copy. `nanopnp gui --classic` keeps today's Meso.
- **Added**: a build stopped by one of the outline's six checks or of the twelve on a charge map's path, and each
  failure of *Measure*, says in the workbench's words what is wrong with its numbers and what to change, its place
  marked on the map (RUL-8.09-3). `ContourGateError` and `ChargeFieldError` carry their `criterion` and `numbers`,
  and `gui.assess.Refusal` its `numbers`.
- **Added**: the properties pane's one polite status says a note that appears or changes once a form is drawn, for
  a screen reader; Meso's *Measure*, *Seed from map* and the deployed charge's drawing say their start and end in
  notes (RUL-8.09-4).
- **Added**: kernel width, kernel sharpness and deployed charge in the glossary, each marked on Meso's fields.
- **Added** (the plugin interface, version 0; [Plugins](docs/guide/plugins.md)): a served tool's `shown`, the
  write the workbench sends as the pane shows the tool; an action's `confirm`, asked before it is written; a third
  `beside` view opening under the first; `workbench.server.heard()`, the count of writes a page has heard; a map's
  vertices `chosen`, with `choose`, `insert` and `remove` writes; a `MoleculeScene`'s `switches`, its `switch` write,
  and `keys` beside its bar. No part of version 0 breaks.
- **Changed**: in a view area under 640 px wide a tool's views named beside open as tabs of one area, Molecular's
  *Titratable groups* as Meso's (RUL-8.09-4); the map's colour bar wraps its ends' texts, the high end under the low
  where the two do not fit.
- **Changed** (development): `render_workbench.py --kit` measures Meso over `meso.states.json`, on the continuum
  model `pore` that `.claude/scripts/gui/pore.py` now builds over `pore-prepared` and walks to its charge;
  `frames.cjs` keeps the marks measured before one fails.
- **Fixed**: *Cut away the front half* cut the far half and left the pore whole in view (REV-8.08-2); a residue that
  its first chain lacks is named by its first present copy, not by a key none of its atoms carries; a bare continuum
  model read as *does not load* in every Continuum form; each read of a model walked its stages to the mesh's, 3 to
  8 s a read, now 0.03 s; a view whose read was in flight missed a write heard meanwhile and kept the scene before
  it; a choice's box showed its reason beside its label; a moved project's deployed charge was read from the store
  its record names, not its own.

WP8.10: Study and the runs, the fifth suite in the rebuilt workbench (ADR-004's *Plugins*; IF-09; FR-33; QR-13,
QR-16; VER-44, VER-60; VER-102 (p); VER-108; WB-98 to WB-102; RUL-8.10-1 to RUL-8.10-7; REV-261, REV-262, REV-263,
REV-275, REV-8.10-1). The [plan](records/plans/phase-8/wp8.10-study-and-the-runs.md) records the work, [the record of
the measures](records/design/audit/wp8.10.json) each mark, and [the audit](records/design/audit/wp8.10-criteria.md)
Study against WCAG 2.2.

- **Added**: Study in `nanopnp gui`. Under each study the project tree lists its four tools, Overview, Study setup,
  Sweep and Runs, Runs' row saying the newest run's state. Overview names the three models, each opened in its suite,
  the physics a run uses, each value in its unit with its prefix and who sets it, and each boundary's conditions; its
  view *Case* tables the values set, or the whole case. Study setup lists every value the models expose and the study
  sets in one box of rows, *More values* setting any other path of the case by its label, and draws the study as a
  graph in the workbench's own face, each box a button that opens its part (RUL-8.10-2). Sweep holds an axis a row,
  its removal asked first, and the view *Points*. Runs shows *Convergence*, *Rungs* under it and *Runs*, every run of
  the study once, at their right; a running run's plot follows each Newton step, and a row picked by a click or by
  Enter draws an older run (RUL-8.10-1). A run is named by its place in the study and when it ran, as "Run 2, 12 Dec
  14:03", and its line in the queue by the same place, "Run 2 of charged-tube", a sweep's points and a rebuild not
  counted (RUL-8.10-5, RUL-8.10-6). A run's line in the queue opens Runs on it; a run that ended with no record
  stands there as its own row, failed with its cause or stopped (RUL-8.10-6). A sweep's points stand in Runs under a
  header of their own, each by its label, and a point's line in the queue opens its row (RUL-8.10-7). *Case* stands each value under a header of its
  top-level key. `nanopnp gui --classic` keeps
  today's Study.
- **Added**: *New study*, a + at the head of *Studies* in the tree and a command, opens a dialog of a name and a
  model of each kind, *Create study* held until a name is typed.
- **Added**: a new variable of a study takes its unit in a box beside its value, refused there where the units
  library does not know it (RUL-8.10-3).
- **Added**: continuation, sweep, variable and wave in the glossary, each marked on Study's fields.
- **Added** (the plugin interface, version 0; [Plugins](docs/guide/plugins.md)): a served write's answer may name
  a `tool`, which the host shows with its suite; the commands `app:show-tool`, which carries a queue entry's number to
  the tool's next `shown` write, and `app:ask`, true once confirmed and false where cancelled; a queue entry's `tool`,
  the tool its line opens; a `TableScene`'s `groups`, a small header over each group's rows, and `tips`, a tooltip on
  each row's head. No part of version 0 breaks.
- **Changed**: the convergence plot steps its x ticks by 1, 2 or 5 times a power of ten and its decades evenly, and
  draws a narrow rung's number only clear of the last one drawn; its y title reads "Residual, update". *Stop
  exposing* asks first in every suite. An unset end of a range reads *no limit set*. A study's value says who sets it
  and what it is unset.
- **Changed**: Study shares its logic between both workbenches (`gui/web/study.py`); the sweep's plan and its
  forecast are built once in the rebuilt workbench while the files and the queue's ended runs stand.
  `ResidueCharges.at` calls the kernel once over its near atoms.
- **Changed** (development): `render_workbench.py --kit` measures Study over `study.states.json`.
- **Fixed**: a choice's long list spilled past its popover over its own button, where a release chose a path nobody
  chose; a table wrapped a short cell over three lines; a value refused at its box named a staged file and a case
  path; an axis's value Sweep cannot take was written to the file; a refusal stayed under a box typed back to its
  value; a taken study name was refused with no remedy.

WP8.11: the results file, a library package with no screen (FR-32; §5.3.5; §3.1's NOTE on a definition over a
solved run; QR-13; VER-109; WB-54, WB-58, WB-60; RUL-P7.1-1, RUL-P8.3-4, RUL-8.11-1; REV-268 in part). The
[plan](records/plans/phase-8/wp8.11-the-results-file.md) records the work.

- **Added**: `results.yaml` under `nanopnp/results/v0.9` beside a project's file, and its facade `Project.results`
  (`ProjectResults`): the data a project's results show (a run, following its study's newest that reached its
  results or named by its folder, a sweep, two runs compared, a revolution), the user's constants and
  expressions with the library's names listed, probes, cuts, the quantities in order and map groups. `read`,
  `write` (only once the text reads back equal, and never over a file its reader refuses), `set_definition`,
  `runs_of`, `problems`, `definitions(run)` and `values(entry, name, r_nm, z_nm)`, which evaluates a definition at
  points for each run of an entry. A definition a run refuses is reported by name, and the others still evaluate.
  `problems` names a run entry whose study the project does not hold.
- **Added**: `ProjectRuns.newest_first`, a study's runs by their record's time; the Study and Analysis screens use
  it. `post.definitions.check_written` and `reads`.
- **Changed**: the first read of a project's results moves its comparisons into the file, each as a comparison
  entry and a map group, and removes their files; opening a project moves nothing, and today's Comparison screen
  stays until the classic workbench leaves. A new project has no `comparisons/` folder. An export copies
  `results.yaml` and keeps each run record's time, so a study's newest run is the same in the copy.

WP8.12: the tree of results, the Analysis suite in the rebuilt workbench (FR-32; §5.3.3; §5.3.5; QR-13, QR-16;
VER-112, new; VER-103 (m); ADR-004's *Plugins*; WB-21, WB-54 to WB-63, WB-103, WB-107, WB-113 to WB-118;
RUL-P8.3-4; RUL-8.12-1 to RUL-8.12-10, RUL-8.12-12 to RUL-8.12-15; REV-268, REV-273's point 1, REV-275's point 2,
REV-7.18-1, REV-8.09-1, REV-8.12-1, REV-8.12-2, REV-8.12-3, REV-8.12-5, REV-8.12-6, REV-267 and REV-8.12-4 in
part). The [plan](records/plans/phase-8/wp8.12-the-tree-of-results.md) records the work,
[the design round](records/design/reviews/2026-12-15-analysis.md) its layout, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, the Analysis suite. A tree of results takes the project tree's place while Analysis is
  shown: *Data* (*Shown run*, each study with its runs and its sweeps' points, comparisons and revolutions),
  *Definitions*, *Probes and cuts*, *Quantities* and *Plot groups*. A plot group is a map with its layers (surface,
  contours, arrows, outline, mesh) on a linear, log or symmetric-log scale, a line along a cut on the axis or across
  it, a point graph of a field at the probes over a sweep, or a quantity against a swept value. Two runs draw mirrored,
  side by side on one bar, or as their difference with the outline on; a map over a sweep keeps one scale while its
  scrubber steps through the points; a revolution turns the map through 270° in a 3D view, each material with its
  opacity and colour. Each view's strip chooses the run, the sweep's point and the two runs' drawing, and the open
  views redraw at once. Analysis opens with the tree, the form and one view; *Lay out as tiles* lays out four views.
- **Added**: *Probes*, *Quantities* and *Cut values* as bottom-panel tabs while Analysis is shown; a probe's r and z
  are typed in its row. *Result* on an ended run's queue line, *Show result* in Study's *Runs* and a point picked on
  the current against the bias each show that run in Analysis, the plot's readout naming it; *Follow newest* sets the
  shown run back to the project's newest. A run's deviations from the validated defaults are a mark on its node and
  one line heading its form; a run whose solve left the store offers *Solve again*.
- **Added**: a solved project's results file gets default plot groups once, from what the run's model declares: maps
  of the potential, of each ion's concentration and of the flow with its arrows, the potential along the axis, and
  the current against the bias where a sweep varies it. Every edit of the tree, a probe moved and the shown run set
  among them, is one step of the undo history, which the *Edit* menu and the undo's notice name by what it did to
  which node, such as *Probe p1 placed*.
- **Added**: to `results.yaml` (`nanopnp/results/v0.9`, each new key with its default), `line`, `point` and `global`
  plot groups beside `map`, a map's `layers`, `scale`, `materials` and `boundary`, and `defaults_written`; a run entry
  naming no study follows the project's newest run. `Project.results.fields`, `scale_of`, `defaults` and `mesh`;
  `api.results.differences`; `plot.data.field_arrows`, `revolved` and `cell_materials`; `post.fields.fluid_box_nm`.
- **Added**: to the plugin interface, still version 0: `workbench.trees.register` (a suite's own tree, its nodes,
  actions and `layOut()`); a plot's `picks` with a pick write that may answer `{said}`; `views:revolved`; a table's
  editable number cells (`edits=`, `edit=`); scenes' `choosers`; `context.named(words)`, which names the undo step
  a write makes; and the commands `app:reopen-views`, `app:toggle-rail` and `app:toggle-properties`, the last two
  taking `{folded, px}`.
- **Changed**: in `nanopnp gui`, a map drawn on one side of the axis starts at r = 0 at the plot's left edge and uses
  the rest of the width to the right, in every suite; the difference of two runs is sampled on in r to where both
  fluids end. A map plot group's icon is a square shaded in bands.
- **Changed**: in `nanopnp gui`, every number is written with the true minus sign (−) and, where no SI prefix fits,
  a raised power of ten, `1.02 × 10⁻¹⁶` rather than `1.02e-16`; a number box shows its minus so and accepts either
  minus as typed. The catalogue labels a concentration with its ion's charge raised, *Na⁺ concentration*.
- **Changed**: a field is named in a map, a cut and a table by the run's `physics.names`, else the catalogue's label,
  the first run's over two runs; a run is named by its label, else its study with its bias or sweep values, and its
  time where names tie.
- **Fixed**: a moved project's run writes its fields from the project's own store, not the one its record names. A
  moved or exported project's run reads the inputs copied into it: the export writes the copy's `case.yaml`, and the
  case its manifest embeds, naming the copy's inputs, the manifest's hash unchanged.
- **Fixed**: an exported project's sweep reads the copy's runs: the export names each member's run folder at its
  place in the copy, in its member record and its sweep's dataset, and a moved project's sweep reads its own runs.
- **Fixed**: a comparison saved as `shown` no longer takes the id of Analysis's shown run: it is read in as
  `shown-comparison`, and a results file's entry `shown` that is no run is renamed so at its read, each rename said
  in the log.

WP8.13: today's workbench leaves, the rebuilt workbench alone (FR-34; ADR-004; §2.6; §5.3.5; QR-16; CON-09; VER-43,
VER-44, VER-78, VER-102 (w) to (y), VER-109; RUL-P8.3-1; RUL-8.11-1; RUL-8.13-1, RUL-8.13-2). The
[plan](records/plans/phase-8/wp8.13-todays-workbench-leaves.md) records the work.

- **Removed**: `nanopnp gui --classic` and the first workbench it opened, with its NiceGUI pages, its field viewer
  on NGSolve's `webgui` and its uPlot charts; `nanopnp gui --classic` is now refused as an unknown option.
  `nanopnp.post.scenes` and the field viewer's half of `nanopnp.gui.render` go with them.
- **Removed**: `Project.runs.new_comparison`, `comparison` and `set_comparison`: a project's comparisons are read
  into its results file (RUL-8.11-1). `ProjectWindow.layout`, `save_layout` and `nanopnp.io.project.SuiteLayout`:
  the project file's `layout`, which an earlier release wrote, is dropped as the file is read and never written.
- **Removed**: NiceGUI from the `gui` extra, which is now `fastapi`, `matplotlib` and `uvicorn[standard]`; the
  vendored NGSolve `webgui` renderer and uPlot leave the package, and Mol* and KaTeX ship once, inside the built
  front end.
- **Added**: in `nanopnp gui`'s Settings, colour themes of your own. *Theme* lists them beside the system's choice,
  light and dark; *Colours* under it lists the chosen theme's colours, a shipped theme's read-only with *Duplicate
  this theme*, which saves a copy and chooses it, and each colour of your own theme in a box taking `#` and six hex
  digits. A chosen theme colours the page and its views at once; one that no longer loads follows the system's
  choice of light or dark.
- **Added**: in Settings' *Runs*, *The store*: how much the project's stored results take and how much of it the
  project's runs and the window keep, with *Remove the unused results…* and *Remove every result…*, each asking first
  whatever *Ask before resetting or quitting* says and naming what it frees; the queue's log says what each removed.
- **Added**: *Modified only* beside Settings' search, listing only the settings set away from their defaults; Help's
  *About* says "Open source under the BSD 3-Clause licence."; a suite whose plugin did not load says so, with a
  button that shows the plugins.
- **Changed**: `nanopnp gui --selftest` serves the built workbench from a child server and compares what it serves
  with the installed files by their bytes, as the payload `workbench`; with the front end not built it fails naming
  `uv run just web`. NGSolve's payload meshes the square and draws no scene.
- **Changed**: the project file's `layout` key, which an earlier release wrote, is dropped as the file is read, and
  an undo across a file still holding it succeeds; a project's saved comparisons still move into its results file at
  the first read of its results.
- **Fixed**: in `nanopnp gui`, below 600 px wide the settings and the help are one column, the list of sections
  above the section, so no part of them is squeezed to nothing at 320 px. *Duplicate this theme* takes the focus to
  the copy's first colour, a store question answered or cancelled gives it back to the button that asked, a colour
  box says when it cannot read what was typed rather than silently putting the colour back, and *Modified only*'s
  empty list is announced.

WP8.14: the structure's layers and Molecular's second pass (FR-32, FR-37, FR-38, FR-43's display; PHY-16 step 3's
NOTE on the averaged net charge; PHY-20; IF-04; §5.3.1's owners; §5.3.5; VER-116, new; VER-104 (b); WB-49, WB-109,
WB-125, WB-126; RUL-8.14-1 to RUL-8.14-6; REV-240's variation view, REV-242's first point, REV-243, REV-265 and
REV-274's points 1 and 3). The [plan](records/plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md)
records the work, [the record of the measures](records/design/audit/wp8.14.json) each mark, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, a + at the head of *Molecular models*, which asks a name and makes an empty model
  that opens on Prepare structure. Its first structure file, browsed, sent from the user's computer, dropped on the
  empty molecule or fetched, is written with the point group C*n* of the file's *n* protein chains, which the user
  corrects with the chains; until the model has a file, every other value of its tools is held with *Name a
  structure file first.* (RUL-8.14-1, RUL-8.14-5).
- **Added**: an empty molecule is a drop zone: a structure file dropped on it is sent as the model's structure file,
  the share sent said in the view's readout, and Prepare's *Browse…* and *From this computer…* stay the keyboard's
  way.
- **Added**: the fetch of a deposited entry by its PDB ID from the RCSB databank's file server, as
  `<id>.cif.gz` or `<id>.pdb.gz`, written whole or not at all: `nanopnp project fetch PROJECT PDB_ID [--format
  {cif,pdb}]` puts it in the project's `inputs/` and prints its path and SHA-256 (`--json` too);
  `Project.inputs.fetch` and `nanopnp.structure.fetch.fetch_structure` in Python. `NANOPNP_STRUCTURE_SERVER` names
  another server, and `nanopnp --env` lists it. A biological assembly is not fetched (REV-8.14-1). In the
  workbench, Settings gains *Network* with *Fetch structures by PDB ID*, the user's, off; once on, Prepare's form
  holds *PDB ID*, whose download becomes the model's structure file. With it off, the workbench reaches
  no address outside the computer it runs on.
- **Added**: each molecular model's *Layers*, at most eight, saved in the project file's `layers` (RUL-8.14-4) and
  drawn alike by Molecular's *Structure* and *Orientation* and by Meso's *Structure*. A layer draws everything, one
  chain, the charged residues, the tool's residues or residues named as `GLU 57, 60-64`, as a cartoon, backbone,
  putty, ball and stick, spheres or surface, coloured as the tool colours, by chain, by residue charge, by changed
  residues, by variation over the frames or in one colour, at an opacity from 0.1 to 1. The list opens as one
  cartoon of everything, as drawn before; *Add layer*, *Remove layer* and *Reset layers* edit it, a change is an
  edit the history undoes, and a changed list reads no structure file again and keeps the camera. *Layers*
  replaces *Representation* in Molecular's View and *Structure* in each Meso tool's form.
- **Added**: Prepare's *Orientation* follows the typed tilt, azimuth, flip, centre and registration before a save,
  drawing the source file where a save would place it with the axis and the leaflets; a value the preparation
  refuses is said in place of the molecule.
- **Added**: Ensemble's *Frame shown* is a slider over the frames, naming the frame's index in the file and its
  time where the ensemble keeps some of the file's frames or a trajectory records times; *Frames' RMSD* below the molecule plots each frame's RMSD from the first, as
  the structure's stage recorded it, with a rule at the frame shown, and a point clicked shows its frame.
- **Added**: Charge edit's *Residue* is found by typing, and the form says, for the edit in hand and beside each
  listed edit, the copies it changes, its change of the net charge, and the net charge before and after.
- **Added**: Protonation's *Titratable groups* shows the frame shown, with each group's lowest and highest pKa over
  the frames, and a row a residue where nothing was titrated; *Built* lists the chains' differences, the charges'
  source and the variant. *Net charge against pH*, across the view area under the molecule and the groups, its key
  in one row above the curves, plots each frame's averaged net charge from pH 0 to 14 with the frames' mean and
  range, a rule at the case's pH with each frame's net charge marked, and a marker for each titrated group at its
  mean pKa, which picks its residue; *Picked residue*'s *Edit in Charge edit* shows Charge edit with that residue
  set. The curve is a display: no solve reads it.
- **Added**: Meso's Charge map gains *Dielectric transition width* and the layer *Dielectric on the mesh*, each
  element's mean solid fraction from 0 to 1, written beside the charge as `chi.elements.npz`, with the
  dielectric's source and each material's mean; it is held, and says why, where the charge holds no solid
  fraction.
- **Added**: in the library, `structure.orient.read_pore` and `placement`, which give a preparation's rotation,
  shift and record without writing a file, `orient_pore` calling both; `AlignedEnsemble.residue_rmsf_nm`;
  `charge.titration.averaged_net_charge` and `titrated_groups`; `charge.edits.net_charge_change`; and
  `Project.models.set_values`, `layers` and `set_layers`.
- **Added** (the plugin interface, version 0; [Plugins](docs/guide/plugins.md)): a `choice` field's `search`,
  drawn as a box that filters its choices as the user types, and `scenes.molecule(drop=)`, which makes an empty
  molecule take a file dropped on it; and a plot's `Chart(key="above")`, which draws each panel's key in one row
  above it, leaving the curves the panel's whole width. No part of version 0 breaks.
- **Changed**: `charge.dielectric_transition_nm` belongs to the continuum model, beside
  `charge.exclusion_offset_nm`: a case imported into a project puts it there, and a study that sets it holds an
  override (RUL-8.14-6).
- **Changed**: the project file holds `layers`, so a project this release saves is refused by an earlier one. A
  project file written before reads as it did.
- **Changed**: a structure file is `.pdb`, `.ent`, `.cif` or `.mmcif`, each also gzipped, and a gzipped structure
  draws; any other `.gz` is refused before it is copied. *Trajectory* is a file field over `.dcd`, `.xtc`, `.trr`,
  `.nc` and `.ncdf`, chosen by *Browse…* or *From this computer…* and copied into the project's inputs.
- **Changed**: Molecular's View cuts the front half away by the switch *Cut* at the end of the molecule's strip;
  *Figure* reads *Value*, a radius scale's unit `×`, *State expects, e* reads *Expected charge, e*, and a model
  that reads a PQR file says its reason once, in its note.
- **Fixed**: the solid permittivities' table in Physics refused every typed number as text; it takes them again.
- **Fixed**: a read of a Molecular form wrote which tool was shown; the page writes it as it does for Meso.
- **Changed** (development): `.claude/scripts/gui/pore.py` builds `pore-frames`, three models of the prepared file,
  each chain of the second and third moved whole away from the axis by a seeded draw; the browser tests serve
  `EMPTY_PROJECT`; `molecular.states.json` and `meso.states.json` gain the states the new screens are measured in.

WP8.15: the performance package (FR-27, FR-31; IF-09; QR-13; VER-124, new; WB-23, WB-146, WB-147; the Phase 8 plan's
criteria 6, 7, 14 and 16; RUL-8.15-1 to RUL-8.15-4; REV-8.15-1, REV-8.28-3). In software every map meets its speed
lines. The speed on a graphics card is not measured: one attempt was refused, and REV-258 stays open for a later chore. The
[plan](records/plans/phase-8/wp8.15-the-performance-package.md) records the work, and
[the audit](records/design/audit/wp8.15.json) the measures.

- **Added**: to the store, the file `cleaned`, written by each clean-up that removes an entry. `nanopnp gui` reads it
  each second, so that *Before the run*, the project map and every suite's tools follow a store cleaned from a terminal
  or a second window.
- **Added**: in `nanopnp gui`, the setting *Notice files deleted from the store by hand*, off by default, which also looks
  through the store's folders every 5 s.
- **Added**: to the plugin interface, still version 0, `rest` and `wake` of a view's handle, by which a view that draws on
  a graphics context gives its memory up and takes it back, and the arrays held as an optional argument of
  `server.arrays`.
- **Changed**: in `nanopnp gui`, a map or a 3D view is sent only the arrays that changed: a probe on a mesh of
  108,052 triangles reads 1,159 bytes, where it read 2.3 MB.
- **Changed**: a map keeps the drawing of each layer that did not change and frees the memory of the others, and draws a
  density or a charge map as one image. A click on Meso's *Charge map* is typically drawn in 0.1 s without a graphics
  card, where it took 0.5 s.
- **Changed**: at most eight maps, 3D views and molecules keep their graphics memory. Past eight, the hidden one shown
  longest ago gives it up and is drawn again when shown, with its camera.
- **Changed**: *Points* and the form of *Sweep* show a large sweep's points at once, and say *not known yet* until what
  each builds is worked out. *Run sweep* and *Write cluster script* wait for it.
- **Changed**: a large project opens and answers sooner. With 1,000 solved points and 50 studies the page is ready within
  6 s, where it took 110 to 209 s, and a study selected on the project map is shown in 0.9 s, where it took 25 s.
- **Fixed**: a map, a 3D view or a molecule whose graphics memory the browser took stayed blank; it is drawn again.
- **Changed**: `nanopnp.api.case.CaseSource` is built from `(path, base, write)`, not `(text, path, base)`, and its
  `text` is written when first read.

WP8.16: the audit and polish (FR-31, FR-35's NOTE; QR-13, QR-16; VER-125, new, and VER-88 (e); WB-52, WB-78, WB-112,
WB-148 to WB-150; the Phase 8 plan's criteria 4, 11 and 14; RUL-8.16-1 to RUL-8.16-16). Every text of the workbench is
read against one set of rules, a *Units* setting shows every number and box in natural units or SI, and every screen is
measured for accessibility. The [plan](records/plans/phase-8/wp8.16-the-audit-and-polish.md) records the work, and
[the audit](records/design/audit/wp8.16.json) the measures. No `pdflatex` was at hand, so no copied table was compiled.

- **Added**
  - In `nanopnp gui`, the setting *Units*, under *Units and numbers*: *Natural*, the default, or *SI*, which shows
    concentrations in mol m⁻³, charges in coulombs and charge densities in C m⁻³ in every form, map, plot, table and
    message. A number typed without a unit is read in the unit beside its box. No stored value, file or command-line
    figure changes, and the box of a charge edit keeps e.
  - The form of each tool that builds a stage ends with a folded section *Record*: when the stage was built, the hash it
    is stored under and every figure it recorded. The tool's tooltip in the tree gives the hash.
  - `core.quantities.in_si` gives a unit's SI form and the factor into it.
  - In *Analysis*, the line under a map of a solved field gives the value under the pointer with its unit, after r and
    z: on a map of one run or a sweep's point, on each half of a mirrored pair, and on a difference.
  - A plugin's form can put one action beside its main one in the footer that stays in view: `beside=True` on an
    `Action`.
- **Changed**
  - The workbench's titles, labels, notes and messages are reworded to one plain style. A message names a field by its
    label on the screen, where it named the path in the case file. The command line and the library keep the path.
  - A plot and a table gather their copies and saves under one *Export* button. A view with a single one keeps its icon.
  - *One subunit* and *Cut* are icons in the molecule's toolbar, named when you point at them.
  - A map's contours are dark lines with a light edge, or the reverse in the dark theme, so that they show over any
    colour.
  - A difference of two runs covers the whole region that both fluids share, not the pore's close-up alone, on the map
    and in the figure and the data a project saves.
  - The colours of a difference of two runs are always centred on zero and reach as far as the values near the pore, on
    the map and in a saved figure. A range you type is kept, and a saved figure draws one that does not cross zero in the
    colours of a map of one sign, as the map does.
  - A plot's axis writes powers of ten and every digit, where it wrote `10k` or `15,000`.
  - In *Molecular*, *Save prepared structure* stands beside *Build* in the footer, in view however far the form is
    scrolled.
  - Under the *Compact* density and the *Tight* spacing, the menus, the settings, the forms, the tables and the dialogs
    tighten as the tree and the boxes do.
  - The command palette lists *Open my library* under *Project* and *Back* under *Go to a suite*, not under *Plugins*.
  - A difference of two runs keeps small cells over the pore in a large reservoir. Its map, its saved figure and its
    saved data sample 250,000 cells over the close-up of the pore and larger ones beyond it, 750,000 at most in all.
    The saved data's `r_nm` and `z_nm` are therefore no longer evenly spaced. *Migration*: weight an area or an
    integral with each cell's own widths, from the new arrays `r_edges_nm` and `z_edges_nm`.
  - `plot.data.difference_grid` returns a `DifferenceGrid`, which holds the cells' edges and samples two runs, in place
    of a box and a number of cells, and `plot.groups.MapSide` takes its cells' edges as `edges_nm` in place of their
    centres as `grid_nm`.
- **Fixed**
  - In a narrow window, the first press in a view moved the page under the pointer, so a drag begun there was lost.
  - A press in a view that already had the keyboard's focus did not make it the active view again.
  - Below 800 px the names of the settings were cut, and at 320 px the parts of the *Change…* window lay over each other.
  - *Copy Python* and *Open in Marimo* with a 3D revolution in front say that no script draws it. They gave a script of
    the flat map.
  - In `nanopnp gui`, *Analysis* reads a swept variable in the unit that its case declares, not in one guessed from its
    name: a variable `salt_M` declared in mM read a thousand times off.
  - Under the *SI* units, a variable declared in mM reads in mol m⁻³.
  - A colour range typed on a map with a logarithmic scale leaves the scale logarithmic.
  - A quoted number in a model's file, as `concentration_M: "0.15"`, shows in its box, which stood empty.
  - The workbench's refusals name an item, a field or a value in plain words, without Python's quotes and without
    `None`.
  - After the window is made smaller, a dialog with a text box shows at once. It could stay hidden for 0.6 s, and a
    press in that time closed it. The list of a box that finds a choice by typing could wait as long.
  - Tab pressed quickly through the heads of a table wider than its area went through them twice. It now goes on past the
    table.
  - A button that ran an action and then left the page, as *Create* in a dialog does, left a screen reader an image with
    no name for up to 7 s.
  - *Copy LaTeX* of a table or a plot gives text that pdfLaTeX takes: minus signs, thin spaces, `×`, `·`, `°`, `µ`, `Å`,
    Greek letters, and raised and lowered signs are written as LaTeX commands.
  - Reading a run at many points on a coarse mesh takes less time and memory.

WP8.17: the guided route and the full guide (FR-36, QR-10, FR-25, FR-32, FR-34, FR-35; VER-126, new; VER-48 and VER-102
(r); WB-139, WB-151 to WB-155; the Phase 8 plan's criteria 10 to 12; RUL-8.17-1 to RUL-8.17-9). An empty project starts
from a structure, and a route leads from there to a conductance. The
[plan](records/plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md) records the work, and
[the audit](records/design/audit/wp8.17.json) the measures.

- **Added**
  - In `nanopnp gui`, the *Guided route*, on the start page and in the *Help* menu: eight steps from a structure to a
    conductance. It lights one control at a time and says what to do, leaves every other control usable, and can be left
    at any step. It opens at the first step that the project has not done.
  - An empty project shows *Start from a structure*: a structure file dropped, chosen or fetched by its PDB ID makes a
    study and its three models at once, as one step of Undo. *Use the example pore* does so with ClyA, which the install
    now ships (`data/structures/clya-2wcd.pdb.gz`, chains A to L of PDB entry 2WCD, 0.55 MB).
  - `Project.first_study(structure)` makes that first study from Python.
  - Each table, plot, map and molecule that is empty holds one button that leads to what is missing.
  - A PQR file, dropped or chosen, starts a new molecular model. The model opens on *View*.
  - *Delete…* on a study. Its runs stay, and *Analysis* lists them under the deleted study, until *Remove the runs of
    deleted studies…* in *Settings › Runs and storage*. Undo brings the study back, but not runs that were removed.
  - `Project.studies.delete`, `Project.runs.kept_of`, `Project.runs.deleted`, `Project.storage.clear_deleted` and
    `Project.runs.standing`, which says whether a run stands as its study does now.
  - The guide has a page for the route and one for each suite, each with a current picture.
  - To the plugin interface: a tool's state takes `held=True`, by which an item opens on its first tool that can be
    used, and a scene or a form's table takes the button of its empty state, `leads_to` in the scenes' builders.
- **Changed**
  - A new physics model holds the published corrections. A correction that a model leaves unset counts as off, and is now
    marked as changed; *Reset* on a correction writes the published one. *Migration*: a physics model made empty in an
    earlier version solves as before and shows its unset corrections as changed. Press *Reset* on each to switch it on.
  - A full copy of a model that an import or the Library brings into another project forgets the model it was copied from.
  - The guide's page on the workbench is the overview. Its headings stay, and those of the suites link to their pages.
- **Fixed**
  - A model or a study made, renamed or deleted keeps nothing that the workbench held for an earlier one of its name:
    staged edits, drafts, picks and dismissed warnings.
  - A project made in a folder where the workbench had another open starts with nothing held for that one. A tab that
    still shows the earlier project reloads. One whose connection was lost can no longer write into the new project: its
    write is refused, and it says so. *New project* there first stops a solve of the earlier project, and where one does
    not end in 15 s it makes nothing and says so.
  - A damaged or empty structure file, or a trajectory that is no NetCDF file, is refused by name in plain words wherever
    it is read. It ended some reads with an internal error.
  - A box left while its value is read again no longer sends its old text over a newer value, in a form's boxes and in
    its boxes of several lines.
  - *Study* shows the project map after its shown study is deleted, where the view area was left blank.

WP8.20: the frame tightened and made robust (ADR-004's NOTE on the front end rebuilt and its *Plugins*; FR-31,
FR-32, FR-34, FR-35; QR-13, QR-16; VER-102 (q), (r); VER-110; WB-103, WB-104, WB-110; RUL-P8.2-9, RUL-P8.4-4 to
RUL-P8.4-6, RUL-P8.4-12, RUL-P8.4-15; RUL-8.20-1 to RUL-8.20-3; REV-8.07-2, REV-8.10-2). The
[plan](records/plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md) records the work, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: `ProjectModels.rename` and `ProjectModels.delete`. A rename follows the model's every name: a study's
  `models`, a variant's `variant_of`, the project file's `built_with`, `open` and `current`, and the saved dock's
  views. A deletion is refused while a study, a linked variant or a `built_with` value names the model, the refusal
  naming each; `check=True` refuses as the deletion would and writes nothing.
- **Added**: `nanopnp.io.variables.typed_number`, which reads a number typed with an optional unit, `1e-6` or
  `100 mM`, exactly in a case path's unit, or as a plain number with no path; an empty text is None.
- **Added**: in `nanopnp gui`, a 52 px suite bar of icons that carries the folded tree's counts and states; the
  properties pane folds (Ctrl+Alt+B) and *Focus* (Ctrl+Shift+F) folds both panes and the bottom panel; the views keep
  at least 420 px. The properties pane has one head and a footer, kept in view, holding the tool's main action and
  its checks' verdict. From 768 to 960 px the tree and the properties open in a drawer over the views.
- **Added**: the tree makes continuum and physics models, and clones, renames and deletes any model, asking before
  a deletion. The dock closes the active view (Ctrl+Alt+W), moves to the next area (Ctrl+Alt+G), and a tab bar's menu
  splits, maximises and closes the area's other views. The bottom panel shows a run's progress by its rungs, clears
  finished entries, cancels all and retries a failed one, and its log is searched and copied.
- **Added**: to the plugin interface, still version 0: a note's `ok` tone and `verdict`, which the footer draws;
  `Command.hidden`, which keeps a command out of the palette; and the server's answer to a served write, which
  names the topics the write changed.
- **Changed**: the plugin interface, version 0, in two ways a plugin may need to follow. A number field's `set`
  receives the text typed, such as `"1e-6"` or `"100 mM"`, and null where the box is emptied, in place of a number;
  a served write receives the same text, which `typed_number` reads. A served tool's `states`, called with no
  `item`, answers for every item at once, by item, and with `item` that item's alone as before. The example
  plugin's `states` and `set_value` show both.
- **Changed**: the frame's panes open at 188 and 230 px in place of 240 and 280 px, and grow with a window wider
  than 1440 px; the project file's frame gains `properties_folded` and `focus`; saved sizes stand until
  *Reset layout*. A tree's levels are set in by 12 px in place of 20 px. A tab's label drops its model's name
  while the views shown name one model.
- **Changed**: the workbench's server keeps a queue per project, *Solves at once* counting over them all, under one
  lock over the queue and the builds' polls. A lost event stream is said by a notice and, once it reopens, each topic
  is read again. A write is followed by one read of its form, and the tree reads its states once a suite.
- **Fixed**: an optional number can be cleared, Enter then leaving a box writes once and Escape restores it, a
  field's label focuses its box, a dialog submits on Enter, an action shows that it runs and an upload its progress,
  and *Changed only* keeps a table's changed rows. The palette lists no internal command and finds a setting by a
  keyword. The settings say whether a change is the user's or the project's, and the frame honours reduced motion.
  A passed quality gate shows in the `ok` tone, and the pressed tab is repaired without reading Lumino's private
  members.

WP8.21: the shared views' second pass (ADR-004's NOTE on the front end rebuilt, its *Plugins* and *Renderers*; QR-16;
VER-102 (s); VER-103 (j), (q) to (x); WB-06, WB-26, WB-85, WB-105, WB-106, WB-111, WB-112; RUL-P8.4-7, RUL-P8.4-8,
RUL-P8.4-12; RUL-8.21-1 to RUL-8.21-3; REV-8.06-2, REV-8.07-1). The
[plan](records/plans/phase-8/wp8.21-the-shared-views-second-pass.md) records the work, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, a map reads out the value under the pointer after r and z, measures with a *Ruler*
  (R), moves the chosen cut, vertex or grip to the next click with *Move* (M), clears its marks, and pans with the
  middle button in every mode. Every colour bar takes its colour map, a linear, log or symmetric log scale, its range
  and a symmetric log's linear width in the properties pane, each with its reset; a bar's ends are buttons that focus
  their boxes, and its column fits its content. *Colours from* typed above *Colours to* reverses the colour map.
- **Added**: a plot zooms to a dragged box, pans with *Pan* or Shift and a drag, zooms with the wheel and fits back
  with *Fit* or a double click; each panel keeps its range through a read and takes one typed in the properties. A
  legend entry hides its series, and a double click leaves it alone shown.
- **Added**: a table sorts by a column's head within each group, ascending, descending or as read, sets its number
  columns in tabular figures and folds a group's rows under its header; the sort, the folds and the scroll stand
  through a read and the filter. A form's table folds its rows by group alike.
- **Added**: the molecule keeps its camera through a change of look, and gains *Front*, *Top (cis)*, *Bottom
  (trans)*, *Orthographic* and *Focus picked* on one strip with its switches; with no structure it says so in place
  of its canvas. *Link* on a map or a molecule shares the camera moved among the views of its kind pinned.
- **Added**: plots and tables copy as CSV (RFC 4180) and LaTeX, the equations as LaTeX; maps, plots and molecules
  save as PNG, a map and a plot on white at twice the view's pixels with their axes, bars and key, a plot also as
  SVG. A copy is said to screen readers.
- **Added**: to the plugin interface, still version 0: a map scene's `values` read (`scenes.field(values=…)`,
  `scenes.from_plane(values=…)`), answered by `scenes.hovered(value, text)`; the shared read `views/ruler`; a table
  scene's `values`, by which its columns sort (`scenes.table(values=…)`); a molecule scene's `framing`, `axis` and
  `empty` (`scenes.molecule(…)`); a form table row's `group` (`forms.TableRow.group`, `Row.group`); `Grid.at(r_nm,
  z_nm)`. `nanopnp.plot.data.map_scale` takes `kind` (`linear`, `log` or `symlog`) and `width`, and `MapScale` gains
  `span`, `coordinate`, `value_of` and `ticks`.
- **Changed**: the plugin interface, version 0, in two ways a plugin may need to follow. A map's bar is now asked
  for its colours by the read's parameters `<bar>.palette`, `<bar>.scale`, `<bar>.low` with `<bar>.high`, and
  `<bar>.width`, `<bar>` the bar's name, in place of `palette`, `low` and `high`; `scenes.field` takes them as
  `colours=scenes.colours_of(parameters)` in place of `typed=` and `palette=`, and `scenes.from_plane` takes the same
  `colours=`. A map scene's values and contour levels are in their bar's coordinate, the value itself on a linear
  scale, and `scenes.d.ts`'s `Bar` gains `scale`, `span`, `ticks`, `reversed` and `clipped_ends`, the last marking each end beyond which values lie, its `low` always the lesser end.
- **Changed**: a click on a map's empty canvas with a mark chosen lets the mark go rather than moving it there;
  *Move* (M) moves it (WB-105).

WP8.22: undo and redo (ADR-004's *Plugins*; FR-31, FR-32, FR-34; QR-16; VER-102 (t), (u); VER-107 (k); VER-108
(g); VER-111; WB-107, WB-110; RUL-P8.4-3, RUL-8.20-1; RUL-8.22-1 to RUL-8.22-5). The
[plan](records/plans/phase-8/wp8.22-undo-and-redo.md) records the work, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, undo and redo. Ctrl+Z takes back the project's last edit and Ctrl+Shift+Z puts it
  back, from the keyboard, a new *Edit* menu after *File* that names the step, and the command palette's *Edit*
  area; both keys can be rebound in the settings. Every edit is covered but a setting: a value set or reset, a model
  or study made, renamed or deleted, a sweep's axes, an outline's vertices, and the values a tool holds before
  saving, such as Prepare structure's orientation, the staged charge edits, a range typed at one end and the model
  chosen in Physics. After an undo or a redo, a notice says what changed, with *Show*, which opens its item and its
  field; nothing moves by itself, and the log keeps a line. The history holds the last 1,000 edits of each project
  until the workbench stops, and the project's browser tabs share it. Meso's *Undo* and *Redo* buttons run the same
  history.
- **Added**: `Project.reload`, which reads the project file again after it was written outside the object, and
  `ProjectWindow.close_item`, which takes an item from the open items, the current one and the saved views.
- **Added**: to the plugin interface, still version 0: `Command.outsideText`, which leaves a command's keys to a
  box that takes typed text once text is typed there, as *Undo* and *Redo* leave Ctrl+Z and Ctrl+Shift+Z to the box's
  own text; the frame's read `history` (`{undo, redo}`, each the next step's label or null), its writes `undo` and
  `redo` (each answering `{label, item, path}`), and the topic `frame:history`; and the command `app:show-item`
  (`{item}`), which shows an item in its suite.
- **Changed**: every served write but the frame's `export` and `quit`, a plugin's too, is recorded as one step of
  the history of the project open when it arrives; a write that changes nothing records nothing, and no write names
  its inverse. A project's writes now run one at a time, so a long one, such as a large import, holds the next back.
- **Changed**: a value's *Reset*, *Reset* in the changed values, *Stop exposing*, *Remove variable*, *Remove axis*
  and *Discard edit* act at once and ask nothing, Ctrl+Z bringing the value back; *Discard edit* loses its
  ellipsis. Deleting a model, *Cancel all*, *Reset layout*, *Quit* and a plugin's own `confirm` still ask.
- **Changed**: an undo never overwrites a file changed outside the workbench: a tracked file or project-file key
  changed since the edit refuses the undo, says why and empties the history. An undo that would remove an item
  while it builds is refused, the history kept. No build, run or stored result is undone, and a structure file
  copied into the project stays after its import is undone.

WP8.23: the plugin interface opened (ADR-004's *Plugins*; §5.5; VER-113; RUL-8.23-1 to RUL-8.23-3). The
[plan](records/plans/phase-8/wp8.23-the-plugin-interface-opened.md) records the work.

- **Added**: to the plugin interface, still version 0: a plugin's own suites, kinds of item, settings, glossary
  terms and held values, declared by `Registrar.workbench_plugin`; the suite bar, its chords, *Go*, the project
  tree's branches and each kind's words are drawn from the listing alone. `WorkbenchApi.settings` reads the
  settings and hears them change.
- **Added**: `Context.queue`, which queues a plugin's work as a job in the open project's queue, run in its own
  thread, cancellable, its steps and lines shown; `Context.send` and the page's `server.stream(channel,
  listener)`, a plugin's own stream of messages on `<plugin>:<name>`.
- **Changed**: in `nanopnp gui`, a file sent with *From this computer…* has no size limit: the page sends it as it
  is, with the share sent and *Cancel*, and the server writes it to disk as it arrives. `python-multipart` joins the
  `gui` extra. `nanopnp.gui.workbench.suites.molecular.FILE_MOST_BYTES` is removed with the limit, and
  `nanopnp.gui.web.changes.KINDS` and `nanopnp.gui.workbench.frame.NEW_KINDS` with the listing's kinds.
- **Changed (break)**: a served tool's write takes a file of the user's computer as a part of a multipart write,
  handed to it as `interface.Upload` (`name`, `size`, `open()`, `save(path)`), closed once the write returns, in
  place of `{name, data}` with the bytes in base64. *Migration*: read the file with `file.open()` or keep it with
  `file.save(path)` during the write. On the page, `Field.send(file, sending)` takes the `File` itself, and
  `WorkbenchApi.server.upload(name, values, files, sending)` sends files with a plugin's own write.
- **Added**: `WorkbenchApi.bottom.register`, a plugin's tab in the bottom panel showing one of its views;
  `Command.menu`, which lists a command in a title-bar menu, and `Command.items`, which lists it in the row menu of
  the items of the kinds it names, opened by a right-click and Shift+F10 too; `WorkbenchApi.bus`, a plugin's values
  on its own topics within the page; and `views.retitle`, which names an open view anew.
- **Changed (break)**: `Command.group` is removed: nothing read it. *Migration*: drop it from each command. The
  project file's `workspace.frame.bottom_tab` names Analysis's tables `analysis:probes`, `analysis:quantities` and
  `analysis:cut-values`; a project saved on one of them opens the queue once.
- **Added**: five kinds of form field, in `Field.kind` and `forms.FormField.kind`: `slider` and `range` (`[low,
  high]`) between `min` and `max`, `multi` (a list of its choices' values), `code` (a fixed-width box of `lines`
  rows) and `colour` (`#rrggbb`); a field's value may be a list of numbers or of texts.
- **Added**: the example plugin (`examples/plugin/`) shows each opening: its suite *Example* with its own icon, a
  kind of item *Notes* kept as project files, a tool of the five new fields, a counting job with its stream and its
  tab *Counts*, a setting *Count to* and a glossary term.
- **Fixed**: in `nanopnp gui`, the queue and the log show a plugin's job under the label its plugin wrote, where a
  label ending in `to <word>` read as a build's stage; and a model's file is replaced whole, so that a page or a
  tool reading it while it is written never finds it empty.
- **Fixed**: in `nanopnp gui`, an item's row menu opened by Shift+F10 puts the focus on its first entry, so that
  the arrows and Enter choose from it at once; and a field the focus is on stays clear of the properties' footer
  when the footer grows under it, as it does once Meso's *Edit* has put the focus on the edit's name.
- **Fixed**: in `nanopnp gui`, the bottom panel's changed values, narrower than their columns as at 320 px, scroll
  sideways in their own box, so that the page no longer scrolls sideways.
- **Fixed**: in `nanopnp gui`, a slider's thumb sits on its track's line rather than above it, and a field whose
  default is an empty text says *Default empty* in place of a bare *Default*.

WP8.24: the results extended (FR-23, FR-28, FR-32, FR-44; NUM-23, NUM-24, NUM-26; §5.3.5; QR-13; VER-114, new;
WB-26, WB-56; the Phase 8 plan's criterion 18; RUL-8.24-1 to RUL-8.24-3). The
[plan](records/plans/phase-8/wp8.24-the-results-extended.md) records the work, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, a map group's *Streamlines* of a vector field, beside its arrows: lines traced by the
  library with a fourth-order Runge–Kutta step in arc length, each checked against two half steps, each line
  carrying an arrowhead at its middle, traced once per map and kept.
- **Added**: in `nanopnp gui`, a cut between two points. A cut along r or z becomes one by its form's *Line*; each
  end's r and z are typed in its form, and the last such cut's ends are dragged on a map. *Cut values* gains the
  average over the section for a cut along r at a fixed z.
- **Added**: a `section` plot group, *Plot over sections* on a run, a comparison or a set: each quantity's
  average or integral over the pore's cross-section against z, a series per run. With *Current*, it adds the
  current through nine sections strictly between the membrane's faces, by the same exact method as the run's
  current, and states its largest departure from it; a section at or beyond a face has no current, and the plot
  says why.
- **Added**: sets of runs. *Overlay on shown* makes a set of the two; a set's form checks its runs in and
  out, at least two. A line or section plot draws a series per run of a set, and the plot against the bias a
  marker per run.
- **Added**: a comparison's fourth drawing, *Relative difference*: the second run less the first over the larger of
  the first's magnitude and a floor, in percent on a diverging bar, the floor a thousandth of the largest magnitude
  unless typed in the form's *Floor*. A comparison's form tables *Numbers*: each number both runs
  record and each species' current, both values, their difference and its share.
- **Added**: measured data. A global group's form, section *Measured data*, sends a CSV, TSV or text file and maps
  its columns by header and unit; the library reads it into SI, refusing a missing column, a cell that is no number
  and a unit of another dimension, each by the column's name, and copies it into the project's `inputs/`. The plot
  draws it as markers with error bars and, with *Residuals*, states under it the simulation less the measurement
  against each line of a sweep: RMSE, MAE, the largest and, with error bars, χ²; a measured point beyond a line's
  solved biases is counted as left out.
- **Added**: *Export* at the end of each plot group's form (a revolution's aside): *Save figure* as PDF, SVG or
  PNG, 85 or 175 mm wide, a PNG at 300 or 600 dpi, on white, drawn by Matplotlib with each drawn run's manifest, case
  and mesh hashes in the file's metadata; and *Save data*, a plot as CSV or NPZ and a map as NPZ or as VTU on
  its run's own nodes, in SI under the stored keys. A view keeps *Save PNG* and *Save SVG*.
- **Added**: `nanopnp project figure <project> <group> --out <file> [--width-mm] [--dpi]` and
  `nanopnp project data <project> <group> --out <file>`, the format chosen by the suffix.
- **Added**: to `results.yaml` (`nanopnp/results/v0.9`, each new key with its default, so a file written before
  reads as it did): a cut's `axis: points` with `ends_nm`; a map's `layers.streamlines`, view `relative` and
  `relative_floor`; `set` and `dataset` data entries; the `section` group; a global group's `residuals`; and each
  group's `export`. A set's run with no record and a dataset whose file is lost are each listed by `problems()`.
- **Added**: `Project.results.section_currents`, `add_dataset`, `dataset`, `residuals`, `export_figure` and
  `export_data`; `RunResult.section_currents` and `RunData.section_currents`; `api.results.quantity_differences`;
  `FieldDifference.relative`; `post.streamlines.trace`; `post.sections.section_values` and `section_currents`;
  `post.datasets.read_dataset` and `residuals`; `plot.data.field_streamlines`, `segment_cutline`, `cut_samples`,
  `sweep_lines`, `pore_window` and `difference_grid`; `plot.groups.map_figure`, `plot_figure` and `save_figure`.
- **Added**: to the plugin interface, still version 0, a plot series' `errors` (an error bar's half-length per
  sample) and `joined` (false draws markers alone).
- **Changed (break)**: `nanopnp.gui.web.analysis.pore_window` moves to `nanopnp.plot.data.pore_window`, so that
  the export draws a map's close-up without the workbench. *Migration*: import it from `nanopnp.plot.data`.

WP8.25: Python beside the workbench (ADR-004's *Built in Phase 8* and desktop-wrapper NOTEs; §2.6; §5.3.5; FR-28,
FR-32; CON-07, CON-09; VER-115, new; WB-108, WB-121 to WB-123; the Phase 8 plan's criterion 20; RUL-8.25-1 to
RUL-8.25-3). The [plan](records/plans/phase-8/wp8.25-python-beside-the-workbench.md) records the work, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, *Copy Python* at the end of each Analysis plot group's *Export*, and as a command
  in the palette: a short script on the clipboard that opens the project by its folder, reads
  the plot's numbers by `project.results.data` and saves its figure by `export_figure`, naming the group by its id
  and a map over a sweep by the scrubber's point.
- **Added**: in `nanopnp gui`, *Open in Marimo* beside it, and as a command in the palette: a marimo notebook
  of the same steps saved as `notebooks/<group>.py` in the project, never over a notebook there, and opened in a new
  browser tab. The workbench starts one `marimo edit` server per project, on the loopback with a token of its own
  kept off its command line, and stops it with itself. Without the `notebook` extra, the action is held and names
  it.
- **Added**: in `nanopnp gui`, the *Console* tab, last in the bottom panel in every suite, and *Show console*:
  Python run in a process of its own per project, started by the first source sent, with the open project
  as `project` and the package as `nanopnp`; IPython's prompt where it is installed and a plain prompt otherwise,
  its status naming which; *Interrupt* (or `Escape`) and *Restart* (asked first), set in the box as icons; and the
  last 100 sources recalled by the arrow keys. Each source is coloured by Python's syntax, in the box as you type
  and above it once sent, and stands with its output as one block whose output folds by a chevron. A source is at most 64 kB and one runs at a time; the console keeps its last 5,000 lines, as text alone;
  *Restart* and the server's stop end the process and what it started within 5 s.
- **Added**: the workbench follows the open project's files: a change that another program, the console or a
  notebook makes to the project file, a model, study or sweep file, the results file, an input or a run is shown
  within about a second, forgetting what an undo forgets of it. A change from outside is no step of the history,
  and the undo of an edit of a file changed since is still refused.
- **Added**: `Project.results.data`, `figure`, `script` and `notebook`; `nanopnp.api.project.scripts`.
  `Project.export` copies the project's `notebooks/*.py`.
- **Added**: the `console` extra, `ipython>=9.19.1` (BSD-3-Clause, with fifteen packages each under a BSD, MIT, ISC
  or Apache-2.0 licence). `nanopnp gui --selftest` runs `1 + 1` in the console's IPython shell where it is
  installed.
- **Added**: to the plugin interface, still version 0, the host's hidden command `app:show-bottom` (`{tab}`), which
  opens the bottom panel on a tab the shown suite lists.
- **Added**: in `nanopnp gui`, *Copy Python* and *Open in Marimo* also stand as icons in each Analysis plot's own
  toolbar, after its saves, and *Export*'s two buttons show the same icons beside their words. To the plugin
  interface, still version 0, an action's `symbol`, an icon drawn before its label, and a scene's `commands`, which
  a view's toolbar draws as icons that run a workbench command.
- **Changed**: the frame's writes that make, clone, rename or delete an item, a new study and an import name the
  topics of each kind of item they write, so that a page reads those items again.

WP8.26: Meso's outline editor and charge probe (FR-07, FR-08, FR-13; §5.2.1; QR-16's NOTE on the keyboard; VER-107 (i);
VER-117, new; WB-128, WB-129; the Phase 8 plan's criteria 8 and 18; RUL-8.26-1 to RUL-8.26-3). The
[plan](records/plans/phase-8/wp8.26-mesos-outline-editor-and-charge-probe.md) records the work, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: `geometry.contour.smooth_vertices`, a Taubin pass over the selected vertices of a loop alone, with the
  other vertices held and the neighbours weighted by the inverse lengths of their edges, so that an evenly spaced
  loop selected whole gives `taubin` and an unevenly spaced run stays where it stands; `isolines`, every
  marching-squares line of an `[z, r]` map at a level, open or closed; and `snap_to_lines`, each point moved to its
  nearest point on those lines.
- **Added**: `geometry.profile.vertices_from_text`, which reads pasted rows of vertices as `profile_from_csv` reads a
  table: a comma, a tab or spaces between numbers, `#` a comment, a first line without a number a header, two
  numbers r and z or three a vertex's number, r and z. Rows that all carry a vertex's number are placed in its order,
  so a copy of a table sorted by r or z reads back as the loop. A line that is none of these refuses the whole text
  and names the line.
- **Added**: `plot.data.ResidueCharges.probe` and `ChargeProbe`: a deposit's volume charge density at a point in e
  nm⁻³, the residues adding most of it with their densities and shares, and the rest as *Others*, which together
  sum to the density.
- **Added**: in `nanopnp gui`, Meso's Outline edits long outlines. Select vertices with a click, Shift and a click,
  Shift+`[` and Shift+`]`, or Shift and a drag; the arrows move every selected vertex. The map's strip holds the
  vertex tools as icons, each named in its tooltip: *Insert vertex*, *Delete vertex*, *Select all*, *Smooth*, *Snap
  to isolevel*, *Align r*, *Align z*, *Paste vertices*, *Undo* and *Redo*; each press is one step of the history.
  *Zoom to* fits the map to the constriction or to a failed check. The *Vertices* table beside *Residues* lists each
  vertex's r and z, typed in their cells, copied by *Copy CSV*, and pasted from a spreadsheet by Ctrl+V. The
  vertex marks are sized to the loop on screen, and the map draws the isolevel's contour in its own colour each time
  a level is written.
- **Added**: in `nanopnp gui`, a probe on Meso's Charge map says the charge density at the point, and *Residues at
  the probe* lists the five residues adding most of it with their shares; *Clear probe* lists every charged residue
  again. Linked, the probe picks its first residue on the molecule.
- **Added**: to the plugin interface, still version 0, a map's marks' `vertices.selected` and `tools`, the writes
  `select`, `shift`, `tool` and `paste`, a map scene's `places`, which the strip lists under *Zoom to*, a table's
  `TableWrites.paste`, which Ctrl+V on the table sends, and a view's `beside: "tab"`, which opens it as a tab of the
  area of the view listed before it.
- **Changed**: Outline's form keeps *Edit outline*, *Seed from map*, the chosen vertex's r and z, *Measure*, the
  edit's name, *Discard edit* and *Save edit*; the vertex tools moved to the map's strip.
- **Changed**: the labels "stages 2 to 4" read "Density and Outline", "Outline, stage 4" reads "Outline", "Picture"
  reads "Map" and "Legs" reads "Conservation checks"; Outline's "Simplification" reads "Tolerance", which its box's
  width no longer cuts short.
- **Fixed**: in Meso, the overlay's *Reset* shows once its level differs from its opening level; a probe on
  Density's section at negative x stays where it is placed; and the deployed charge's drawing says its four steps
  with *Cancel drawing*, says a drawing that ends without its answer stopped, and does not start it again until
  *Cancel drawing* is pressed and the layer chosen again.
- **Fixed**: in `nanopnp gui`, a view's tooltip shown by the pointer hides on Escape wherever the focus is, and a
  table's number boxes hold ten characters under widened text spacing. In a narrow form, a layer's boxes, as every
  row of several fields, start at one edge.

WP8.27: Continuum and Physics, a second pass (FR-10, FR-16, FR-39, FR-45; PHY-10; CON-10; §5.3.1's NOTE on a model's
exposed values; VER-118, new; WB-130, WB-131; the Phase 8 plan's criteria 8 and 18; RUL-8.27-1 to RUL-8.27-3). The
[plan](records/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md) records the work, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: `mesh.quality.worst_elements`, the n elements of least min(SICN, gamma), ties by the lower index;
  `plot.data.CorrectionCurves.wall_factor`, each correction's wall factor alone, which reads no concentration; and
  `materials.corrections.parse_corrections`, which reads a parameter set from its text, and `own_sets`, the parameter
  sets a folder holds.
- **Added**: in `nanopnp gui`, Continuum's *Mesh quality* opens under the mesh and plots SICN and gamma whatever the
  colouring, each bar picking and outlining its elements; *Worst elements* lists the ten worst, each one *Zoom to*
  away; and *Edges* on the map's toolbar hides the elements' edges. Region gains the grip *Membrane centre*, *Zoom to*
  › *Whole region* and *Pore*, grips whose text names their place and the value they set, and a picked domain's values
  first, under its name.
- **Added**: in `nanopnp gui`, Physics' Electrolyte chooses its parameter set among the shipped sets and the
  project's own, adds one *From this computer…*, and copies the chosen one into the project by *Clone*; a set of the
  project's own is edited as text in *Text*, saved as the box is left, each save a step of the history. A folding
  table summarises the set's values, and *All corrections* and *No corrections* set every correction the model reads.
- **Added**: in `nanopnp gui`, Equations marks *Unverified* beside a block holding a term no analytic case verifies,
  and lists a term in force with no display record under *Terms not verified*.
- **Added**: to the plugin interface, still version 0, a form section's `folds` and `folded`; a map pick's answer
  `{item, field}`, which opens and focuses that field; `Context.tab`, the browser tab that sent a call; a handle's
  `relative`, stepped from its drawn place (`HandleMark.relative`); a plot series' `muted`, drawn faded;
  `EquationBlock.unverified` and `scenes.equations(..., unverified=)`; and `scenes.from_plane(..., choosers=)`.
- **Changed**: in `nanopnp gui`, a section of a form the chosen physics model reads none of opens folded under one
  sentence, and its controls stand disabled when unfolded; a correction's *Bulk* and *Wall* beside `none` are off and
  held; and Electrolyte's chart draws a correction not applied faded and named "not applied", so it is never blank.
- **Changed**: in `nanopnp gui`, Electrolyte's lower graph draws each wall factor alone, with or without a typed
  concentration, equal curves once and none that is 1 throughout.
- **Changed**: in `nanopnp gui`, *Mesh parts* is one table whose groups fold; the mesher `gmsh` is held with "Not
  installed. Install the gmsh extra." where its extra is absent, and asking imports nothing; *Built over* reads
  *Molecular model*.
- **Changed**: in `nanopnp gui`, a click on a part of Physics' Conditions map opens the value it sets, a solid its
  permittivity; *Variable names* gains *Unit*, names a vector's components and lists the model's fields where the
  shown study does not resolve; an end of an exposed range typed alone is written alone, its other end open, and each
  unit is its field's symbol; and *Shown in*, the pick and *Show mesh* are held per browser tab.
- **Changed**: in `nanopnp gui`, a form one of whose labels would run past its column beside its box stands every
  label above its box, as a narrow pane does, so no label runs under its box.
- **Changed**: the history tracks each parameter set of the project's own in `inputs/`; every other input stays
  untracked.
- **Removed**: Physics' note "The study uses this model."
- **Fixed**: a field's refusal no longer vanishes when the reads of an earlier write land after it.

WP8.28: Study's runs and setup (FR-25, FR-27, FR-31, FR-32; QR-13, QR-16; VER-121, new; VER-102 (o), VER-103 (z) and (aa),
VER-108 (c) and (h); WB-82, WB-98, WB-102, WB-138, WB-140 to WB-143; the Phase 8 plan's criterion 14; RUL-P8.4-16, RUL-8.28-1
to RUL-8.28-6; REV-8.10-5, REV-8.28-1). The [plan](records/plans/phase-8/wp8.28-studys-runs-and-setup.md) records the work, and
[the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it closes.

- **Added**: `Project.runs.sweep_points`, a sweep's points as `SweepPoint`, each with its status, its run folder and its
  numbers, read from the sweep's folder, an unreadable member being that point's and no refusal;
  `api.results.manifest_differences`, the paths at which two runs' manifests differ; and `Project.studies.preflight`, a
  `Preflight` of the stages a run would build and reuse, how long they took last time, the values the study sets
  itself and its outputs, no stage being run for it.
- **Added**: in `nanopnp gui`, *Runs* lists each sweep of the study as one row, "Sweep over bias, 22 Dec 13:40", which
  counts its points by state and opens to show them, also after a restart. A box filters the list.
- **Added**: in `nanopnp gui`, a picked sweep's form holds *Cancel sweep…*, which asks first and leaves solved points
  their results, *Retry failed* and *Run the rest*, each naming its count.
- **Added**: in `nanopnp gui`, two tabs behind *Convergence*: *Manifest*, the picked run's manifest with the switches
  away from the validated default first, and *Differences*, each case value, manifest value and number that differs
  between it and the run or point chosen under *Diff with*.
- **Added**: in `nanopnp gui`, *Before the run*, beside the study's column on its map, says whether the study can run, what the run
  builds and reuses, how long that took last time, its outputs, threads and physics, and the values the study sets
  itself, each a link; and *Run all not run* on the project map queues each study that has no run.
- **Added**: in `nanopnp gui`, the right edge of a table's column head sets the column's width, by a drag or by the
  arrow keys; a double click, or Enter, shows the longest text whole and then gives the width back, and *Show the
  table's texts whole* in the *View* menu does so for every column. A width lasts until the page is loaded again.
- **Added**: to the plugin interface, still version 0, a table's `levels`, `opens` and `fold`, rows shown and hidden
  under a row; a scene's `pace_ms`, the least time between two reads; a form note's `quiet`, which a screen reader is
  not told of; `columns` of a `multi` field; and a table's `fit`, its columns sharing the view's width.
- **Changed**: a sweep's member that is cancelled leaves the record of its point's earlier solve in place, where it
  wrote *cancelled* over it.
- **Changed**: in `nanopnp gui`, a table of more than 200 rows draws the rows near the visible ones alone, its copy,
  filter, sort and keys acting on all of them.
- **Changed**: in `nanopnp gui`, *Outputs* is a checkbox per output, in two columns where the pane is wide enough.
- **Changed**: in `nanopnp gui`, *Runs* reads a run's record once while its file stands, and its views read a moving
  run at most every 500 ms.
- **Changed**: in `nanopnp gui`, a screen reader is no longer told of each Newton step of the picked run, nor of each
  point of a sweep: the queue's spoken line reads "Queue running" until nothing waits or runs.
- **Fixed**: in `nanopnp gui`, a value the study sets itself no longer widens *Values* past a narrow pane, cutting every
  box in it: each label stands above its box there.
- **Fixed**: in `nanopnp gui`, the tabs of an area too narrow for them scroll sideways, the tab shown brought into sight;
  those past the edge could be neither seen nor pressed.
- **Removed**: the header *The sweep's points* in *Runs*, whose points stand under their sweep's row.

WP8.29: the sweep's generators and the cluster script (FR-24, FR-25, FR-31, FR-39; CON-07; QR-13, QR-16; VER-123, new;
VER-108 (g); WB-46, WB-82, WB-119, WB-144, WB-145; the Phase 8 plan's criteria 14 and 18; RUL-P8.4-12, RUL-8.29-1 to
RUL-8.29-7). The [plan](records/plans/phase-8/wp8.29-the-sweeps-generators-and-the-cluster-script.md) records the work,
and [the audit's ledger](records/plans/phase-8/audit-ledger.md) the findings it closes.

- **Added**: to the sweep file, `generate:` in place of an axis's `values:`, a recipe of linear, logarithmic or
  symmetric steps. An axis with a recipe and no `origin:` starts at its value nearest zero.
- **Added**: to the sweep file, `sample:`, a Latin hypercube or Sobol sample over ranges, drawn again identically from
  its seed. Each of its points is solved from scratch, all in one wave. The plan and the dataset record the sample.
- **Added**: to the sweep file, `csv:`, the points of a CSV read each time the sweep is planned, and
  `nanopnp sweep import`, which writes the sweep with those points copied in. A project lists, embeds and exports a
  linked CSV.
- **Added**: `nanopnp sweep plan` prints how each axis is made and where it starts, and about how long the sweep will
  take from the times that earlier runs recorded; with `--json`, as `axes`, `workers` and `estimate`.
- **Added**: `nanopnp sweep script`, which writes a script that runs a planned sweep wave by wave and collects its
  dataset, as Slurm job arrays or as one shell script.
- **Added**: `nanopnp sweep run --runs`, the folder that keeps the points' run folders, such as a project's `runs/`.
- **Added**: to the run record, `built_seconds` of each stage taken from the store: the time that building it took in the
  run the record writes over, so that a study run again keeps the basis of its time estimates. A record without the key
  reads as before.
- **Added**: in `nanopnp gui`, *Sweep* makes an axis's values by linear, logarithmic or symmetric steps, shows and sets
  each axis's origin, draws a sample, and imports a CSV of points, linked or copied in. *Plan* says how many points run
  at once and about how long they take, *Points* where each point starts, and *Write cluster script* writes the script
  into the sweep's folder. Its explanations stand behind an (i) symbol by each name, and its names above their boxes
  while the pane is narrow. A sweep set up in the form holds at most 10,000 points.
- **Added**: to the plugin interface, still version 0, a form's table names a field that has no column by the field's own
  label.
- **Changed**: in `nanopnp gui`, a sweep file that does not load says why in *Sweep*, where the form read as one with no
  axis.
- **Changed**: *Before the run* times a run by when its stages were last built, also after the study was run again.
- **Removed**: `examples/05-clya-reference/render_slurm.py`, whose work `nanopnp sweep script` does.

WP8.30: the GUI tests made fast and steady (CON-13; VER-78; VER-79; VER-101 to VER-108; §7.1; §7.6;
RUL-P8.5-1 to RUL-P8.5-4; RUL-8.30-1 to RUL-8.30-9). The
[plan](records/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md) records the work and its measures.

- **Fixed**: on macOS, a workbench server that a Python process started in the background, and that has ended
  without that process reaping it, is seen to end at once, where a stop used to wait its full 30 s: without `/proc`,
  `nanopnp.gui.web.background.process_alive` reads the process's state from `ps`, and a zombie has ended.
- **Changed**: for contributors, the browser tests are a suite of their own, `tests/gui/` (`frame/`, `states/`,
  `suites/`, `views/`), marked `gui` by their folder. `uv run pytest` and a pull request's two browser legs, `tests
  (gui-suites)` and `tests (gui-frame)`, run it; the push gate runs none of it, and `ci` now marks only Tier 2's
  heaviest tests. Each worker keeps one Chromium and one workbench server per state, and each test resets the state
  it reads. A failing browser test in CI leaves its Playwright trace and screenshot as an artefact, kept 7 days.
- **Changed**: for contributors, the tests of Tiers 1 and 2 sit in folders named after the library's subpackages
  (`tests/tier1/mesh/`, `tests/tier2/physics/`, …), with `architecture/` for the guards and `examples/` for the
  worked examples. Every folder under `tests/` is a package: import a test module or helper as `from
  tests.gui.gui_server import until`, and reach the repository through `tests.REPOSITORY`. No two test modules may
  share a name.
- **Changed**: for contributors, a browser, server or process test waits on a condition, never on the clock. Ruff
  refuses `time.sleep` in `tests/gui/` and `tests/tier1/gui/`, and a guard test refuses `wait_for_timeout` and
  `networkidle` there. `pytest-playwright` joins the `dev` group, and CI caches Playwright's browser download.
- **Changed**: for contributors, the knowledge base's `[tested: …]` tags and the specification's test paths must
  name tests that exist, which the `records` tests check.

WP8.31: the library of models, in the library and on the command line (FR-50, FR-25, FR-32, FR-38; QR-13; §5.3.1's NOTE
on model files; §5.3.5's NOTE on the project; VER-119, new; the Phase 8 plan's criteria 22 and 23; RUL-8.31-1 to
RUL-8.31-4). The [plan](records/plans/phase-8/wp8.31-the-library-of-models.md) records the work; its screens are WP8.32's.

- **Added**: `Project.models.used_by`, `built_on`, `studies_of` and `unused`, which say what uses a model and what it is
  built on, and `tidy`, which deletes the models it is given in one step or refuses them all.
- **Added**: `Project.runs.staleness` and `stale`, which say whether a finished run is out of date and what changed, and
  `Project.models.impact`, the studies and finished runs an edit reaches. A project notes each rename of a model in
  `renames.yaml`, by which a run finds its renamed model.
- **Added**: forks of every kind of model, by `Project.models.fork` and `fork_for_study`; and `send_back`, which moves a
  fork's values into the model it follows, or with `check=True` says what that changes.
- **Added**: `Project.library`, the models of three sources: the project's, the user's own library's and the shipped
  ones. `take` copies one in with its inputs, `save` writes one to the user's library, and `update` and `take_update`
  offer and write what a taken model's source changed. The user's library is `library/` in the user's nanopnp folder, or
  `$NANOPNP_LIBRARY`, which `nanopnp env` prints.
- **Added**: five shipped models in `data/library/`: the physics models `epnp-ns-nacl`, `pnp-ns-nacl` and `pnp-nacl`, and
  a starter pore, `no-structure` with `cylinder-2nm`, a toy geometry.
- **Added**: `nanopnp model`, with `list`, `users`, `stale`, `fork`, `send-back`, `tidy`, `take`, `save`, `updates` and
  `update`. `send-back`, `tidy` and `update` write only with `--yes`.
- **Added**: the public names `ProjectLibrary`, `ModelUsers`, `BuiltOn`, `Impact`, `SentBack`, `Staleness`,
  `LibraryModel`, `Update` and `Origin`.
- **Changed**: a model file may hold `version` and `origin`, and `variant_of` on a model of any kind. A linked variant
  holds any value of its kind, not `charge.edits` alone, and its source may hold `charge.edits`.
- **Changed**: a value set on a linked variant equal to its source's leaves the variant's file, and removing one makes
  the variant follow its source again. `Project.models.set_values` takes `defaults`, the paths to return to their defaults,
  which a variant then holds itself.

WP8.32: the project tree by study, the project map and the Library (FR-50, FR-31, FR-32; IF-09; QR-13; VER-120, new;
VER-78 (a), VER-102, VER-106 (h), VER-108 (b) and (f), VER-116 (q); the Phase 8 plan's criterion 24; RUL-8.32-1 to
RUL-8.32-6). The [plan](records/plans/phase-8/wp8.32-the-project-tree-the-map-and-the-library.md) records the work.

- **Added**: the suite *Library*, `Ctrl+Alt+0`: the project's models, the user's own library's and the shipped ones, in a
  table that says what each model is and in a matrix of models against studies, with every action on a model, *Tidy
  unused* and the updates a taken model's source offers.
- **Added**: the project map, a column a study and a row a stage, on which a project opens. It lights what a change of a
  model reaches.
- **Added**: *Change…*, a window that lists the models of every source and how each differs from the one in use.
- **Added**: a note over the form of a model several studies use, with *Fork for this study*; and on the map, how many
  of a study's runs are *out of date*, with the first value that changed.
- **Added**: *Back*, `Alt+Left`, over the tab's last 50 places.
- **Added**: `Project.library.differences`, `Project.studies.clone` and `ladder_off`, and `study=` on
  `Project.library.take`, which names the model taken in a study in one step.
- **Added**: the setting *library_folder*, the folder of the user's library, which `$NANOPNP_LIBRARY` overrides.
- **Added**: to the plugin interface, the commands `app:dialog` and `app:dialog-close`.
- **Changed**: the project tree lists each study with its models and their tools, in place of a heading for each kind of
  model. A model no study uses stands in it only while it is selected.
- **Changed**: a fork's values are set in Molecular's *Prepare structure*, *Ensemble* and *Protonation*, which held a
  linked variant's before, and a fork's form shows what its source gives beside each value of its own. A reset of such
  a value follows the source again, by `resets=` of `Project.models.set_values`.
- **Changed**: a study made over, or given, a physics model solved in one step takes `numerics.continuation: none`. The
  key stays when the model changes, and Study setup says that continuation is off.
- **Fixed**: what another program wrote to a project's results while the workbench read them was shown only after the
  next change; the tree of results now shows it within a second or two.
- **Removed**: Study setup's graph and its three lists of models, which the map and *Change…* replace.

The 33 findings of a review of half the codebase are fixed, except one that is documented
([the review](records/code_reviews/pr957.md); RUL-p957-1 to RUL-p957-6).

- **Fixed**: a run records each input file as it read it. A file edited while the run solved was recorded with its new
  contents, and the next run could replace the first one's results.
- **Fixed**: an installed correction model that does not declare `use_wall` is given the wall distance. It was evaluated
  as if far from every wall, without a warning. Solves with such a model run again once.
- **Fixed**: a parallel sweep goes on when the system kills a worker, where it waited for ever. The interrupted points run
  again one at a time; one killed twice is recorded as failed (RUL-p957-2).
- **Fixed**: two programs that change one project both keep their changes, and a project file that does not read is never
  replaced by a save (RUL-p957-3).
- **Fixed**: a sweep's points can be reproduced, exported and reopened from any folder.
- **Fixed**: a project's parallel sweep saves its runs in the project, and an export of a moved project holds its result files.
- **Fixed**: the workbench's background server and *Open in Marimo* import no module from the project's folder, and another
  local program's cookie no longer locks the user out.
- **Changed**: a sweep point whose neighbour's solution is no usable start is solved again from scratch (RUL-p957-1). The
  points of a pH sweep from a protein structure run side by side.
- **Changed**: these are refused with a message (RUL-p957-6): PQR files joined without `MODEL` records; a charge edit on a
  residue that a chain holds more than once; `eof_rate` or `analyte_force` with `physics.flow: false`, which a case from
  `Case.cylinder` asks for by default; a PDB ensemble whose models hold different atoms; and a project whose item names lead
  out of its folder.
- **Changed**: a run whose name holds a character such as `/` or `:` gets a new folder name.
- **Changed**: the fields and section currents of a finished run that keeps no copy of a correction file its case names by
  path are refused if that file has changed since. They were computed with the new coefficients, without a message.
- **Changed**: a measured file with a quote that does not close in its cell is refused, naming the line.
- **Changed**: `ProjectResults.write` refuses results that changed since the caller read or wrote them; `ProjectResults.changing`
  holds the project over a read and a write. `Problem.item` and `Problem.suite` can be None. `ProjectFolder.write` is removed.
  `nanopnp.pipeline.run.WORKSPACE_DIRNAME` moved to `nanopnp.io.store`.
- **Added**: `nanopnp project adopt-runs` and `Project.runs.adopt` move the runs an earlier parallel sweep left in `store/runs`
  into the project (RUL-p957-5).
- **Added**: `Project.discard`, `ProjectRuns.strays`, `AdoptedRuns`, `WorkerKilledError`, `ProjectBusyError`,
  `StoreUsage.scratch_bytes`; `nanopnp store prune` counts and removes the scratch files that killed runs left.

The failures left in the nightly run on Windows are fixed.

- **Fixed**: a console of the workbench ends with every process its code started. Such a process could keep running once
  the workbench had stopped on Windows, and on any system once the workbench was killed.
- **Fixed**: `nanopnp gui --dev` reloads on Windows without sending Ctrl+C to the other programs of its terminal, and no
  longer waits for ever for a worker that does not stop.

A cylindrical pore's electrodes lie on its reservoirs' far edges alone, never across its mouth (FR-09).

- **Fixed**: about one built-in cylinder in four, by its radius and membrane thickness, had a mouth named as an
  electrode as well, because the mouth's height rounded just past the membrane's face. Most often it was the cis mouth,
  sometimes both, and rarely the trans mouth alone. The run passed every gate with a wrong current: 126.3 pA for one
  charged pore of 1.95 nm radius, where 105.3 pA is right. A right run's manifest records two `interface` edges under
  the region's `edge_counts`; an affected one records one, or none. Run such a case again, and make again any mesh file
  exported from it.
- **Changed**: every built-in cylinder is built and solved again when next asked for, because its stored key moved.
  Runs already finished keep the numbers they recorded. `nanopnp reproduce` reports a cylinder run made before this
  change as not reproduced, because its stage keys moved: where the lines it lists are all `artefacts.` keys, the
  numbers agree and the run was right. For an affected run it stops and says that the generated mesh has moved.
- **Changed**: a cylinder with an edge whose name does not fit the faces beside it is refused, naming the edge.

- **Changed**: in `nanopnp gui`, every form stands each name above its box while the pane is narrower than 400 px, and
  each explanation behind an (i) symbol by the name, as *Sweep* does. The settings and the dialogs that import a case and
  export a project explain themselves so too. A value, a default, what an empty box stands for, a warning and why a control
  is held stay in sight.
- **Changed**: to the plugin interface, still version 0, a field's `help` stands behind an (i) symbol by its name in every
  form, and its `hint` stays in sight under the box, for a value such as what an empty box stands for.
- **Removed**: from the plugin interface, still version 0, a served form's `tips`, which every form now does. A plugin that
  sets it is refused: leave it out.

A file that does not read is refused by its name, and nothing is written over it
([the review](records/code_reviews/pr973.md), CR-51, CR-54, CR-57, CR-63 and CR-68 to CR-72).

- **Changed**: `nanopnp sweep run --index` refuses `--csv`, `--fail-fast` and `--workers` above 1, which had no effect there.
- **Changed**: the exit code is 141 where the program reading the output stops early, as `head` does. It could be 1, with a
  message about an unexpected error. A command that failed keeps its own code.
- **Fixed**: a workbench settings file with a mistake in it is kept as `workbench.yaml.bak`. The next change of a setting
  wrote over it, and every other setting was lost.
- **Fixed**: a project file with a mistake, or in an encoding other than UTF-8, gives the workbench's own message in every
  form. One study file could stop the Physics form of a sound model.
- **Fixed**: a YAML file with a value that cannot be, such as the date `2020-13-45`, is refused by its name. It was an
  internal error.
- **Fixed**: `inspect`, `run`, `sweep plan`, `sweep run` and `validate` refuse a file that does not read with exit code 3, and
  a log file that cannot be opened is a usage error. They reported an internal error.
- **Added**: `EXIT_PIPE` in `nanopnp.core.errors`.

Contributors' browser tests run in CI legs of about equal time.

- **Changed**: for contributors, a pull request's browser tests run in CI legs cut by each test's recorded time,
  `tests (gui-1)` onwards, where four legs split them by file and the longest took about 12 minutes; `uv run just
  gui-seconds <run>` records the times again from a CI run.

Contributors' browser suites and states run in three CI legs.

- **Changed**: for contributors, a pull request's browser suites and states run in three CI legs, `tests
  (gui-suites-1)` to `tests (gui-suites-3)`, split by file and balanced by each file's measured time, where one
  leg took about 16 minutes; a file no leg names runs in the third.

The actions that CI runs are locked to commits.

- **Changed**: for contributors, every outside action that a workflow uses runs at the commit that
  `.github/workflows/actions.lock` records, and CI's `lint` job checks that file; Dependabot updates the actions once
  a month. [`SECURITY.md`](SECURITY.md) says what this protects against.

A map's probe labels and Region's reservoir line say what is drawn (VER-112, VER-118).

- **Added**: `post.fields.field_difference_at` reads two runs and their difference at points, and
  `FieldDifference.relative_at` gives the relative difference there on the grid's floor.
- **Fixed**: in Analysis, a probe's label on a map of two runs or of a sweep gives the value that the map draws there,
  where it gave the first run's; a mirrored map marks the probe on both halves, each with its own run's value; and a
  probe placed or typed at −r is kept at r.
- **Fixed**: in Continuum, an idealised pore's *Reservoir boundary*, its picked *Outer boundary* and its *Whole region*
  follow the two quarter discs about the mouths, where they followed one circle about z = 0.

Messages, help and the workbench say no specification identifier, and say values in plain words.

- **Changed**: a refusal, a warning, a help text, an exit code's meaning and every text the workbench shows name no
  requirement, ruling or finding identifier and no section number. The clause is on the error's new `rule` field,
  which `Refusal` carries and `--traceback` prints; an error class with its own constructor takes `rule=`
  (RUL-p801-1).
- **Changed**: a refused case value is said as what the schema asks, as `charge.ph: Value ≤ 14.`, with no
  `Value error,` prefix; no message prints a Python list, tuple or mapping (RUL-p801-2).
- **Added**: `nanopnp.core.errors.listed` and `worded`, `nanopnp.io.case.asked` and `said`, and
  `nanopnp.charge.edits.check_edits`, which moved from the pipeline's checks.
- **Added**: `nanopnp.core.errors.RuledValueError`, which a Pydantic validator raises with its clauses, and
  `rules_in`, which reads them: a schema's refusal, `CaseValidationError` and a field document's, carries them in
  its `rule`. A logged warning carries its clauses in the record's `rule` attribute, set by
  `extra={"rule": …}` (RUL-p801-1).
- **Changed**: in the rebuilt workbench a row's reset, drop, stop and close are icon buttons with a tooltip; each
  level of the tree is set in with a guide line; a long name in a table stays on one line, whole in its tooltip, with
  a copy button; a plot of two series or more has a key; a section's title stands at its content's edge (WB-82 to
  WB-86).

The review items that pull requests 957 and 961 left open are resolved: REV-p957-1 to REV-p957-3 and REV-p961-1 to
REV-p961-3 (RUL-p957-7).

- **Added**: a run keeps its own copy of each correction file its case names by path, in `corrections/` in its folder. Its
  fields and section currents, a reproduction and a rebuild use the copy, so you can edit, move or delete your file, and
  exports take the copies along. A run made before this has no copy, and is refused as before if its file changed.
- **Added**: the workbench marks a run whose models changed since it was solved as *out of date*, with the first value that
  changed, in Study and in Analysis. Study's *Case* and forms and the project map now follow a model changed while they are open.
- **Added**: *Zoom to* on a result's map lists the whole region and the pore. *Cut values* says what each section's average
  covers, and `SectionValues` gains `solids`.
- **Added**, in the plugin interface (version 0): a view's `share`; the tool state `stale` with an optional `tip`; a tree
  node's `stale`; `tool` for `app:show-field`; `stale` on a scene's head, `outline` on a label, `mirrored` on a cut's
  mark, `outdated` on a table's rows, `also` on a filled region and `banded` on a plot. A tree's
  `empty` note shows in the view area while no view is open, the tree giving its title alone.
- **Changed**: *Run study* is held, with the reason and a link to the field, while a check refuses the study. A
  run that a check refused reads *blocked* everywhere, and one that was dropped or cancelled reads *stopped*.
- **Changed**: a model or a study that cannot be read or resolved is *blocked* wherever the workbench names it, and a value
  that must be positive says so shortly, as *It must be > 0 nm.*
- **Changed**: one notice stands for the last undo or redo, with the value it went from and to. *Convergence* opens taller,
  with the rung numbers above its plot, and areas side by side keep their shares when the window or the bottom panel
  changes size.
- **Changed**: a sweep axis that holds one number twice, such as `1` and `1.0`, is refused, and so is a structure download
  over 1 GiB.
- **Changed**: `nanopnp.pipeline.case.resolve` takes `corrections=`, `nanopnp.api.project.transfer.importing` takes staged
  copies, and `nanopnp.api.reproduce.check_inputs` returns the copies to read.
- **Fixed**: importing, embedding or taking a large input file, and adopting runs from another disk, no longer stop another
  program from saving to the project. An import, or a save to your library, that fails at its end leaves nothing behind,
  and no longer keeps another program from saving to the library.
- **Fixed**: a library folder that is a link can no longer take a model from itself or save one to itself.
- **Fixed**: a YAML file whose aliases expand without end, or that contains itself, is refused; it stopped the program. A
  date that does not exist, in a correction, field or reference file, is refused by the file's name.
- **Fixed**: `nanopnp gui` and *Open in Marimo* no longer end in a traceback when another program answers on their port, and
  a broken download of a structure is refused in words.
- **Fixed**: a power cut leaves no empty store entry, project file, model, study, copied input or run record, and an empty
  entry that an earlier version left is made again.
- **Fixed**: an export without fluid fields removes the fluid files of an earlier export in the same folder.
- **Fixed**, in the workbench's maps: a cut along z stands on both halves of a mirrored map; labels of near cuts are not
  drawn over one another; colour bars have numbers between their ends, and their note gives the range of the whole field;
  and names stay inside the frame. A cut that an earlier version stored at a negative radius is read at its radius.
- **Fixed**: a study or a model whose file holds two refused values can be corrected one value at a time.
- **Fixed**, in the workbench's Study: a model file outside the project is named by its path, where the project's model of
  the same name was shown and opened; and a problem with a value the study sets itself links to *Study setup*.
- **Fixed**, in the workbench's molecule view: a click made while the view still reads what it drew picks its residue. It
  picked nothing, now and then or, on a slow computer, each time.
- **Fixed**, in the workbench's frame: a problem's link brings its field into view; a wrong word in a model file is shown as
  it is, where the default was shown; *Runs* and *Rungs* no longer cut off columns; and the tree breaks no name inside a
  word.

Contributors' push gate leaves its slowest tests to CI.

- **Changed**: for contributors, `.claude/hooks/gate.sh run` leaves the tests that `tests/ci_tests.txt` lists,
  each of 1.5 s or more, to the CI run of a pull request that is ready; `uv run just ci-tests` records the
  list again.

What makes two cases the same, or a finished run readable, is checked where it was assumed
([the review](records/code_reviews/pr973.md), CR-39 to CR-43 and CR-59 to CR-61; RUL-p976-1).

- **Changed**: `nanopnp validate case-hash` gives other hashes than before. The hash now covers the sizes of an idealised
  pore and the contents of a correction file given by its path, and leaves out the revision of this program's solver.
  A reference set stays valid when the solver changes, and none is accepted for an idealised pore of another size.
- **Changed**: `nanopnp validate compare` refuses a field whose probe points all lie on the axis. Its main error was
  reported as 0, whatever the fields held.
- **Changed**: a finished run whose case names a correction file by its path is refused if the store no longer holds the
  record of that file. The fields and currents were computed with the file as it is now, without a message.
- **Fixed**: a damaged reference file is refused by its name, where it was reported as an internal error.
- **Added**: `nanopnp.post.export.check_recorded` and `nanopnp.solve.state.LostRecordError`.

The background server is found when it is busy, and a stale tab no longer writes into another project.

- **Fixed**: `nanopnp gui` refuses, with exit 2, to start a second server beside a background server
  whose process runs but does not answer, naming its address and `nanopnp gui --stop`; the server's
  record names its process's start time, so a record whose process id another process now holds is
  dropped, and `nanopnp gui --stop` never ends such a process by force. The JSON of `--stop` adds
  `outcome` (`stopped`, `ended` or `left`) beside `of_itself` (REV-8.04-6).
- **Fixed**: in the rebuilt workbench, a tab whose project another tab replaced no longer resets,
  imports, exports, opens an item or sets a project's setting in the new project; it says "This tab
  shows another project. Reload it." in a notice with *Reload* (§5.3.5's NOTE; REV-8.04-7).

User-facing documentation across the repository and documentation site has been rewritten in clearer, more natural prose.

- **Changed** (documentation): rewrote `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `docs/index.md`, `docs/getting-started.md`, the documentation section index and project info pages (`docs/project/{index,contributing,citing,licence}.md`), all 17 user guide pages under `docs/guide/`, `docs/reference/corrections.md`, and all worked example and notebook READMEs to replace dense internal specification phrasing with clear, natural scientific-software prose while preserving all tested command blocks and technical accuracy.
- **Changed** (documentation): added workbench screenshots to `README.md`, updated the release roadmap to reflect `v0.8.0` and `v0.9`, and updated pre-release wheel install URLs to point to the published `v0.8.0` GitHub Release.
- **Added** (documentation): added code-generated multiscale SVG logo marks and matched light/dark README banners in both static and loopable field-velocity animated variants (`docs/scripts/brand.py`, `docs/assets/*.svg`), wired into `README.md`, `mkdocs.yml` (header logo and adaptive favicon), `just docs`, and CI.
- **Added** (tooling): added path-scoped documentation style rules (`.claude/rules/user-docs.md`, referenced from `CLAUDE.md` and `np-reviewer.md`), an audit skill (`.claude/skills/np-docs-audit/`), and an automated user-docs style linter (`.claude/scripts/user_docs_lint.py`) wired into `uv run just docs` and CI.

Commits are scanned for secrets.

- **Added**: for contributors, [Betterleaks](https://github.com/betterleaks/betterleaks) looks for tokens and keys in
  every commit, in CI and, once `git config core.hooksPath .githooks` is set, before git makes the commit;
  [`SECURITY.md`](SECURITY.md) says what to do if a secret leaks.

- **Fixed**: a mesh made with Gmsh leaves the program's `PATH` and `PYTHONPATH` as they were. Gmsh added Python's folder to
  both, and on Windows cut each to 259 characters first, so that a program started later might not be found.

The stall of the nightly run on Windows is fixed at its likely cause.

- **Fixed**: a workbench started with a pipe as its input, as a desktop wrapper starts it, keeps that input to itself.
  Each solve, build and console it started held the same pipe, and on Windows such a process most likely never began.

A case that names a species its correction file does not hold is refused with a message.

- **Fixed**: `nanopnp run`, `nanopnp validate case` and the Python API refuse such a case before any mesh or solve,
  naming the species, the file, the species it has and each case key that names it, with exit code 3. The command ended
  with an unexpected `KeyError` and exit code 1.
- **Fixed**: `Electrolyte.from_parameter_file` raises `UnknownNameError` for such a species, where it raised `KeyError`.

Each stage states its own record in the run's manifest, and a stage of one's own can be recorded there.

- **Added**: `manifest_group` on `Registrar.stage` and `Session.register_stage`. A stage of one's
  own registered with it has its artefact's summary filed in that manifest group under `stages` and
  its name (§5.3.3, §5.5). A manifest without such a stage is unchanged.
- **Changed** (internal): each stage of the pipeline states the fields it records in the manifest,
  through the optional member `RecordsManifest.manifest_record`, in place of the run's tables of
  summary keys; `io.manifest.build` takes them as one `records` argument in place of seventeen
  keyword arguments. The manifests a run writes are otherwise unchanged.

Mesh and geometry files that gave a wrong result or ended the program without a message are refused
([the review](records/code_reviews/pr973.md), CR-34, CR-35, CR-37, CR-38 and CR-58; RUL-p974-1).

- **Changed**: a mesh given through `inputs.mesh` is refused if a cell is in more than one physical group. The fluid was
  counted once for each group, which doubled the current. A Netgen mesh that repeats a cell is refused too.
- **Changed**: such a mesh is refused if an edge around the fluid is in no physical group. That piece of the boundary had
  no condition. The message says where the first one is; put the curve in a group to go on.
- **Changed**: `nanopnp mesh` refuses a geometry file whose lengths are not finite and positive, or whose pore is as wide
  as its reservoir. It wrote a mesh without a membrane, or crashed.
- **Fixed**: a file that is no Gmsh mesh, or a mesh that was cut short, is refused with a message, where it ended the
  program or the Python session.

Two points that the reviews of the second codebase review's fixes left open (RUL-p979-1, RUL-p979-2; REV-p974-1, REV-p976-1).

- **Changed**: a supplied mesh is refused if an edge around its fluid is in a group mapped to `interface` or
  `membrane_outer`. No boundary condition is set on these names, so the solver left the edge open without a message. Give
  these edges a group of their own and map it to the surface they lie on, such as `wall`.
- **Changed**: a run that finished on such a mesh, or on one with an unnamed edge around its fluid, still opens, with a
  warning that names the edges.
- **Changed**: `nanopnp validate case-hash` gives other hashes for a case that builds its mesh from an outline or a structure.
  The hash now covers its membrane, its reservoir and what the outline or structure file holds. A reference set made for one
  membrane was accepted for another. The hashes of cases that supply a mesh do not change.

A project's files keep the same bytes on Windows when a value is set and set back (FR-25).

- **Fixed**: on Windows, the first change of a model or study wrote its file with Windows line ends. Setting the value back
  then left other bytes than before, so a sweep over that model could be planned into a second folder, and *Runs* could list
  it twice. The items and sweep files that an exported project rewrites are written the same way as on Linux and macOS too,
  and so is an outline that Meso saves.
  A file saved on Windows by an earlier version keeps its line ends until it is next saved, and that save can still move its
  sweep once.

Text shown on Windows no longer holds the project folder's full path.

- **Fixed**: on Windows the workbench names a project's files from the project's folder, as it does on Linux and
  macOS. Its refusals, its list of problems (also `Project.problems()`), and its Manifest, Differences and Case tables
  showed the full path.

The workbench's answers follow what they depend on, and exported figures show what the workbench draws
([the review](records/code_reviews/pr973.md), CR-36, CR-44 to CR-50, CR-52, CR-53, CR-55, CR-62 and CR-64 to CR-67).

- **Fixed**: *Prepare structure* starts afresh for each structure file. It kept the tilt, the azimuth, the *cis* end and the
  registration residues of the file before, and saved the new structure turned by them.
- **Fixed**: an exported map of two runs draws their arrows to one scale. Two flows that differ by a factor of 100 looked equal.
  The longest arrow of any exported map is now a twentieth of its panel's width.
- **Fixed**: a cut placed on the left half of a mirrored map is read at its distance from the axis. Its plot was empty.
- **Fixed**: a sweep with a record that does not read is named in the plot, its figure and the log, where it was left out
  without a word.
- **Fixed**: "The outline meets every check." goes when the model changes.
- **Fixed**: editing a sweep keeps its `workers:`, its name and every figure of its values, and never replaces a sweep file
  that does not read or that varies another case. A model's name in a *Stepped list* is written as its file.
- **Fixed**: a sweep whose `name:` is not its study's is listed with that study's results. It was in no list of the workbench.
- **Fixed**: a study run twice unchanged lists its newest run with its result, and a waiting build that is cancelled in the
  queue is shown as cancelled.
- **Fixed**: a charge edit's residue is picked in the chain that was clicked; `nan` and `inf` are refused in Molecular's
  boxes; the colour *changed* follows a second charge edit; and a map's range goes when its quantity changes.
- **Changed**: the figure of a sweep over anything but the bias is titled *current*, not *I-V curve*. Naming the runs of a
  plot reads each run's record once.

## [0.8.0]

WP7.17: the close of Phase 7 (BC8; RUL-P7.1-5, RUL-P7.1-7; RUL-7.17-1 to RUL-7.17-5; REV-7.12-1, REV-7.18-3). The
[plan](records/plans/phase-7/wp7.17-the-close.md) records the work, and the
[Phase 7 plan](records/plans/phase-7/phase-7-library-foundations.md)'s *End-of-phase report* its numbers.

- **Added** (validation): `python -m nanopnp.validation.paper`, which writes the comparison's cases and sweeps of
  ClyA-AS, reads the paper's COMSOL table and the measured currents in SI and the program's sign, and writes the
  record `docs/project/paper-comparison.json`, its figure and its tables. ClyA-AS with its 50 charge frames at
  −72 e converges at 27 points of 0.05, 0.5 and 3 M by nine biases: the current and conductance within 1.2 % of the
  paper's, the transport number within 0.0019, the water flow within 1.1 %, the rectification within 1.5 %, and the
  current moves 0.003 % across three meshes, its error bar 0.009 %, verdict `no-order`. The comparison is recorded
  in bands and gates nothing.
- **Changed** (validation): a manufactured solution with a varying property takes its domain, `radius_nm` and
  `length_nm`, and its sources refuse a correction's fit outside its range or off its branch on that domain
  (VER-99's NOTE; REV-7.12-1).
- **Changed** (specification): VER-93 (c) no longer names the schema's two refusals of a field's name; VER-47's test
  stays the guard of the case file's provenance (REV-7.18-3).
- **Changed** (records): REV-7.09-1 and REV-7.15-1 to REV-7.15-3 are accepted for Phase 12 and REV-7.16-1 deferred
  to the next package that touches stage 3 (RUL-7.17-4). Two items are open for the author: the program's own ClyA
  outline refused at one histidine's registration (REV-7.17-1), and two costs over the speed-up's limit on 24 cores
  (REV-7.17-2).

The rule that a setting added later keys nothing while unset is written once.

- **Changed** (internal): a case setting added after stored keys were fixed is marked keyed-when-set
  on its schema field, and `nanopnp.io.keying` leaves it out of the case hash and the solve key while
  it holds its default, in place of the per-setting deletions of the case artefact, the model options
  and the solve provenance (§5.3.2). No stored key moves.

## [0.8.0-alpha.18]

WP8.01: the kit's trial (QR-16; BC13; REV-284, REV-287; RUL-P8.1-3 to RUL-P8.1-6; RUL-P8.2-9 to RUL-P8.2-13;
RUL-8.01-1, RUL-8.01-2). The [plan](records/plans/phase-8/wp8.01-the-kits-trial.md) records the work, and
[the report](records/design/trial/report.md) the seventeen marks.

- **Added** (development): the kit's measures under `.claude/scripts/gui/`: `kit.sh` and `kit.cjs`, which measure
  the seventeen pass marks on a served build and shoot K1's states (`--shots`), `frames.cjs`, and `colab.sh` with
  `colab_t4.py`, which run the frame measure on a Colab T4 under a stored login. Nothing a user runs changes.
- **Added** (documentation): the trial's report, its criteria's walk and [the plugin
  interface](records/design/trial/plugin-interface.md) as built, under `docs/design/trial/`, with the renders of
  K1's states.

## [0.8.0-alpha.17]

WP7.16: the speed-up (QR-07; NUM-21; RUL-7.16-1 to RUL-7.16-5; REV-60, REV-156, REV-171, REV-281, REV-282). The
[plan](records/plans/phase-7/wp7.16-the-speed-up.md) records the work.

- **Changed** (numerics): a solve builds its equations on every core unless `--threads`, a sweep's worker or the
  workbench pins a count, and holds the linear algebra under the direct solver to one thread meanwhile. The direct
  solver keeps its factorisation between the Newton steps of a rung and refreshes its values. Session 03's tube of
  16,562 cells solves in 150.9 s where it took 240.4 s; the quick-start example's solve in about 1.7 s where it took
  3.2 s. No stored key or pinned number moved.
- **Changed** (specification): QR-07 promises the whole solve of a million unknowns within 2,000 s and 9.6 GiB on the
  development container, four cores, measured at 1,570 s and 8.7 GiB and measured again at each phase's close.
  NUM-21's NOTE and ADR-001 give PARDISO's measure on the same solve: 0.54 times UMFPACK's time at 1.26 times its
  peak, the quantities equal to 3 × 10⁻¹³. It stays an option a user registers.
- **Changed** (dependencies): threadpoolctl 3.8.0 (BSD-3, pure Python) is a runtime dependency.
- **Changed** (density): the union density deposits its slabs on every core, on no more threads than the map's own
  size pays for at about 120 MiB a slab, and gathers fewer factors per term, the map bit-identical. 2WCD's map, 92 MiB,
  is deposited on one thread: 8.2 to 9.3 s at a peak of 212 MiB, where four threads took 4.3 to 4.8 s and 538 MiB
  (15.7 s before this package, 5.7 s on four threads in `docs/project/speed-up.json`).
- **Added** (validation): `python -m nanopnp.validation.speedup`, the timed harness with its registered limits, and its
  record `docs/project/speed-up.json`. Reducing 2WCD's map to (r, z) is over its limit and carried as REV-7.16-1.

The *Modularity measurements* page draws its import relation.

- **Added** (documentation): the *Modularity measurements* page of the site draws the subpackage import
  relation as an interactive figure, generated with the page from `import_edges()`: an arc diagram in
  `LAYER_ORDER`, each edge red where it points up the order; a matrix of the same relation; and the selected
  layer's imports and importers, each with its first statement. The import kinds drawn are chosen on the
  page. The site loads one script and one stylesheet for it.

## [0.8.0-alpha.16]

WP7.15: the continuation trial (NUM-18; FR-17; VER-62; RUL-7.15-1, RUL-7.15-2; REV-283). The
[plan](records/plans/phase-7/wp7.15-the-continuation-trial.md) records the work.

- **Changed** (specification): NUM-18's ladder stands. The path that sweeps the salt in the classical model and
  switches the corrections on at the target salt was tried at FR-17's four corners and is refused at a strongly
  charged tube's 5 M corners, past the packing limit; NUM-18's NOTE on the trial states it. No result, stored key or
  pinned number moved.
- **Added** (library): `nanopnp.validation.stability.fold(..., bound=...)` and `merge_number_stability.py --bound`
  refuse an update whose drift from a pin exceeds the bound, naming the walk and the quantity.

## [0.8.0-alpha.15]

WP7.14: the refusals reworded (FR-35; QR-12; VER-88; RUL-7.14-1 to RUL-7.14-3; REV-254). The
[plan](records/plans/phase-7/wp7.14-the-refusals-reworded.md) records the work.

- **Changed** (messages): every refusal and warning of the library and its tools, the command line's own refusals,
  its help text and the exit codes' meanings are now whole sentences, each with a capital and a full stop. A
  requirement's code stands only in brackets at the end of its sentence. A script that reads a message's words or
  the help text must read the exit status and the error's class instead: neither moved, and no case path, field or
  stored text moved.
- **Changed** (messages): each meaning of `nanopnp.core.errors.EXIT_MEANINGS` is a sentence, for example `The schema
  or the validation refused the case. A retry fails in the same way.`
- **Changed** (messages): an extension written for another interface is refused with `The extension is written for
  extension interface <n>, and this nanopnp provides <m>.`

- **Changed** (messages): gate texts now start with a capital: `Orientation gate:`, `Azimuthal spacing gate:`,
  `Rotation-angle gate:`, `Axis z displacement gate:`, `Channel coverage gate:`, `Channel convergence gate:`,
  `Density gate:`, `Stage 4 contour gate,` and `Stage 5 junction gate,`.
- **Changed** (messages): `ChargeFieldError`'s message is now `Charge gate[ at <location>]: <gate>. <quantity>`. The
  words of its `gate` field stay, and its `quantity` texts are now sentences.
- **Changed** (messages): `GeometryToleranceError`'s message is now `Geometry comparison, <leg> leg: … (VAL-05).`
- **Changed** (messages): the PHY-13 clamp warning now reads `… for N sample(s). The peak concentration … The worst
  is at (r, z).`
- **Changed** (messages): `GateViolationError`'s text now reads `The <gate> gate fails: …` and `MeshQualityError`'s
  `The mesh quality gate '<gate>' fails: …`. Each detail follows as a sentence, where it came after `; ` before.
- **Changed** (messages): the stage 4, 5 and 6 gates (`ContourGateError`, `RegionGateError`, `WallSizeGateError`)
  now give the measured value and its place in one sentence and the limit in the next: `Stage 6 wall-size gate,
  <criterion>: <measured>, <where>. The gate asks for <threshold>. …`. Their `measured`, `threshold` and `where`
  fields are reworded to fit, and no class, field name or exit code moved.
- **Changed** (command): the line for an exit-1 error now reads `nanopnp <command>: The error <Class> is unexpected.
  Run the command again with --traceback.` Every `help=` and `description=` text of `nanopnp` is a whole sentence.
- **Added** (library): `nanopnp.post.fields.VectorFieldError`, a subclass of `UnknownNameError`. It is raised when a
  vector field is named without its component.

## [0.8.0-alpha.14]

WP7.13: the mesh-error estimate (FR-46; NUM-32; VER-100; RUL-7.13-1, RUL-7.13-2; REV-286). The
[plan](records/plans/phase-7/wp7.13-the-mesh-error-estimate.md) records the work.

- **Added** (command): `nanopnp mesh-error <case>` and `Session.mesh_error(case, meshes=4, ratio=1.5)` solve a case on
  its own mesh and on three finer ones and print each reported number with the order at which it converges, an
  error bar and a verdict. The value reported stays the case mesh's. It costs eight to twelve runs of the case.
- **Added** (output): `mesh_error`, a sweep's own output as `reversal_crossing` is: a sweep over
  `numerics.mesh.size_scale` with three values or more writes each quantity's estimate on each ladder into its
  dataset's `mesh_error`, with `mesh_error_notes`. A single run asking for it, or a sweep with no ladder, is refused.
  A sweep member that asks for it records its mesh's element count.
- **Added** (verification): VER-100 proves the bar against the true error on VER-14's flow rate, VER-18's
  manufactured solution, VER-17's pore and a new exact current, a Gouy–Chapman layer between coaxial electrodes
  that converges at fourth order. The ledger records its orders and its errors over the bar.
- **Fixed** (numerics): REV-286. Netgen meshes a wall layer at a fifth of the Debye length, at 1 M and at 5 M, with
  every gate passing; the trial is in the knowledge base. No stored key or result moves.

## [0.8.0-alpha.13]

WP7.12: the verification ledger (FR-45; PHY-10; PHY-23; NUM-04; VER-18; VER-98; VER-99; RUL-7.12-1 to RUL-7.12-3;
REV-6.17-2). The [plan](records/plans/phase-7/wp7.12-the-verification-ledger.md) records the work.

- **Added** (documentation): the reference page *Terms, their cases and the verification ledger* lists each
  registered model's terms with their clause and case, each shipped correction's fitted properties and each steric
  form with theirs, and each case with its test, what it measures, the error or order measured and the limit it
  must stay within, with the commit and the platform it was recorded on. A term or correction with no case reads
  *unverified*.
- **Added** (verification): `tests/data/ledger.json` holds each measuring test's error or order and its limit. On
  Linux each such test compares its value with the stored one within a tenth, and a measurement the file lacks
  fails everywhere; `uv run just ledger` records the file again, and is refused under CI.
- **Added** (verification): VER-98 proves PHY-23's dielectric decrement and dielectric-gradient force on a
  manufactured solution with the permittivity's fit varying. The potential and the flow converge at third order,
  the concentrations at second, as the decrement's drift takes the potential's second derivatives (PHY-23's
  NOTE). VER-99 proves the five corrections of `willems2020_nacl` and the wall distance in a solve, at third
  order.
- **Changed** (provenance): `Variable density` states VER-18, the dielectric terms VER-98, and `Corrections` VER-99
  in `epnp-ns` and `pnp`. No shipped term reads `unverified` in a run's manifest. No stored key or result moves.

## [0.8.0-alpha.12]

WP7.11: the tolerances argued and the exports (FR-28; IF-07; NUM-08; NUM-16; VER-03; VER-96; VER-97; RUL-7.11-1 to
RUL-7.11-4). The [plan](records/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md) records the work.

- **Added** (commands): `nanopnp export RUN [--out DIR] [--store S]` and `RunData.export()` write a finished run's
  fields, restored from the store, and the run folder's `case.yaml`, byte for byte, by default into `RUN/export`.
  A store that holds no solve is refused, naming the store and the stages the run's record reached.
- **Added** (outputs): each run measures each species' current into the pore's wall, `2π ∫ |j_i · n| r ds`, zero
  in the model, and records it as `wall_current_A` in the fields file and the export. `nanopnp export` and
  `RunData.wall_current_shares()` give it over the species' recorded current: 9.5% for sodium on example 02 at
  the shipped wall size. It gates nothing and moves no reported number. A transport run's fields file written
  before is written again.
- **Added** (exports): `nanopnp stage region CASE --export x.yaml` copies the stored region record, and
  `nanopnp stage charge CASE --export x --field solid_fraction` writes stage 7's solid fraction χ as a field
  document with its `.npz`, or as `.dx`, `.mrc` or `.ccp4`.
- **Changed** (exports): the export schema is `nanopnp/export/v0.8`. An export holds each species' current
  density `j_<species>_A_m2`, and states each field's element order and whether it was solved as `ln c` in its
  attribute `fields`. A run solved with third-order elements writes `<stem>.vtu`, VTK's cubic triangles with ten
  nodes a cell, and its attributes in `<stem>.json`, so its fields are held exactly. A stored report that
  exports is written again.
- **Changed** (specification): NUM-08 names its tolerance, 10⁻¹² relative, and NUM-16's residual floor and
  increment cap are argued with measured numbers. VER-03's tests hold each published value to half a unit of its
  last digit, and its row gains `ε_r(5.3 M) = 42.67`.
- **Changed** (measurement; REV-182): the polar hydrogens, whose kernels are narrower than the density grid's
  spacing, move the protonated 2WCD profile by 0.011 nm more than the hydrogen-free one between grids of 0.05 and
  0.025 nm, within the contour's 0.02 nm simplification tolerance; the protonated default stands.
- **Changed** (documentation): the guides cover the run's export, the current into the wall and how VTK and
  ParaView read an exported field between its nodes. ParaView 5.13.3, headless, read the exports of examples 01
  and 02 as solved, within 1.1e-7 of each field's largest value; the desktop window was not tried (REV-285).

## [0.8.0-alpha.11]

WP7.10: unequal reservoirs (FR-48; PHY-09; NUM-18; NUM-26; NUM-27; VER-95; RUL-7.10-1 to RUL-7.10-3). The
[plan](records/plans/phase-7/wp7.10-unequal-reservoirs.md) records the work.

- **Added** (schema): `electrolyte.trans_concentration_M`, none by default, gives the trans reservoir its own bulk
  concentration; `concentration_M` stays cis's. Set, it is a deviation in the manifest and enters the case hash;
  unset, it moves no hash and no stored key. The bias is then applied between Ag/AgCl electrodes, so the
  solutions differ by the cis-referenced bias plus `V_T ln(c_trans/c_cis)`. It is refused where it is not positive
  and finite, equals `concentration_M`, sits beside `pb`, `pb-linear` or `poisson`, or sits beside an electrolyte
  with no species `Cl-`. The continuation ladder carries both reservoirs.
- **Added** (outputs): `reversal_potential` searches the bias at which no current flows from a run's converged
  state, in three to ten further solves near it and at most 20, steps capped at 25 mV, and records `reversal_potential_V`, `electrode_offset_V` and
  `reversal_search`. `reversal_crossing` reads it from a sweep's members into the dataset's `reversal`. Each needs
  differing reservoirs. `slope_conductance` records the slope of current against bias, `slope_conductance_S` and
  `slope_step_V`, on any run that solves transport. VER-95 checks the first against Planck's closed form for an
  uncharged pore.
- **Changed** (outputs): where the reservoirs differ, `conductance_S` is `null`, the transport number is reported at
  zero bias and is `null` where the total is at most 10⁻³ of the summed species currents, as near the reversal
  potential, and NUM-26's route check is relative to the larger of the total and the largest species current.
  Equal reservoirs keep today's quantities.
- **Changed** (figures): where the reservoirs differ, a concentration drawn relative to its bulk reads each reservoir
  against its own, trans's below the membrane's mid-plane; the fields record `trans_bulk_mol_m3` beside
  `bulk_mol_m3`.
- **Changed** (sweeps): a sweep asking for `rectification` whose case asks for no `current` is refused at plan time,
  naming `outputs`, as one asking for `reversal_crossing` is; before, every member ran and each pair got a note.

## [0.8.0-alpha.10]

WP7.09: the model's open terms (PHY-07; PHY-20; PHY-23; NUM-04; NUM-28; VER-18; VER-22; VER-62; VER-80;
RUL-7.09-1 to RUL-7.09-3; REV-223; REV-224; REV-230; REV-255; REV-257). The
[plan](records/plans/phase-7/wp7.09-the-models-open-terms.md) records the work.

- **Added** (schema): `physics.density_continuity`, off by default, adds PHY-07's `u·∇ϱ` to the flow's continuity
  row, so that it reads `∇·(ϱu) = 0`. It requires `physics.flow` and `physics.variable_density`, is a deviation in
  the manifest when on, and while off moves no case hash and no model option. Measured on the five frozen ClyA
  cases and example 02's charged pore, it moves no compared quantity by 10⁻³: the largest change is the flow
  rate's, 2.25 × 10⁻⁴ (NUM-04's NOTE). VER-18 gains a manufactured solution with a varying density and the term
  on, and VER-80 the walk `guard-density-continuity`.
- **Fixed** (NUM-28): the force on an analyte subtracts the work of the pore's fixed charge in the electrolyte,
  `−ρ_pore ∇φ`, beside the body force's and the dielectric force's. VER-22 gains a case with a charge in the fluid.
- **Fixed** (PHY-20, PHY-23): the solid permittivity of the dielectric blend is continuous in the electrolyte, each
  vertex holding the nearest solid's value, and `∇ε_r` carries `χ ∇ε_p`. The solve's algorithm revision moves to
  2; VER-62's `2wcd-shell` is re-pinned, its largest move 1.25 × 10⁻⁴.
- **Fixed** (workbench): Equations writes a property whose correction is none as `X⁰`, leaves out a term it
  empties and lists it as adding nothing, writes PHY-21's record where no corrected property is read, so
  `epnp-ns` with all five none reads as `pnp-ns`, and writes the ionic strength `I` under that driver.
  `physics.terms.Written` gains `declared`.
- **Fixed** (data): the comments of `willems2020_nacl.yaml` count six transcription traps, cite the thesis's
  eq. 5.23, place the `0.62e1` notation in the COMSOL report and give the wall offset's rationale as the
  knowledge base does. The file's bytes key stage 8, so every stored solve's key moves.

## [0.8.0-alpha.9]

WP7.08: the entry points (FR-09; FR-25; FR-27; QR-08; QR-14; VER-94; RUL-7.08-1 to RUL-7.08-4; REV-6.17-1;
REV-6.17-3). The [plan](records/plans/phase-7/wp7.08-the-entry-points.md) records the work.

- **Added** (extension interface): four doors on `nanopnp.Registrar`. `pore_shape(name, outline, *, parameters)`
  registers a pore shape by its wall, around which the library draws and names the region;
  `pore_drawing(name, draw, *, parameters)` one by its whole region, whose edge names the library checks against
  the faces each bounds; `charge_form(name, builder, *, charge_parameter=None)` an analytic fixed-charge form; and
  `stage(function, *, name=None)` a stage every walk of every session takes after the pipeline's own and before a
  session's own. No door changed, so `Registrar.API_VERSION` stays 0. A run's manifest names each under
  `inputs.extensions`; a shape and a form key the solve, and a stage only its own artefact.
- **Changed** (schema): `geometry.pore.shape` names a registered shape, and the shape's numbers are keys of
  `geometry.pore` beside it, a cylinder's `radius_nm` as before. A key the shape does not read, or one it reads that
  is missing, is refused when the case is resolved, naming `geometry.pore.<key>`, no longer when it is read. A
  cylinder's case hash and region key are unchanged.
- **Changed** (schema): `inputs.charge` takes a `form`, a registered analytic form with its parameters, grid and
  `q_net_e`, in place of a `path`; each of its leaves keys stage 7. A case without one keeps its hash.
- **Changed** (inputs): a field document that names a form an installed package registered is refused, naming
  `inputs.charge.form`; the case names such a form.
- **Changed** (reproduction): `nanopnp reproduce` compares each extension the manifest records with the one loaded.
  Another version or digest is listed with the environment's differences and refused under
  `--strict-environment`; the hashes of the stages whose keys hold the record, and of those that read them, are
  then not compared, and `Reproduction.unchecked` names them. A registration that is not installed is refused, naming its package and
  version. `api.reproduce.check_extensions` is new.
- **Added** (VER-94): a Tier 2 test that a second fixture package, found by a fresh process, runs a cone through
  each pore door within 2 % of the cone's closed form, conserves a Gaussian ring written as a case's charge form,
  walks a stage that stores the reciprocal conductance and is read stored by a second run, and is reported by a
  reproduction at another version and refused by one without it.

## [0.8.0-alpha.8]

WP7.07: the library's shape (QR-14; FR-25; FR-27; VER-61; VER-64; VER-66; VER-93; MOD-08; RUL-7.07-1 to
RUL-7.07-4). The [plan](records/plans/phase-7/wp7.07-the-librarys-shape.md) records the work. No number, run record
or screen changes.

- **Changed** (RUL-7.07-1): `Project` keeps `create`, `open`, `root`, `name`, `items`, `path`, `session`,
  `import_case`, `export`, `problems`, `changes` and `reset`; the rest of its operations moved to six parts it
  reaches as attributes, and the old calls go with no alias. `nanopnp` exports the parts' classes,
  `ProjectModels`, `ProjectStudies`, `ProjectRuns`, `ProjectInputs`, `ProjectStorage` and `ProjectWindow`.
  Old call to new:
  - `models`: `new_model` → `models.new`, `derive_model` → `models.derive`; `set_value`, `set_exposed`,
    `save_variant`, `build_case`, `charge_case`, `physics_case`, `molecular_for`, `choose_physics` and
    `set_built_with` keep their names under `models`.
  - `studies`: `study` → `studies.case`, `new_study` → `studies.new`, `set_study_value` → `studies.set_value`,
    `study_values` → `studies.values`; `set_variable` → `studies.set_variable`.
  - `runs`: `runs` → `runs.of`, `run_state` → `runs.state`; `sweeps`, `rebuild`, `new_comparison`, `comparison`
    and `set_comparison` keep their names under `runs`.
  - `inputs`: `add_input` → `inputs.add`, `input_path` → `inputs.path_for`; `linked` and `embed` keep their
    names under `inputs`.
  - `storage`: `kept_artefacts` → `storage.kept`, `store_usage` → `storage.usage`, `clean_store` →
    `storage.clean`.
  - `window`: `current`, `layout`, `settings`, `save_setting`, `open_item` and `save_layout` keep their names
    under `window`; `open_items`, which nothing read, goes.
- **Added** (FR-27; VER-64): `Session.inputs(case, stage)` and `nanopnp.pipeline.run.stage_inputs` hand one stage
  what a run hands it, writing no run directory. A stage reads only what it is handed and builds no upstream stage:
  the solve, charge, QoI and report stages handed less refuse with `UnknownNameError` naming the artefact.
  `MeshStage` moves from `nanopnp.mesh.ingest` to `nanopnp.mesh.stage`.
- **Changed** (QR-14; MOD-08): one registry shape, `nanopnp.core.registry.Registry`, with `register`, `names`,
  `get`, `find`, `options` and `scoped`; it names its extension door and the case paths it serves, and refuses a
  duplicate or an unknown name in one wording. The registries are `physics.registry.MODELS`,
  `materials.models.CORRECTION_MODELS`, `physics.steric.STERIC_MODELS`, `physics.stabilisation.STABILISATIONS`,
  `numerics.linear.SOLVERS`, `mesh.meshers.MESHERS`, `post.outputs.OUTPUTS`, `charge.fields.CHARGE_FORMS`,
  `materials.forms.CORRECTION_FORMS` and `core.stages.STAGES`. `pipeline.checks.REGISTRIES` lists those a case
  names, which the case check and the manifest's extensions read (FR-25).
- **Changed** (VER-93; RUL-7.07-2): a case whose `physics.names` gives a field the name of a number of the run's
  record is refused at resolution, naming the number's key and `physics.names`: the numbers every run writes, such
  as `bias` (`bias_V`) and `clamp_activations`, and those of each output in `outputs`, such as `current` where
  `outputs` selects `current`. Such a case used to solve, and every read of its run's definitions then refused.
  An output states the record keys it writes, `Output.keys`: one that extracts and states none, or states a key
  stage 11 writes for every run, is refused at registration, and stage 11 refuses a key an output writes beyond
  them, naming the output. `Registrar.output` takes `keys`; an extension registering an extracting output adds
  `keys={...}` to its call.
- **Changed** (RUL-7.07-3): `Registrar.API_VERSION` is 0, and stays 0 through every change before v1.0, each break
  listed here with its migration. An extension declares `registrar.written_for(0)`; one declaring 1 is refused.
- **Changed** (RUL-7.07-4): a stage of one's own emits an artefact of schema `nanopnp/stage/<name>/v0.8`, where it
  emitted `nanopnp/stage/<name>/v1`, so each such stage misses the store once and runs again. An entry stored at
  `v1` is kept until a clean-up removes it.
- **Removed** (code; QR-14): each registry's `registered_*` and plain `register*`: `physics.registry.register_model`
  and `registered_models`, `materials.models.register` and `registered_models`, `physics.steric.register_steric_model`,
  `registered_steric_models` and `OFF`, `physics.stabilisation.register` and `registered_stabilisations`,
  `numerics.linear.register_solver` and `registered_solvers`, `mesh.meshers.register_mesher` and
  `registered_meshers`, `post.outputs.register_output` and `registered_outputs`, `charge.fields.register_form`,
  `form_charge_parameter` and `registered_forms`, `materials.forms.FORMS` and `FORM_PARAMETERS`, and
  `core.stages.register` and `registered_stages`, which `core.stages.descriptions` replaces. `X.names()`,
  `X.get(name)` and `X.register(name, entry)` take their place.
- **Removed** (code): the names nothing read. `core.paths.PACKAGE_ROOT`, `density.radii.RADII_SCHEMA`,
  `geometry.outlines.RegionOutlines.chord_nm`, `geometry.profile.PoreProfile.require_reference`,
  `io.case_paths.field_bounds`, `io.manifest.deviations_group`, `mesh.defaults.DEFAULT_WALL_H_NM`,
  `numerics.linear.mesh_size_report`, `plot.data.default_potential_range_mV`, `post.qoi.summarise`,
  `validation.attribution.DELTA_LABELS` and `read_report`, `validation.comsol.PROBE_FIELDS`,
  `validation.costs.A16_IO`, `validation.modularity`'s `StageConformance.has_run`, `Surface.module_differs`,
  `stale_release_literals`, `requirement_releases`, `release_pairing_mismatches` and `tagged_releases`,
  `gui.charge.ChargeMap.plane_row`, and `gui.geometry.ImageModel.pixel_centre` and `pixel_of`.

## [0.8.0-alpha.7]

WP7.06: the shell's numbers into the library (QR-13; VER-44; VER-60; RUL-7.06-1, RUL-7.06-2). The
[plan](records/plans/phase-7/wp7.06-the-shells-numbers-into-the-library.md) records the work.

- **Changed** (RUL-7.06-2): a mesh-quality bar counts exactly the elements a click on it fills. The ten bars' edges
  are `k/10`, each bar closed below and open above and the last closed above; a quality of exactly 0.6 or 0.7,
  counted one bar below its fill before, now counts in its own bar. No other screen changes.
- **Added** (RUL-7.06-1): the numbers the workbench worked out in its own code, each beside the data it reads. The
  deployed coefficient, its element means, the block means, the scenes and the axis's angles have a Tier 1 test that
  imports no `gui` module; the two colour scales, the cuts and the quality bars are display rules, checked at review
  and tested by none. `nanopnp.post.deployed`: `deployed_coefficient` of a case and
  its mesh and charge artefacts, `DeployedCoefficient`, `ChargeQuantity`, and `element_means` with `ElementMeans`,
  which reads and writes `charge.elements.npz` in its layout. `charge.stage.StoredLattice.block_means` and
  `BlockMeans`, the charge map's block means and their integral. In `nanopnp.plot.data`: `map_scale`, `MapScale`
  and `MAP_PERCENTILE`, a field map's colour scale beside a charge's `colour_scale`, each keeping its rule;
  `ColourScale.reach` and `ColourScale.full`; `axial_cuts`, the samples of a cut over the z that every run shares.
  `nanopnp.mesh.quality`: `quality_histogram`, `QualityHistogram`, `in_band` and `QUALITY_BINS`.
  `nanopnp.structure.orient`: `axis_of_angles`, `angles_of_axis`, `MEMBRANE_OFF_NM` and
  `PreparationRecord.off_membrane_nm`. `nanopnp.post.scenes`: `field_scene`, `coefficient_scene`, `Scene` and
  `drawable_fields`, the data of a 3D scene of a solved field and of the deployed coefficient. No name joins
  `nanopnp`.
- **Changed** (code): `gui/render.py` keeps the render child's plumbing and imports no backend; `gui` imports no
  `nanopnp.numerics`, and the row `gui → numerics` leaves `docs/project/modularity-layering.yaml`.
- **Removed** (code): `nanopnp.gui.render.deployed_coefficient`, `DeployedCoefficient` and `ChargeQuantity`, now in
  `nanopnp.post.deployed`; `nanopnp.gui.web.analysis.MAP_PERCENTILE`, now in `nanopnp.plot.data`, and `CUT_POINTS`,
  which `plot.data.CUTLINE_POINTS` replaces; `nanopnp.gui.web.continuum_tools.BINS`, which `QUALITY_BINS` replaces;
  `nanopnp.gui.web.tools.MEMBRANE_OFF_NM`, now in `nanopnp.structure.orient`.
- **Removed** (code; REV-7.06-1): the render child's 3D scene of the deployed charge or χ, which no screen asked
  for: `nanopnp.gui.render.render_charge`, `RenderedCharge`, `CHI_RANGE`, and `ChargeRequest`'s `renderer` and
  `elements`; the render child writes no `viewer/charge.*` or `viewer/chi.*`. A `ChargeRequest` asks for each
  element's mean, which the meso suite draws; `nanopnp.post.scenes.coefficient_scene` stays.

## [0.8.0-alpha.6]

WP7.18: a field's name in the physics model (FR-32; FR-39; IF-03; VER-47; VER-71; VER-93; RUL-7.05-4; RUL-P7.2-1;
RUL-7.18-1, RUL-7.18-2). The [plan](records/plans/phase-7/wp7.18-a-fields-name-in-the-physics-model.md) records the work.

- **Changed** (schema): the case format is `nanopnp/case/v0.8` and a physics model's file
  `nanopnp/physics-model/v0.8`. A `v0.6` file of either reads as its upgrade, unchanged in every value; `v0.5` is
  refused, naming its migration. Every case's own key moves once, and the reported numbers of a stored run are
  worked out again from its stored solve on its next run; no solve is run again. A sweep plan made before this
  release is refused against its unchanged base case: re-plan it. The workbench writes a file it edits under the
  current identifier.
- **Added** (RUL-7.18-1): `physics.names`, the model's names of its solved fields, from the library's name (`phi`,
  `u`, `c_Na`, `j_Na`) to the model's, written in a physics model's file or in any case's `physics:` block. Every
  formula over the model's runs reads each field by it, a vector's components with `_r` and `_z`. A name held twice
  is refused when the file is read; a reserved name, one that `r`, `z` or a library entry holds, and one that two
  fields share are refused before anything is solved, naming `physics.names`; a Python keyword is reserved. A case
  whose fields clash under the library's own names, such as an installed model's field called `exp`, is now refused
  there too, where before only a formula over its run was. A key that is no field is listed by
  `Definitions.unused`. No stage key reads the table: a renamed case reuses every stored stage of its twin.
- **Added** (RUL-7.18-2): `RunData.names()` returns a run's table, and `RunData.definitions(names=...)` reads a run
  in another run's names, so that a formula over two runs is written in the first run's names.
- **Changed** (code): a run folder's key adds a table that is not empty, so a renamed case built in memory keeps off
  its twin's folder; a case with no table keeps its folder. `post.definitions.symbol` takes the table, and
  `post.definitions.field_names` and `post.export.field_keys` are new.
- **Changed** (code): a leaf checked alone, as a model file's values are when the workbench writes them, honours its
  field's declared constraints, such as a bound or a validator: a model file refuses such a value before it is
  written, not when a study reads it.
- **Added** (workbench): *Variable names*, a fifth Physics tool before *Exposed values*: a row per field the model
  solves, with what it is, its library name, a box for the model's name and a reset, and beside it the name a
  formula reads each field by. Maps and plot labels keep the library's names until Phase 8's rebuild (REV-7.18-1).
- **Added** (VER-93): a Tier 1 test that a renamed case and its study key every stage as their twin, that a renamed
  run reads its twin's arrays by the model's names, that each clash is refused naming `physics.names`, that the
  fields a model lists are those its fields file stores, that a `v0.6` case and physics model read as their `v0.8`
  twins, that a formula reads a second run in the first run's names, and that a renamed case built in memory keeps
  off its twin's run folder.

## [0.8.0-alpha.5]

WP7.05: the definitions (FR-32; FR-39; VER-92; §8.2.31 AG2; RUL-P7.1-1; RUL-7.05-1 to RUL-7.05-5). The
[plan](records/plans/phase-7/wp7.05-the-definitions.md) records the work.

- **Added** (RUL-7.05-1, RUL-7.05-3): a definition over a solved run, a constant with its unit or an expression in the
  grammar of a study's variables, given the unit of its result. It names a field, and a number of the run's record,
  by its stored key less its unit suffix, the characters a name cannot hold dropped (`phi`, `c_Na`, `bias`), a
  vector's components with `_r` and `_z` (`u_r`, `j_Na_z`), the point by `r` and `z` in nm, and the study's
  variables by their own names, a variable that another name hides listed in `Definitions.hidden`. It is checked
  once, from each name's unit, and evaluated on arrays at a run's located points, NaN where no value is finite:
  `nanopnp.post.definitions.check`, `for_fields`, `Definitions.evaluate`, `Definitions.at` and `DefinitionError`.
- **Added** (RUL-7.05-2): the library's list, each entry with a sentence that describes it: the Faraday constant `F`,
  the flow `speed`, the `space_charge` and each species' current density's size, `j_Na`.
- **Added** (RUL-7.05-2, RUL-7.05-5): each species' current density, `j_<species>_A_m2` in A/m², an `(n, 2)` field of
  `(r, z)` sampled with a run's fields from the flux bracket the residual assembles,
  `nanopnp.post.qoi.current_densities`. No current reads it. Near a wall it is only as accurate as the wall's
  mesh: on the charged example's 0.35 nm wall it shows a current into the wall 42% of the fluid's largest, 3% at
  0.1 nm. A run's fields file grows by about a fifth; a file that holds a species' concentration and not its
  current density reads as not written, and is written again. The unit `_A_m2` joins `core.quantities.UNITS`.
- **Added** (RUL-P7.1-1): `nanopnp.api.results.RunData` reads one run's folder: its record, its fields file, which it
  writes on request, its charge numbers, its study's variables and the definitions over them. The Analysis suite
  and the workbench's worker read a run through it. It is no name of `nanopnp`.
- **Changed** (code): `nanopnp.io.expressions` holds the parser, the order of definitions and one walk over the vetted
  tree, its arithmetic in an `ops`; `nanopnp.io.variables` resolves a case's variables on it and keeps every name
  it exported. A unit's exponent near a fraction of denominator at most 1000 is taken as that fraction, so
  `(c*a**3)**(1/3)` has the unit `mol**(1/3)` declares; no resolved number moves. `post.fields.Located.read`
  takes a vector's component.
- **Added** (VER-92): a Tier 1 test of the array walk against the exact one, point by point within 10⁻¹² and NaN exactly
  where the exact walk refuses, of the check's refusals with no field value, and, on the walked test pore, of each
  definition against the same arithmetic on the reads and of each species' sampled current density, summed over a
  cross-section, against its recorded current within 10⁻³.

## [0.8.0-alpha.4]

WP7.04: the fields; tag `v0.8.0-alpha.4` once merged (FR-30; FR-32; VER-91; §8.2.50 AZ2, AZ5; RUL-7.04-1;
REV-270). The [plan](records/plans/phase-7/wp7.04-the-fields.md) records the work.

- **Changed** (§8.2.50 AZ2): a map, a cut line, a probe, a grid and the difference of two runs read a solved field
  between its nodes by its cell's own basis, six quadratic functions or, at order 3, ten cubic, of `ln c` on the
  logarithmic branch and exponentiated after. They read the solved field itself, where they read linearly on each
  cell's four split triangles; the values between nodes move, by up to a few parts in a thousand of the field's
  size, and no value at a node, no current, conductance or stored number moves. On the default branch a
  concentration read between nodes can fall below zero where the solver's curve dips; it is shown, not clipped,
  and leaves a gap on a logarithmic scale.
- **Changed** (RUL-7.04-1): a run solved at order 3 is kept at ten nodes per cell, its corners, the thirds of each
  edge and its centroid, in Gmsh's and VTK's order, and read exactly; a node set whose fields are all of order 2 or
  less keeps six. `RunResult.fields`' cells then have ten columns. A third-order field exported by `export_fields`
  stays at the P2 nodes, exact there alone (IF-07's NOTE; REV-7.04-1).
- **Changed** (breaking; §8.2.50 AZ5): a run's fields file is `<run>/fields.npz`, under the schema
  `nanopnp/solved-fields/v0.8`, with a header in the canonical encoding naming each field's node set, order and
  branch; the library writes it, `nanopnp.pipeline.run.write_fields(directory)`. The workbench writes it there and
  removes the `viewer/fields.npz` an earlier version wrote; a file of another schema is refused, naming the file,
  and written again. Migration: none; open the run in the workbench, or call `write_fields`.
- **Changed** (code): `SolutionFields`, `read_solution_fields`, `write_solution_fields` and `FIELDS_FILE_SCHEMA` move
  to `nanopnp.post.fields`, and `nanopnp.post.export` still exports them; `SolutionFields` gains `info`, each
  field's `FieldInfo(order, logarithmic)`, checked when it is built, and `locate(r_nm, z_nm)`, which returns a
  `Located` that reads any quantity at the points with one search. `FIELDS_FILENAME` moves from `nanopnp.gui.render`
  to `nanopnp.post.fields`, and `RenderedFields` keeps only `path`. `locate_points` moves from
  `nanopnp.charge.deposit` to `nanopnp.mesh.locate`. `P2Nodes` is renamed `CellNodes`, and `p3_nodes` stands beside
  `p2_nodes`. `FieldSplit` gains `corners` and `corner_nm`, and loses `cell_nm`, which nothing read. A field held by
  both node sets is refused.
- **Added** (VER-91): a Tier 1 test reads back a quadratic in each field and, at order 3, a cubic, on both branches,
  between nodes, at the nodes, through `locate` and through the file, within 10⁻¹² of the field's size; a Tier 2
  test holds example 01's read to the solver's own evaluation within 10⁻¹⁰.

## [0.8.0-alpha.3]

WP7.03: the run record and the quantity catalogue; tag `v0.8.0-alpha.3` once merged (FR-25; IF-02; VER-89;
VER-90; §8.2.50 AZ5; RUL-7.03-1). The
[plan](records/plans/phase-7/wp7.03-the-run-record-and-the-quantity-catalogue.md) records the work.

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

## [0.8.0-alpha.2]

WP7.02: the error base; tag `v0.8.0-alpha.2` once merged (IF-02; VER-32; VER-70; VER-88; §8.2.50 AZ3;
RUL-7.02-1, RUL-7.02-2). The [plan](records/plans/phase-7/wp7.02-the-error-base.md) records the work.

- **Added** (§8.2.50 AZ3): `nanopnp.NanopnpError`, the base of every refusal. It carries, beside its message, the
  case fields the refusal is about (`case_paths`, the one to correct first) and the file it read (`file`), and
  keeps them through pickling. `nanopnp.core.errors` holds the general classes `InvalidValueError`,
  `UnknownNameError`, `MissingFileError` and `ComputedValueError`, and `Refusal` and `refusal_of`, the fields where
  no exception goes.
- **Changed** (breaking; RUL-7.02-2): no class of nanopnp descends from a built-in class. The 71 classes leave their
  second parent: 40 `ValueError`, 24 `RuntimeError` (`Cancelled` among them), 3 `KeyError` (`UnknownCasePathError`,
  `UnknownStageError`, `UnknownSwitchPathError`), and `MissingExtraError` its `ImportError`, `NotBuilt` its
  `LookupError`, `UnsupportedCaseSection` its `NotImplementedError` and `Val06Error` its `AssertionError`. A script
  written for `v0.7` that catches a refusal by Python's class catches `NanopnpError` or the named class instead.
- **Changed** (exit status, IF-02; RUL-7.02-1): a refusal raised as a built-in class is raised as an own one, by one
  rule: a value the case, a file, a command or a caller gave is an `InvalidValueError` (241 raises), a name that
  names nothing an `UnknownNameError` (50), both exiting `3`; a value the program computed is a
  `ComputedValueError` (39), exiting `4`, which VER-70's NaN check now reads. Each exited `1`, as unexpected. A
  missing file is a `MissingFileError` (29), exiting `3` as before. `SelectionError` exits `3` again and
  `EditError` `3`, both `1` before; a missing Matplotlib in the workbench is a `MissingExtraError`, `3`. The
  converted `KeyError`'s message loses its quotes, and a message that names the error's class names the new one
  (`InvalidValueError: written for extension interface 2`); no other words change.
- **Changed** (the workbench, §8.2.50 AZ3): a refusal's card finds the field to correct from the error's
  `case_paths`, never from its sentence, and a build's refusal crosses to the workbench as a `Refusal`.
- **Removed** (VER-32): `nanopnp.core.errors.EXIT_CODES` and `EXCLUDED`. Each class declares its `exit_code`, and
  one that exits `1` states why; `classify` reads the class, then `FOREIGN_EXIT_CODES` for Pydantic's
  `ValidationError`, `FileNotFoundError` and `KeyboardInterrupt`. The generated exit-code reference lists the
  classes by code.
- **Changed** (code): `LogFormatError`, `read_item`, `read_items` and `parse_log` move from
  `nanopnp.validation.findings` to `nanopnp.validation.logs`, and `gate_classes` from `nanopnp.validation.modularity`
  to `nanopnp.validation.errors`. VER-88, a Tier 1 guard, holds every class on the base with an exit code and every
  `raise` on such a class, a listed reason, or a validator's `ValueError`. `Registrar.API_VERSION` stays `1`: no
  door, record or argument of the extension interface changes.

## [0.8.0-alpha.1]

WP7.01: Python 3.12, the CI pipeline and the dependencies; tag `v0.8.0-alpha.1` once merged (QR-09; VER-62;
VER-80; §8.2.53 BC22; RUL-P7.1-9; RUL-7.01-1 to RUL-7.01-4). The
[plan](records/plans/phase-7/wp7.01-python-312-ci-and-dependencies.md) records the work.

- **Removed** (QR-09; §8.2.53 BC22): Python 3.11. nanopnp needs Python 3.12 to 3.14; a user on 3.11 stays on
  `v0.7.0`, or moves to Python 3.12.
- **Changed** (code): the generic functions and classes take Python 3.12's type-parameter syntax (PEP 695); a type
  alias stays a `TypeAlias`, which `get_args` and Pydantic read at run time.
- **Changed** (CI, §7.6): the release matrix runs Python 3.12 to 3.14 on the three platforms, nine legs; the
  nightly legs of Python 3.12 and 3.13, six, run the installation's self-test after Tier 1; `ci.yml` is read-only
  by default; each action moves to its newest release (`actions/checkout@v7`, `astral-sh/setup-uv@v10.4.0`,
  `awalsh128/cache-apt-pkgs-action@v2.0.0`).
- **Changed** (packaging, §2.6; RUL-7.01-2): every lower bound in `pyproject.toml`, the extras and groups
  among them, is the version the package was tested on: NGSolve and Netgen 6.2.2608, NumPy 2.5.5, SciPy 1.18.1,
  Pydantic 2.14.4, Pint 0.26.2, MDAnalysis 2.11.0, Shapely 2.2.0 and NiceGUI 4.1.0 among them. An install into an
  environment that holds an older release upgrades it.
- **Changed** (dependencies; RUL-P7.1-9; RUL-7.01-1): every dependency at its newest release, a commit each, none held;
  a stored number an update moved is recorded again within 10⁻³ of its pin (VER-62):

| Package | From | To | Taken or held | Why |
|---|---|---|---|---|
| NGSolve, Netgen | 6.2.2606 | 6.2.2608 | Taken | Every walk's mesh moves, the largest drift 1.2 × 10⁻⁴ (2WCD charged), within 10⁻³; the guard of the nearest solid's permittivity reads the vertices, not the dropped `np` field |
| NumPy | 2.5.2 | 2.5.5 | Taken | No walk moves beyond round-off |
| SciPy | 1.18.0 | 1.18.1 | Taken | No walk moves beyond round-off |
| MDAnalysis | 2.10.0 | 2.11.0 | Taken | It now reads mmCIF through gemmi; nanopnp still reads mmCIF with gemmi itself |
| Shapely | 2.1.2 | 2.2.0 | Taken | No walk moves beyond round-off |
| Pint | 0.25.3 | 0.26.2 | Taken | Its bound `<0.26` held it only for Python 3.11 |
| Pydantic, PyYAML | 2.13.4, 6.0.3 | 2.14.4, 6.0.4 | Taken | Computes no number |
| NiceGUI | 3.18.0 | 4.1.0 | Taken | A pool call raises `CancelledError` at shutdown, so two `None` tests went; httpx gives way to httpx2 |
| FastAPI, uvicorn, Matplotlib, marimo | 0.162.0, 0.54.0, 3.11.1, 0.25.2 | 0.165.0, 0.55.0, 3.11.2, 0.26.0 | Taken | Computes no number |
| ruff, mypy, pytest, Playwright, types-PyYAML | 0.16.3, 2.3.1, 9.1.1, 1.64.1, 6.0.12.20260815 | 0.17.6, 2.4.1, 9.2.0, 1.65.2, 6.0.12.20261122 | Taken | No new finding; the workbench's browser tests pass |
| filelock, Markdown | 3.32.3, 3.10.3 | 4.3.2, 3.11.4 | Taken | Computes no number |
| Material for MkDocs, mkdocstrings | 9.7.7, 1.0.6 | 9.8.2, 1.0.8 | Taken | The strict documentation build passes; MkDocs stays below 2 |
| The transitive packages | 47 moved, 5 gone, 6 new | newest | Taken | Each a wheel (CON-07) under a licence CON-09 allows; httpx2, httpcore2, httpx2-jsfetch, truststore, cloudpickle and tzdata come, httpx, httpcore, loro, pyee and six go |
| `actions/checkout`, `astral-sh/setup-uv`, `awalsh128/cache-apt-pkgs-action` | v5, v7, v1.6.3 | v7, v10.4.0, v2.0.0 | Taken | Every input the workflows pass is there with its meaning |

## [0.7.0] - 2026-11-30

**Phase 6, the cleanup and the kernel.** The records and instructions a session reads were cut to a reading limit and
the Copilot host retired with them; the program was reviewed from the ground up, and the author ruled its 25 proposals
(§8.2.53). The physics model is composed of registered terms: a term, a slot that sums its contributions and
integrates once, a shared coefficient, a switch as a record and a model as a list of terms (FR-40; §8.2.62), and no
term names the finite-element library (VER-65). Four benchmarks are solved on tetrahedral meshes, and no case file
offers 3D (N4): VER-13's cylinder converges at orders 2.86 and 3.04, VER-17's pore holds 0.194 % of its closed form
under NUM-22's iterative solver, VER-14's capillary holds 1.72 × 10⁻⁴ of its profile, and a charged pore's currents
and flow rate hold 0.35 % and 0.71 % of its axisymmetric twin. An installed package adds a model, a term, a
correction, a solver, a mesher or an output through one registrar, `nanopnp.Registrar`, and every manifest lists the
terms in force with their analytic cases (QR-14; FR-45). A pore's axis found from its channel no longer locks on
rounding (REV-279). No stored number moved: the seven walks of the number-stability golden hold their pins (VER-62)
here, and the close's full run checks them on the three platforms. The suite holds 2,175 tests: 2,053 by default, Tier
1 1,844 and Tier 2 209. The review register holds 315 items, none `open`. A fresh package session still reads more
than the 8,000-word limit at times, carried to Phase 7's plan (REV-p660-1). The end-of-phase report, its numbers
measured on the close's own tree, is in
[docs/plans/phase-6/phase-6-library-foundations.md](records/plans/phase-6/phase-6-library-foundations.md#end-of-phase-report).

The release gathers 18 work packages. Package WP6.N is `v0.7.0-alpha.N`; the close is described here and tagged
`v0.7.0` alone (§8.4.1):

- WP6.01, the Windows leg (`alpha.1`);
- WP6.02, the cleanup's measure, audit and records (`alpha.2`);
- WP6.03, the cleanup's instructions and the Copilot host retired (`alpha.3`);
- WP6.04, the ground-up review (`alpha.4`);
- WP6.05, the orchestrator (`alpha.5`);
- WP6.06, the channel's axis at a ragged rim (`alpha.6`);
- WP6.07, the lean carry (`alpha.7`);
- WP6.08, the guard numbers (`alpha.8`);
- WP6.09, the kernel's design (`alpha.9`);
- WP6.10, the composition (`alpha.10`);
- WP6.11, switches as data and the forces (`alpha.11`);
- WP6.12, a model as a list of terms, and the full check (`alpha.12`);
- WP6.13, VER-13 on a 3D mesh (`alpha.13`);
- WP6.14, the pore's 3D mesh, its solve measured first (`alpha.14`);
- WP6.15, NUM-22's iterative solver, measured on the pore's 3D mesh (`alpha.15`);
- WP6.16, VER-17 on a 3D mesh, and the flow in 3D priced (`alpha.16`);
- WP6.17, the installed packages (`alpha.17`);
- WP6.18, the flow in 3D (`alpha.18`);
- the close, described here and tagged `v0.7.0` alone.

### Added

- **The end-of-phase report** ([the Phase 6 plan](records/plans/phase-6/phase-6-library-foundations.md#end-of-phase-report))
  and its seventeen verdicts, each number measured on the close's own tree or named with its record.
- **REV-p660-1**: a fresh package session's reading against the 8,000-word limit, missed in one of WP6.18's two first
  windows, carried to Phase 7's plan, as the Phase 6 plan's criterion 4 says a miss continues the cleanup.

### Changed

- **§8.1's Phase 6 gate** ends "Closed with v0.7.0", with the reading limit carried to Phase 7's plan (REV-p660-1).
- **REV-295 is fixed**: `main`'s ruleset requires the status check `CI result` under the strict policy, GitHub's
  "Require branches to be up to date before merging", which the author set before the close (§8.2.67 BQ7;
  RUL-P6.19-4). The ruling index's T3 keeps Phase 7's part alone, WP6.17 having landed REV-67.
- `README.md`, the site's banner and the guide's index name `v0.7.0` and v0.7's extensions; `CITATION.cff` names
  `0.7.0`.

### Breaks and their migration

Each break of `v0.7.0-alpha.1` to `alpha.18` for what `v0.6.0` wrote or ran: what broke, the migration, and the
pre-release that broke it. A case file written for `v0.6.0` runs unchanged: its schema is still `nanopnp/case/v0.6`,
and no field is renamed, removed or newly required. No stored key moves but the one under **The numbers and the
stored results**.

**The numbers and the stored results**

- **A structure whose axis comes from the channel** (`symmetry.axis: cavity`, or any C1 case) gets its axis from a
  search that no longer depends on rounding: where a rim's atoms lie in one plane or are exactly symmetric, the axis
  can differ from `v0.6.0`'s by up to about 1°. Stage 1's key carries `channel_axis_revision`, so such a case's
  stored first stage and the stages after it are built again once. A ring's key and results do not move, nor does
  2WCD's axis. No switch restores the old axis (`alpha.6`).
- **Atoms that lie in one plane, on one line or at one point** are refused by the channel's coverage gate as "0 of
  the n planes", where `v0.6.0` reported that they "span no volume"; both refuse the case. A structure whose
  triangulation Qhull refused for precision now gets an axis from a joggled triangulation, with a warning that
  `nanopnp run` and `nanopnp prepare` print (`alpha.6`).
- **The manifest's Solver group gains `terms`**, each term in force with its clause and its analytic case or
  `unverified`, and a case that selects an extension gains `inputs.extensions`. The run record's schema,
  `nanopnp/run/v0.5`, is unchanged, and a `v0.6.0` manifest still reads (`alpha.17`).

**The command line**

- **Every command, and `nanopnp env` after it prints the environment, exits with code 3** when an installed package
  of the entry-point group `nanopnp.extensions` fails to load, declares another interface version or registers a
  taken name. An installation with no such package is unaffected; remove or update the package (`alpha.17`).
  `nanopnp env --json` gains an `extensions` list.

**The Python interface** (`nanopnp.PUBLIC`)

- **`nanopnp.register_model` and `nanopnp.registered_models` are removed** from `nanopnp.PUBLIC`, which gains
  `Registrar`. A package registers through its entry point, `registrar.model(name, builder, declaration)`; an
  in-tree model imports both from `nanopnp.physics.registry`. `ModelDeclaration`, `PhysicsModel` and
  `TransportModel` keep their names in `nanopnp.PUBLIC` and live in `nanopnp.physics.interface` (`alpha.17`).
- **`ModelDeclaration` takes `kernel_terms=`**, the model's list of `KernelTerm`s, in place of `terms=`, which is a
  read-only property; registration refuses an empty list and a term named twice (`alpha.12`).
- **A declaration states the honoured values of all five switch records**, `log_variables` among them; one that
  lists only the four `physics:` switches raises `ValueError` (`alpha.11`).
- **`post.qoi.reaction_flux_currents` and `post.forces.reaction_force` require `measures=`**, a keyword: pass the
  solution's `Measures` (`alpha.16`).

**Internal modules** (IF-01: an internal path is not API; no old path is kept)

- **Removed in `alpha.12`:** the module `nanopnp.physics.models`, whose names are in `physics.interface`,
  `physics.coupled_model`, `physics.single_field`, `physics.registry`, `physics.dielectric` and
  `physics.stabilisation`; `physics.terms`' `PNP_NS_TERMS`, `PNP_TERMS`, `PB_TERMS`, `PB_LINEAR_TERMS` and
  `POISSON_TERMS` (read a declaration's `terms`); `physics.poisson.poisson_operator`, `charge_source` and
  `surface_charge_term`; `physics.pb.linear_pb_operator` and `nonlinear_pb_residual`. `kernel.Side` takes
  `given_variables=` and `given_coefficients=`.
- **Removed in `alpha.11`:** `physics.models.SWITCHES`, the tuple of four names; read `io.switches.SWITCHES`, the
  records. `physics.terms.Term` loses `switches`.
- **Removed or changed in `alpha.10`:** `nernst_planck.species_flux` and `nernst_planck_residual`; the flow's
  `viscous_operator`, `pressure_term`, `continuity_term`, `inertia_term`, `electrical_body_force`,
  `dielectric_gradient_force`, `strain_rate` and `axisymmetric_divergence`; `stabilisation.advective_velocity`,
  `element_size`, `StabilisationIntegrand` and each mode's `transport_term`, `flow_term` and `indicator_term`;
  `CoupledModel.transport_states`. `ConcentrationVariables.primitive` and `logarithmic_branch` take the operators as
  a second argument; `excess_potential_gradient` takes `ops=`; `cell_peclet` takes `measures` before
  `wall_distance_nm`.
- **Removed in `alpha.15`:** `numerics.linear.solve_correction`; call `build_solver(solver, space).solve(...)`.
- **Changed in `alpha.13`:** `Measures.integrate` and `physics.backend.geometry_of` raise `ValueError` on a mesh whose
  dimension is not the measure's, and a `Measures` of an unknown symmetry raises at construction.
- **Changed in `alpha.16`:** `post.forces` refuses any measure but the axisymmetric one, and
  `Measures.azimuthal_factor` refuses the planar 2D measure.

## [0.7.0-alpha.18]

WP6.18: the flow in 3D; tag `v0.7.0-alpha.18` once merged (CON-01; PHY-08; NUM-17; NUM-22; NUM-26; NUM-27; VER-86;
VER-87; RUL-P6.19-1; RUL-P6.19-3; RUL-6.18-1). The [plan](records/plans/phase-6/wp6.18-the-flow-in-3d.md) records
the work. No file under `src/` changes, and no stored number moves; a user sees no 3D (N4).

- **Added** (Tier 2, VER-86): VER-14's Rice and Whitehead profile on a tetrahedral tube 2 nm in radius and 0.5 nm
  long, the double layer and the Stokes flow solved under the planar 3D measure by VER-14's own builder: the axial
  velocity along eight directions within 10⁻³ of the closed form, at 4.1 × 10⁻⁵ with `λ_D` 2 nm and 1.7 × 10⁻⁴
  with 0.2 nm.
- **Added** (Tier 2, VER-87): `pnp-ns` at 1 M and 25 mV on the small charged pore's 3D mesh, under NUM-22's solver
  and NUM-17's gates, against the same problem solved axisymmetrically: the total current and each ion's current
  within 1 % and the flow rate within 2 % with 0.5 nm on the wall, on every push, at 0.35 % and 0.71 % at worst;
  within 0.5 % and 1 % with 0.25 nm, under `slow`, at 0.12 % and 0.14 %. NUM-26's two routes agree within
  3 × 10⁻¹⁵ in 3D.
- **Changed** (tests): `tests/tier2/test_electroosmosis.py`'s Stokes builder, `stokes_flow`, takes the mesh, the
  measure and the velocity space; VER-14's and VER-15's assertions are unchanged.

## [0.7.0-alpha.17]

WP6.17: the installed packages; tag `v0.7.0-alpha.17` once merged (FR-25; FR-40; FR-45; QR-08; QR-12; QR-14;
VER-85; §8.2.53 BC5; §8.2.62 BL8; RUL-6.17-1 to RUL-6.17-4). The
[plan](records/plans/phase-6/wp6.17-the-installed-packages.md) records the work. No stored number changes, and no
key of a run without an extension moves; every manifest's Solver group gains `terms`.

- **Added** (extensions, QR-14; FR-40): an installed package registers through one entry point of the group
  `nanopnp.extensions`, whose function receives a `nanopnp.Registrar` and declares the interface's version,
  `registrar.written_for(1)`, before its eight doors: `model`, `variant`, `correction_model`, `steric_model`,
  `stabilisation`, `solver`, `mesher` and `output`. `variant(name, of, add)` registers a coupled model with terms
  appended. The library reads the group once a process, at the first read of any registry. The guide's
  [Extensions](docs/guide/extensions.md) page holds a package of two files to copy.
- **Added** (refusal, QR-12): an extension that fails to import, raises, registers a taken name, hands over an
  object with no code, declares another version or none, or calls a door before declaring is refused naming its
  package, version and entry point; `ExtensionLoadError`, exit 3, from every command and from `nanopnp env`
  after it prints the environment.
- **Added** (provenance, FR-25; QR-08): each registration is recorded with a digest of the code handed over. A case
  that selects one lists it under the manifest's `inputs.extensions`, and the list keys its solve; a generated
  mesh's recipe takes its mesher's digest. `nanopnp env` lists the registrations.
- **Added** (FR-45): `KernelTerm.verified_by` names each term's analytic case. The manifest's `solver.terms` lists
  each term in force with its case, `unverified` where it states none; the workbench marks it beside the
  equations, and the reference gains *Terms and their cases*. Three of the library's own state none: Dielectric
  decrement, Dielectric-gradient force and Variable density, the last on by default (REV-6.17-2).
- **Added** (Tier 2, VER-85): a fixture distribution, found by a fresh process through `PYTHONPATH`, adds half the
  migration drift again to `pnp`; on VER-17's pore its conductance is 0.155 % from 1.5 times the Maxwell–Hall form.
- **Changed** (a break of the public surface; §8.2.62 BL8): `nanopnp.PUBLIC` gains `Registrar` and loses
  `register_model` and `registered_models`; `nanopnp.physics.registry` keeps both, internal.
- **Changed** (case schema): a correction model's name that is no file is admitted where an extension registered
  it; the schema's identifier is unchanged.

## [0.7.0-alpha.16]

WP6.16: VER-17 on a 3D mesh, and the flow in 3D priced; tag `v0.7.0-alpha.16` once merged (CON-01; NUM-17;
NUM-24; NUM-27; QR-12; VER-84; §8.2.62 BL4; §8.2.66 BP1). The [plan](records/plans/phase-6/wp6.16-ver-17-on-a-3d-mesh.md)
records the work. No stored number changes: a 2D mesh's sample points and every axisymmetric quantity are as they
were, and no case file can ask for 3D.

- **Changed** (numerics, NUM-17; QR-12): `numerics.gates.FieldSampler` samples a tetrahedral mesh, its four
  vertices, six edge midpoints and centroid, and refuses coordinate names that do not number the mesh's dimension;
  every gate's location and message name each coordinate. `Measures.coordinate_names` is `("x", "y", "z")` under
  the planar 3D measure, where it raised before.
- **Changed** (quantities of interest, NUM-24; NUM-27): `post.indicator.axial_indicator` steps along the mesh's
  last coordinate. `Measures.azimuthal_factor` is the restored factor, `2π` axisymmetric and 1 in planar 3D, and
  refuses the planar 2D measure. `post.qoi.reaction_flux_currents` takes `measures=`, a required keyword, and
  refuses a mesh of another dimension.
- **Changed** (forces, NUM-27; CON-01): `post.forces` refuses any measure but the axisymmetric one, whose `2π` every
  route restores, until the forces are built in 3D (REV-306). `post.forces.reaction_force` takes `measures=`, a
  required keyword.
- **Added** (Tier 2, VER-84): VER-17's conductance on the pore's 3D mesh, under the planar 3D measure and NUM-22's
  iterative solver, within 2 % of the closed form: 0.194 % at `R/6` on every push and at `R/12` under `slow`.
- **Measured** (CON-01): a trial on the unmerged branch `prototype/wp6.16-flow-3d`, at `a63c036`, solved
  `pnp-ns` on the pore's 3D mesh with no change to the code. A solve of VER-17's charged pore at `R/6` takes 117 s
  and 1.64 GiB, and one step at `R/12` 54 s and 3.1 GiB. The author rules whether the flow in 3D is built.

## [0.7.0-alpha.15]

WP6.15: NUM-22's iterative solver, measured on the pore's 3D mesh; tag `v0.7.0-alpha.15` once merged (NUM-22;
CON-07; QR-12; §8.2.64 BN1; §8.2.65 BO1). The [plan](records/plans/phase-6/wp6.15-the-iterative-solver.md) records
the work. No stored number changes: the direct solve stays every case's default, and no case file can choose the
new solver.

- **Added** (numerics, NUM-22): `numerics.iterative.SplitGmres`, GMRES preconditioned by a multiplicative split
  over `(φ, c_i)` and `(u, p)` from the pip wheel's own objects: a two-level multigrid that keeps the potential and
  the ions coupled, the same cycle on the velocity, and the pressure mass matrix for the Stokes Schur complement,
  with the pressure's mean constraint. A solve that stops short of 10⁻¹⁰ or whose true residual is not reduced by
  10⁻⁶ raises `IterativeSolveError`, naming the gate. Not registered: a case file or screen does not offer it.
- **Added** (the Python interface): `numerics.linear.SpaceSolverBuilder` and `build_solver`. `solve_step`,
  `solve_linear`, `numerics.newton.damped_newton` and `CoupledModel.solve` take a builder called with the space,
  `solver=SplitGmres`, beside a registered name.
- **Removed** (the Python interface): `numerics.linear.solve_correction`, which no caller used once every solve
  went through `build_solver`; call `build_solver(solver, space).solve(...)`.
- **Changed** (exit codes, IF-02): `IterativeSolveError` exits with `4`, a numerical gate's code.
- **Measured** (NUM-22): one Newton step of VER-17's three fields on the pore's 3D mesh, 212,466 unknowns, takes
  0.64 GiB and 9.02 s in 21 iterations, against UMFPACK's 6.00 GiB and 47.3 s, and lies within 2.7 × 10⁻¹⁰ of the
  direct step per field: the marks of 4 GiB and 10 s are met. In 2D the two solvers' converged states agree to
  1.0 × 10⁻¹⁵ at equal Newton counts, with and without the flow.

## [0.7.0-alpha.14]

WP6.14: the pore's 3D mesh, its solve measured first; tag `v0.7.0-alpha.14` once merged (CON-01; VER-10; QR-12;
§8.2.62 BL4; §8.2.64 BN1; REV-301). The [plan](records/plans/phase-6/wp6.14-the-pores-3d-mesh.md) records the work. No
stored number changes: no 2D mesh or gate moves, and no case file reaches 3D.

- **Added** (meshing, §5.2.2): `mesh.primitives.mesh_cylinder_pore_3d` and `geometry.pore.CylinderPore.solid`, the
  idealised pore's fluid in 3D, meshed by netgen with `optsteps3d` 8 (`mesh.sizing.PORE_3D_OPTIMISATION_STEPS`),
  gated on its straight-sided tetrahedra and then curved. A benchmark alone reaches it.
- **Added** (the quality gate, VER-10): `mesh.quality.tetrahedron_quality`, `check_tetrahedra` and
  `mesh_tetrahedra`. SICN and gamma of a tetrahedron equal Gmsh's, at the triangle's floor of 0.3; a failure names
  the element and its centroid in (x, y, z). `QualityReport.centroid` returns a tuple of the mesh's dimension.
  `check_tetrahedra` given no tetrahedron fails the gate `element count`.
- **Fixed** (messages): the refusals of a 3D mesh and of a negative radius cite CON-01, not CON-04 (REV-301).
- **Measured** (NUM-21): one Newton step of VER-17's three fields on the pore's 3D mesh, 212,466 unknowns, takes
  6.00 GiB and 51.5 s under UMFPACK, against marks of 4 GiB and 10 s. The author ruled that NUM-22's iterative
  solver is built first, as WP6.15; VER-17 in 3D becomes WP6.16 and the installed packages WP6.17 (§8.2.64 BN1).

## [0.7.0-alpha.13]

WP6.13: VER-13 on a 3D mesh; tag `v0.7.0-alpha.13` once merged (CON-01; VER-83; §8.2.62 BL4). The
[plan](records/plans/phase-6/wp6.13-ver-13-on-a-3d-mesh.md) records the work. No stored number changes: no 2D vector
moves, and no case file reaches 3D.

- **Added** (verification, §7.3): VER-83, VER-13's charged cylinder solved on three tetrahedral meshes under the
  planar 3D measure, on every push; the error falls at orders 2.86 and 3.04 against a floor of 2.5. That the
  architecture does not preclude 3D is now a test that can fail (CON-01's NOTE).
- **Added** (the Python interface): `numerics.measures.PLANAR_3D`, the symmetry `"planar3d"`, and
  `Measures.dimension` and `Measures.require_dimension`. `Measures.volume(rule_order=)` states its rule on
  tetrahedra too.
- **Changed** (the Python interface): `Measures.integrate` and `physics.backend.geometry_of`, and so every
  model's solve through the kernel's context, raise `ValueError` on a mesh whose dimension is not the measure's
  symmetry's; `AXISYMMETRIC` on a 3D mesh integrated `∫x dV` without a word. A form built by `Measures.volume`
  or `surface` takes no mesh and is not checked. `Measures.coordinate_names` raises under `"planar3d"`, and a
  `Measures` of an unknown symmetry raises at its construction, where it integrated as planar.

## [0.7.0-alpha.12]

WP6.12: a model as a list of terms, and the full check; tag `v0.7.0-alpha.12` once merged (FR-20; FR-40 in part;
QR-13; QR-14; VER-56, VER-65; §8.2.62 BL1 to BL3, BL6; MOD-10). The
[plan](records/plans/phase-6/wp6.12-a-model-as-a-list-of-terms.md) records the work. No number changes: each model's
residual and Jacobian are equal bit for bit before and after, and the thirteen stored walks hold to 2.9 × 10⁻¹².

- **Changed** (the physics, §5.4.3, §5.4.4): each of the six registered models is a list of kernel terms. `epnp-ns`,
  `pnp-ns` and `pnp` are `physics.coupled.EPNP_NS`, `PNP_NS` and `PNP`, the last two built from the first by
  `variant`; `poisson`, `pb` and `pb-linear` are `physics.poisson.POISSON`, `PB` and `PB_LINEAR`, one term each, and
  their residuals are composed by the kernel as the coupled models' are. A declaration's displayed terms are derived
  from its list, and `create` refuses a built model whose list is not its declaration's. The workbench shows the same
  equations.
- **Changed** (the Python interface): `ModelDeclaration` takes `kernel_terms=`, the model's list of `KernelTerm`s, in
  place of `terms=`; `terms` is a property derived from it. `register_model` refuses an empty list and a term named
  twice. A physics model is added by registering a list of terms with a builder, `registry.coupled_builder(name,
  terms)` for a coupled one; `CoupledModel` takes `terms=`, and every model has the property `terms`.
  `CoupledModel` refuses a switch set true off its default whose terms its list lacks
  (`create("pnp-ns", dielectric_gradient_forces=True)` among them), and its `steric` is true only where a listed term
  reads the steric correction. `kernel.Side` takes `given_variables=` and `given_coefficients=`, each None for a
  model that solves no concentration, in place of `variables=` and `coefficients=`; it is copied by `replace`.
  `solve_pb_recorded(nonlinear=False)` refuses a list other than `PB_LINEAR`.
- **Removed** (the Python interface): the module `nanopnp.physics.models`, with no re-export. Its names are in
  `physics.interface` (`Field`, `ModelSolution`, `ModelDeclaration`, `PhysicsModel`, `TransportModel`,
  `ModelBuilder` and the four constants), `physics.coupled_model` (`CoupledModel`), `physics.single_field`
  (`ElectrostaticModel`, `PoissonModel`, `RADIAL_WEIGHT_ORDER`), `physics.registry` (the registry's functions, the
  builders and the declarations) and `physics.dielectric` (`relative_permittivity_field`, `solid_branch`,
  `solid_blend`); `inf_sup_problem` and `equal_order_stabilisations` are in `physics.stabilisation`. The names of
  `nanopnp.PUBLIC` are unchanged.
- **Removed** (the Python interface): `physics.terms`' `PNP_NS_TERMS`, `PNP_TERMS`, `PB_TERMS`, `PB_LINEAR_TERMS` and
  `POISSON_TERMS`, read a declaration's `terms`; `physics.poisson`'s `poisson_operator`, `charge_source` and
  `surface_charge_term`, and `physics.pb`'s `linear_pb_operator` and `nonlinear_pb_residual`, built through
  `compose` or `pb.screened_residual`. `solve_pb_recorded` keeps its signature and gains `terms=`;
  `numerics.linear.solve_step` takes one linear step on an assembled form.
- **Changed** (the tests, §7.2): VER-56 asserts a registered list of terms, not a class; VER-65's `term_modules:`
  gains `physics/poisson.py` and covers every registered model's terms.

## [0.7.0-alpha.11]

WP6.11: switches as data and the forces; tag `v0.7.0-alpha.11` once merged (FR-40 in part; FR-25; NUM-02; NUM-28;
VER-80, VER-81, VER-82; §8.2.62 BL1, BL7; §8.2.63 BM1 to BM3; REV-298). The
[plan](records/plans/phase-6/wp6.11-switches-as-data-and-the-forces.md) records the work. At the validated defaults no
number changes: a case file's hash and the solve keys are unchanged, the six guard walks hold to 5.0 × 10⁻¹⁶ and the
analyte forces to 2.6 × 10⁻¹⁶.

- **Added** (the case file, §5.3.1): `numerics.log_variables`, a Boolean, off by default. It solves NUM-02's log
  branch, which only the Python interface reached before; the case's deviations and the manifest name it when on. It
  excludes `physics.dielectric_gradient_forces`, the NUM-18 ladder refuses it (set `numerics.continuation: none`),
  and `outputs: [analyte_force]` beside it is refused at the case check where a permittivity fit applies, its
  concentration or its wall part. The workbench's Equations tool lists it as "Log concentrations".
- **Changed** (the physics, §5.4.4): each switch is a record of `nanopnp.io.switches` (its name, case path, validated
  default, the terms it brings in force, and what it requires and excludes), and every list of switches, the
  validated default, the deviations, the case checks, the ladder's refusal and the terms in force are read from the
  records.
- **Changed** (the analyte force, NUM-28): the domain route's force split reads the kernel's force densities in
  force, so the electromagnetic and hydrodynamic halves and the omitted term are no longer written a second time. On
  the log branch with a varying permittivity the dielectric density raises `NotImplementedError`, as before.
- **Removed** (the Python interface): `nanopnp.physics.models.SWITCHES`, the tuple of four names; read
  `nanopnp.io.switches.SWITCHES`, the tuple of records, and each record's `name` and `path`. `physics.terms.Term`
  loses its `switches` field and argument; `Term.switches` is a property derived from the records.
- **Changed** (the Python interface): a `ModelDeclaration` given to `register_model` states the honoured values of
  every switch record, `log_variables` among them; one that lists only the four `physics:` switches raises
  `ValueError` at registration.
- **Added** (the Python interface): `CoupledModel.switch_values()`; `physics.coupled` exports `BODY_FORCE`,
  `DIELECTRIC_FORCE` and `term(name)`.
- **Added** (the tests, §7.2): VER-82, the switch records; VER-81 (c) gains the force split; VER-80's `guard-log`
  enters by the case key and asserts its deviation in the manifest.

## [0.7.0-alpha.10]

WP6.10: the composition; tag `v0.7.0-alpha.10` once merged (FR-40 in part; QR-13; VER-65, VER-81; NUM-12, NUM-14;
§8.2.62 BL1, BL5, BL6; REV-300). The [plan](records/plans/phase-6/wp6.10-the-composition.md) records the work. At the
validated defaults nothing changes for a user of the program: the thirteen stored runs repeat to 2.9 × 10⁻¹².

- **Changed** (the physics, §5.4.4):
  - The coupled models, `pnp`, `pnp-ns` and `epnp-ns`, are assembled from registered terms, each integral of the
    equations summed from its terms and integrated once. No term names NGSolve or assumes two dimensions: it takes
    its operators and its geometry from the kernel's context (§5.4.1).
  - With `dielectric_gradient_forces` and a stabilised mode (`reference` or `supg`), the stabilisation's wind, its
    approximate residual and the cell Péclet number take the dielectric decrement's drift, as the weak form does
    (NUM-12's NOTE; REV-300). That combination computes slightly differently from the last release and assembles
    about fifty times more slowly (REV-302); no stored number takes it.
  - The indicator current of NUM-24 integrates each species' composed flux, and the manifest's Péclet expression
    lists the drifts in force.
- **Removed** (the Python interface of `nanopnp.physics`): `nernst_planck.species_flux` and
  `nernst_planck_residual`; the flow's `viscous_operator`, `pressure_term`, `continuity_term`, `inertia_term`,
  `electrical_body_force`, `dielectric_gradient_force`, `strain_rate` and `axisymmetric_divergence`;
  `stabilisation.advective_velocity` and each mode's `transport_term`, `flow_term` and `indicator_term`;
  `CoupledModel.transport_states`; `stabilisation.element_size` and `StabilisationIntegrand`. The kernel's terms and
  slots replace them, `Operators.element_size` the element size.
- **Changed** (the Python interface of `nanopnp.physics`): `ConcentrationVariables.primitive` and
  `logarithmic_branch` take the operators as a second argument, and `excess_potential_gradient` takes `ops=`
  (pass `physics.backend.NGSOLVE_OPERATORS`); `CoupledModel.cell_peclet` and `TransportModel.cell_peclet` take
  `measures` before `wall_distance_nm`, and the solid fraction and its gradient by keyword; `TransportModel` gains
  `context` and `terms_in_force`; `TransportState` and `FlowState` hold the wind, the force and the operators in place
  of the coefficients and the fields, and are built by `transport_state` and `flow_state`; a mode's
  `transport_contributions` and `flow_contributions` return a mapping from slot family to integrand;
  `flow.permittivity_gradient` returns None where the gradient is zero; `concentration_field_name` moves to
  `io.vocabulary`, and `physics.models` still exports it.
- **Added** (the tests, §7.2): VER-81, the kernel's composition; VER-65 holds the modules of the terms to no backend
  import.

## [0.7.0-alpha.9]

WP6.09: the kernel's design; tag `v0.7.0-alpha.9` once merged (FR-40; §8.2.53 BC2, BC5; §8.2.60 BJ1 to BJ3). The
[plan](records/plans/phase-6/wp6.09-the-kernels-design.md) records the work. Nothing changes for a user of the program.

- **Added** (the documentation):
  - The kernel's design, `docs/design/kernel.md`, in the site's Project section: a physics model built from
    registered terms, each integral of the equations assembled once, the switches as data, terms from installed
    packages, and the price of a 3D benchmark. It is a proposal that the author rules before the kernel is built.
    Its prototype, on the branch `prototype/wp6.09-kernel` at `1b5f5e3`, reproduces today's operator to
    2.1 × 10⁻¹⁶ and every stored walk, example 01's to 8.7 × 10⁻¹⁴; it is never merged.

## [0.7.0-alpha.8]

WP6.08: the guard numbers; tag `v0.7.0-alpha.8` once merged (VER-80; §8.2.53 BC3; §8.2.59 BI1, BI2). The
[plan](records/plans/phase-6/wp6.08-the-guard-numbers.md) records the work. Nothing changes for a user of the program.

- **Added** (the tests, §7.3, §7.6):
  - Stored numbers for six settings off the validated default, each example 02's charged pore with one setting
    changed: the dielectric-gradient forces, the log branch of the ion equations, the `reference` and `supg`
    stabilisation modes, and the flow at constant density and without inertia. Each night they are computed again
    on Linux, and a drift beyond 10⁻⁸ relative fails the run (VER-80).

## [0.7.0-alpha.7]

WP6.07: the lean carry; tag `v0.7.0-alpha.7` once merged (§8.2.56 BF1 to BF11; REV-288 to REV-293). The
[plan](records/plans/phase-6/wp6.07-the-lean-carry.md) records the work. Nothing changes for a user of the program.

- **Changed** (the workflow, §8.4.4, §8.4.5):
  - Each role has its model and effort in a project agent: Fable 5.2 at high plans, or Opus 5.5 at xhigh where the
    author picks it when asked at every plan's start; Opus 5.5 at high builds and reviews; Sonnet 5.5 at medium ships
    and runs `/np-carry`'s main session. A plan no longer proposes models.
  - A helper of `/np-carry` is never resumed: it ends with a committed hand-off note, and a fresh helper reads it.
  - A work-package plan checks itself against a fixed list; it has no review run.
  - The ship has one review, `np-reviewer`, which fixes what it confirms; a finding it leaves is an open item and the
    pull request merges as reviewed.
  - `just land` runs the registers, the docs build, the rebase, the push gate and the push in one command.
  - Each helper agent lists its tools, so the account's plugins no longer load into a helper: it starts at about
    13k tokens, where it started at 73k to 76k.
  - Phase 6's packages stay numbered in build order: the lean carry is WP6.07, the guard numbers WP6.08 and the
    kernel's design WP6.09 (BF10).
  - Of a red CI the ship fixes only format and lint and reruns a flaky runner once; `np-builder`, on Opus 5.5, fixes
    every other failure (BF1). A helper's hand-off note no longer enters the plans index.
  - A helper of `/np-carry` commits and hands back; the main session runs `just land` and waits, and a helper waits on
    nothing over about 4 minutes. A change confined to Markdown and `.claude/`, but `decisions.py`, skips the lock
    check, `mypy` and the tests in the gate and in CI, where ruff now runs on every change (BF11).

## [0.7.0-alpha.6]

WP6.06: the channel's axis at a ragged rim; tag `v0.7.0-alpha.6` once merged (§8.2.51 BA8; §8.2.55 BE1, BE2, BE4 to
BE6; REV-279; VER-48). The [plan](records/plans/phase-6/wp6.06-the-channel-axis-at-a-ragged-rim.md) records the work.

- **Fixed**:
  - A pore's axis found from its channel no longer depends on rounding. Where the atoms of a rim lay exactly in one
    plane, the Voronoi diagram the axis is read from lost the open space on the axis, and the search could hold a line
    off it: 17 of 24 trial walls did, by up to about 1°. A structure with coplanar or exactly symmetric atoms whose axis
    comes from the channel may get an axis up to about 1° different from v0.6's. 2WCD's axis does not move, and the
    channel's two limits stay (§5.2's NOTE on stage 1; FR-02, FR-37; BE1).
  - Where four atoms lie on one circle, the direction of the diagram's edge that runs on from them was signed by
    rounding, and some such edges had no length. Each now runs on away from the atom that ends it (BE5).
  - A structure whose triangulation Qhull refused for precision, reported as atoms that "span no volume", is
    triangulated once more from joggled input and gets its axis (IF-04, QR-12; BE4).
- **Changed**:
  - Stage 1's key carries `channel_axis_revision` where the channel gives the axis, under C1 or
    `symmetry.axis: cavity`, so such a case's stored first stage and the stages after it run again once. A ring's key
    and stored results do not move (§5.3.2's NOTE on the solution payload; BE2).
  - Atoms that lie in one plane, on one line or at one point are refused by the channel's coverage gate, as "0 of the
    n planes", in place of "span no volume"; three atoms or fewer keep that message (BE4).
  - A structure whose axis comes from the joggled triangulation is told so: a warning, logged, kept in the header
    of stage 1's artefact and in a prepared pore's record, and printed by `nanopnp run` and `nanopnp prepare`
    (§5.2's NOTE on stage 1; IF-02's NOTE on preparation; BE6).

## [0.7.0-alpha.5]

WP6.05: the orchestrator; tag `v0.7.0-alpha.5` once merged (§8.2.53 BC10, BC15; §8.2.54 BD2 to BD6). A user of the
program sees no change: the package changes no `src/` and no `tests/`. The
[plan](records/plans/phase-6/wp6.05-the-orchestrator.md) records the work.

- **Added**:
  - `/np-carry wp <n>`: one session carries a work package from its plan to the merge, and hands each step to a
    fresh helper; it asks the author and starts the reviews and agents a helper cannot (§8.4.4, §8.4.5).
  - `.claude/workflow/helper.md`: what a helper hands back where a level's file names something it cannot do.
  - [What a Claude Code helper can do](knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md), checked
    on Claude Code 2.1.331.
  - [The browser-path count](records/plans/sessions/browser-path-count.md): 32 of the last 100 pushes that ran tests
    could have left the browser tests out, below the 34 that the rule needed, so the push gate keeps them (BC15).
- **Changed**:
  - `usage.py` measures a session and its helpers on one timeline, and reports each helper's reading window
    (§8.3, §8.4.5).

## [0.7.0-alpha.4]

WP6.04: the ground-up review; tag `v0.7.0-alpha.4` once merged (§8.2.51 BA10 to BA13; §8.2.52 BB2 to BB7; REV-280
to REV-287). A user of the program sees no change: the package changes no code. The
[plan](records/plans/phase-6/wp6.04-the-ground-up-review.md) records the work.

- **Added**:
  - [The ground-up review](docs/project/ground-up-review.md): what the program should become, the design a
    start-over would choose, and 25 differences from today's program, `GU-01` to `GU-25`, each with a verdict and,
    for a change, its gain, risk and cost. Its appendices hold the author's interview, three blind designs, the
    evidence, a survey of today's alternatives, a walk of 259 requirements, methods and rules, and the challenge by
    two agents and the physics reviewer with each answer. Every verdict is a proposal for the author's rulings
    (REV-280).
  - Seven questions that only a trial settles, as open items for the ruling round (REV-281 to REV-287).

## [0.7.0-alpha.3]

WP6.03: the cleanup's second half, the instructions cut and the Copilot host retired; tag `v0.7.0-alpha.3` once
merged (§8.2.49 AY5, AY7, AY8; §8.2.50 AZ7, AZ18 to AZ21; REV-166 to REV-168, REV-272, REV-278). A user of the
program sees no change. The [plan](records/plans/phase-6/wp6.03-the-cleanup-instructions-copilot-host.md) records the
work.

- **Changed**:
  - The instructions an implementing session reads first hold 3,238 words, from 5,789: `CLAUDE.md` 1,497 from
    2,349, the workflow core 899 from 1,366, `np-implement/wp.md` 739 from 1,276, and `current.md` is opened only
    to update it. A rule stated twice is kept once; the finishing rules moved to `.claude/workflow/finish.md` and
    `np-implement/finish.md`, read when a session finishes (AY8).
  - The first window of an `/np-implement` session reads at most 8,000 words of project text before its first edit,
    its plan read whole (AZ18). A new session on the cut read 7,186.
  - A work-package plan proposes its implementing and its shipping model, and the author rules them; Opus 5.5
    implements and Fable 5.2 ships by default. The ship chains only where one model does both (AZ20, AZ21).
  - `/np-plan project` holds a rescoping round when a ruling opens the project's scope (AZ7; REV-278 fixed).
- **Removed**:
  - The setup for the Copilot app and the Antigravity adapter: `.claude/workflow/hosts.md`, `.github/hooks/`,
    `.github/copilot-instructions.md`, `.agents/` and the hooks' branches for them. The workflow runs on Claude Code
    alone. The git tag `copilot-host` finds the last commit that holds them (AY5; AZ19); REV-166 to REV-168 are
    declined.
  - `.claude/scripts/audit/`, the scripts of code review 039's audit, found at the same tag.

## [0.7.0-alpha.2]

WP6.02: the cleanup's first half, the reading measured, the instructions audited, the records cut; tag
`v0.7.0-alpha.2` once merged (§8.2.49 AY8; §8.2.50 AZ9 to AZ17; REV-271, REV-272). A user of the program sees no
change. The [plan](records/plans/phase-6/wp6.02-the-cleanup-measure-audit-records.md) records the work.

- **Added**:
  - `usage.py --reading` counts the project text a session's window read before its first edit. The
    [baseline](records/plans/sessions/reading-baseline.md) of six packages gives a fresh implementing window a median
    of 8,095 words (AZ9, AZ10).
  - The [instructions audit](records/plans/sessions/instructions-audit.md) of `CLAUDE.md` and `.claude/`, with a
    proposed diff for WP6.03 (AY8).
  - `archive_items.py` moves the closed review items to `docs/project/review-archive.md` at a phase's close: 220
    moved, 59 stay (AZ12).
  - `docs/project/decisions-closed.md` lists the 1,087 closed decisions; `decisions.md` keeps the 490 that bind
    (AZ12).
- **Changed**:
  - From WP6.03's merge, the first window of an `/np-implement` session reads at most 6,500 words of project text
    before its first edit (AZ13, AZ15). The measure counts a file that a combined command prints, and only an edit
    tool ends the count (AZ16, AZ17). A phase plan holds 2,500 words, a delivered package's entry one line (AZ14; REV-271 fixed).
  - `clause.py` prints a spent or superseded ruling as one line; `--all` prints it in full (AZ11).

## [0.7.0-alpha.1]

WP6.01: the Windows leg, Phase 6's first package; tag `v0.7.0-alpha.1` once merged (§8.2.49 AY4; §8.2.50 AZ8;
REV-277, REV-279). The Windows test leg had not finished since 3 November 2026: it now names each failure and passes,
and each failure is fixed where it arose. A pull request's CI stays on Linux; the three platforms are checked at a
phase's close. No golden moves and no stored key moves. The [plan](records/plans/phase-6/wp6.01-the-windows-leg.md)
records the work.

- **Fixed**:
  - `nanopnp gui --dev` starts and stops on Windows: its worker no longer shares the input pipe its supervisor
    watches, and closing that input stops the supervisor and its worker instead of terminating the supervisor alone
    (VER-78). The worker stops through its own shutdown, cancelling its solves, when asked or when its supervisor is
    gone, a worker a reload started included.
  - The vendored KaTeX and uPlot keep their bytes on a Windows checkout, so their recorded hashes match (CON-09).
- **Changed** (development):
  - Each test is bounded at 600 s, a `nightly`, `slow`, Tier 3 or Tier 4 one at 7,200 s, so a hang fails naming its
    test (§7.6); CI prints the 20 slowest tests, and a nightly leg cancelled at its limit opens the nightly issue.
  - The push gate checks a prose-only change since its last pass in seconds, running only the `records` tests that
    read Markdown, and `main` keeps a linear history.
  - The channel axis gate test tilts a wall without a ragged rim; the method's rim weakness is REV-279.

## [0.6.0] - 2026-11-22

**Phase 5, the graphical interface.** The browser workbench is nanopnp's one graphical interface: a project folder of
plain files, opened with `nanopnp gui`, holds molecular, continuum and physics models and the studies that pair them,
across six suites from the structure to the comparison of two runs. The Qt desktop shell is removed, after each of its
41 capabilities was checked in the workbench: 31 present, one as the author ruled, nine carried to Phase 6 and none
missing. The case file's schema is `nanopnp/case/v0.6`; a structure's density is smeared from its protonated atoms; a
case can name its models, set variables and override a model's values; outputs and steric models are registries. The
workbench's 32 screens load in four states in Chromium, and the installed `nanopnp gui --selftest` checks each
compiled payload on Linux and macOS; the Windows leg never reaches it. The suite holds 2,068 tests (Tier 1 1,758,
Tier 2 220). A pick's redraw without a graphics card takes 314.6 ms (median) against the 200 ms line, reported for
Phase 6's measure on a graphics card. A fresh install with the `structure` and `gui` extras takes 5.3 s and 763 MB.
The review register holds 277 rows, none `open`; each that waits names its owner. No computed number moved beyond the
bounds the number-stability golden records (VER-62) on Linux and macOS. **Windows is untested in this release:** its
test leg has not finished on any run since 10 November 2026 (run 733), and in the close's own run it failed one test
and met its 40-minute limit; the author released with the gap and carried it to Phase 6's tests in CI (§8.2.48 AX3;
REV-277). The end-of-phase report, every number measured on the close's own tree, is in
[docs/plans/phase-5/phase-5-workbench.md](records/plans/phase-5/phase-5-workbench.md#end-of-phase-report).

The release gathers 23 work packages. Package WP5.N is `v0.6.0-alpha.N`; the close is described here and tagged
`v0.6.0` alone (§8.4.1):

- WP5.01, the workbench design study, merged before `v0.5.0` and untagged (its entry is under `[0.6.0-alpha.2]`);
- WP5.02, the framework spike and the visual-feedback workflow (`alpha.2`);
- WP5.03, protonation before the density (`alpha.3`);
- WP5.04, the charge mutator's library step (`alpha.4`);
- WP5.05, named models and study overrides in the case (`alpha.5`);
- WP5.06, outputs and steric models as registries (`alpha.6`);
- WP5.07, variables and the rebuild forecast (`alpha.7`);
- WP5.08, the frame and the project folder (`alpha.8`);
- WP5.09, the physics model (`alpha.9`);
- WP5.10, the written knowledge's tools and rules (`alpha.10`);
- WP5.11, the specification's text and the agent instructions (`alpha.11`);
- WP5.12, the knowledge base and the guide (`alpha.12`);
- WP5.13, case and model files (`alpha.13`);
- WP5.14, sweep planning and the walk's keying (`alpha.14`);
- WP5.15, the frame on Quasar's components (`alpha.15`);
- WP5.16, the Molecular suite (`alpha.16`);
- WP5.17, the Continuum suite (`alpha.17`);
- WP5.18, the Physics suite (`alpha.18`);
- WP5.19, the Study suite (`alpha.19`);
- WP5.20, the Meso suite (`alpha.20`);
- WP5.21, the Analysis suite (`alpha.21`);
- WP5.27, Qt's removal and the short guide (`alpha.27`);
- WP5.28, the close, described here and tagged `v0.6.0` alone.

WP5.22 to WP5.26 are retired numbers: their scope moved to Phase 6, and no tag `alpha.22` to `alpha.26` exists
(§8.2.47 AW1, AW4).

### Added

- **The end-of-phase report** (WP5.28; §8.4.6), its six verdicts and what Phase 6's scope round receives: the six
  moved packages, each open item under its Phase 6 package, REV-272's five proposals, the tool phases' order (§8.2.48
  AX1), the Copilot host's checks and the Windows leg.
- **REV-277**: the Windows test leg, failing since 10 November 2026, accepted for Phase 6's tests in CI (§8.2.48 AX3).

### Changed

- **§8.1's Phase 5 gate** reads that Tiers 1 and 2 pass on Linux and macOS, the Windows leg's failure carried to Phase 6
  (§8.2.48 AX3), and ends "Closed with v0.6.0".
- The ruling index: the 49 rulings that a delivered Phase 5 package landed hold their clause or read `spent`; T3 and
  AW1 keep the parts that still wait, and AC3 keeps its clause alone, REV-170 being `fixed`.
- REV-166 to REV-168, the Copilot host's checks, were not run before the close and are carried to Phase 6's scope
  round (§8.2.46 AV6); no row of the review register is `open` (§8.2.48 AX2), and each that waits names its owner
  (§8.2.46 AV5).
- `README.md`, the site's banner and the install page name the browser workbench where they named the desktop shell;
  `CITATION.cff` names `0.6.0`.

### Breaks and their migration

Each break of `v0.6.0-alpha.2` to `alpha.27` for what `v0.5.0` wrote or ran: what broke, the migration, and the
pre-release that broke it. A case file written for `v0.5.0` first takes the schema change at the head of the list.

**The case file**

- **The schema identifier.** `nanopnp/case/v0.5` is refused, naming the migration. Write
  `schema: nanopnp/case/v0.6`; a case with `structure:` that keeps `v0.5.0`'s density adds
  `geometry.density.atoms: as_loaded` (`alpha.3`).
- **`symmetry.axis: z` on a C1 pore** is checked against the channel's axis found from its cavity, within 0.015 nm;
  `v0.5.0` took it unchecked. A file whose z axis strays further is refused, naming the displacement. Write
  `symmetry.axis: auto`, or orient the file (`alpha.16`).
- **A structure case under `charge.forcefield: PEOEPB` or `SWANSON`**, with no `inputs.pqr`, is refused under the
  default `geometry.density.atoms: protonated`, whose radii are CHARMM's. Set `as_loaded`, or
  `charge.forcefield: CHARMM` (`alpha.3`).

**The numbers and the stored results**

- **A structure's density is smeared from its protonated atoms**, hydrogens included, by default
  (`geometry.density.atoms: protonated`), so a structure case's density, contour and mesh move, and its stage-2 key
  with them: a result stored by `v0.5.0` is built again. Example 07's walk moved from 0.9734 nS to 0.9598 nS
  (−1.40 %), its transport number from 0.5428 to 0.5421. Set `as_loaded` to keep `v0.5.0`'s numbers and keys
  (`alpha.3`). `nanopnp store prune` lists the entries an older release wrote, and `--remove` drops them (`alpha.8`).
- **A supplied outline's ion-exclusion shell** is built at the point spacing its file records, held between 0.025
  and 0.05 nm, where `v0.5.0` built it at the density grid's 0.05 nm. A case whose outline has points closer than
  0.05 nm, with the shell on, builds a new region and stage-5 key, and its result is built again (`alpha.19`).
- **`nanopnp reproduce` of a run `v0.5.0` recorded** is refused, its case naming the retired schema. Reproduce it
  under `v0.5.0`, or migrate its case and run it again (`alpha.3`).
- **A positive charge is drawn blue and a negative one red**, in the 3D view, the charge map and the charge and
  potential figures; before, positive was red. A figure made earlier reads inverted beside a new one; no number
  changes (`alpha.16`).
- **The manifest's environment** records `nicegui` and `fastapi`, and no longer `PySide6` (`alpha.27`).

**The command line and the installation**

- **`nanopnp gui` takes a project folder**, not a case. Turn a case into a project with
  `nanopnp project import <case> <folder>`, then run `nanopnp gui <folder>` (`alpha.8`).
- **`nanopnp-gui` and `nanopnp-probe`** are gone with the Qt shell, its PyInstaller bundle, the `packaging/` directory
  and the `packaging` dependency group. Start the workbench with `nanopnp gui [<project>]` (`alpha.27`).
- **The `gui` extra** installs NiceGUI, FastAPI, Uvicorn and Matplotlib, not PySide6; the `structure` extra asks for
  PDB2PQR 3.8 or later (`alpha.2`, `alpha.21`, `alpha.27`). Install the extras again.

**The Python interface**

- **`ModelDeclaration.quantities` is removed** from a physics model's declaration (F4). An output states what it
  needs of a model, and a model provides every output whose need it meets. A model registered with `quantities=`
  drops the argument; a quantity of its own is registered with `post.outputs.register_output` (`alpha.6`).

**Internal modules** (IF-01: an internal path is not API; no old path is kept; `nanopnp.PUBLIC` only gains `Project`)

- **Moved in `alpha.3`:** `charge.protonation.ProtonationTable` and `PAYLOAD_NAME`, and `charge.pqr.parent_residue`
  and `PARENT_RESIDUE`, to `structure.protonated`.
- **Moved or removed in `alpha.6`:** `post.stage.extension_shell`, `EXTENSION_INNER`, `EXTENSION_OUTER` and
  `SelectionError` to `post.outputs`; `QoIArtefact` takes `output_parameters` in place of `extension_shell_nm`;
  `io.case.OUTPUTS` and `STERIC_MODELS` are removed: use `registered_outputs()` and `registered_steric_models()`.
- **Moved in `alpha.8`:** `cli.build_parser` to `cli.parser`.
- **Moved or removed in `alpha.13`:** `io.case.read_case` and `read_case_text` to `io.models`;
  `io.case_paths.correction_paths` is removed: `input_paths` returns every input file, the correction files among them.
- **Removed in `alpha.17`:** `mesh.primitives.CylindricalPoreGeometry`; the cylinder is `geometry.pore.CylinderPore`.
- **Moved or removed in `alpha.21`:** `plot.data.field_values`, `subdivided` and `FIELD_ALIASES` to `post.fields`;
  `plot.data.field_triangulation` is removed, its split being `post.fields.field_split`.

## [0.6.0-alpha.27]

WP5.27: Qt's removal and the short guide, Phase 5's twenty-seventh package; tag `v0.6.0-alpha.27` once merged
(§8.2.47 AW1, AW3, AW7, AW9 to AW11; S12, S13, S17; T5; U1; AM15; REV-134, REV-228). The browser workbench is the one
graphical interface: the Qt desktop shell, its bundle and its packaging probe are removed, after each of their 41
capabilities was checked in the workbench. No golden moves and no stored key moves. The
[plan](records/plans/phase-5/wp5.27-qts-removal-and-the-short-guide.md) records the work.

- **Added**:
  - `nanopnp gui --selftest`: each compiled payload exercised once in its own process, and a server child asked for
    the shipped renderer, compared by its bytes; one line a payload, exit 0, or exit 3 naming the payload that failed.
    CI runs it on each Tier 1 leg, on the three platforms (VER-43, VER-44, VER-55, VER-60; RSK-13).
  - A running run names its stage and rung in the queue, "stage 7 of 9: solve, rung 9 of 17", and its log lines reach
    the bottom panel's log (rows Q33, Q34; AW9).
  - `src/nanopnp/THIRD-PARTY-LICENSES.md`, the installation's licence notice, installed with the package;
    `nanopnp --env` states the GPL-2+ obligation of UMFPACK and the notice's path (CON-11).
  - [The workbench](docs/guide/workbench.md), a short guide: install, start, the window and the six suites, each with
    its picture (AW3).
  - The capability record, [Q01 to Q41 in the workbench](records/design/reviews/2026-11-21-qt-capabilities.md): 31 present,
    one as ruled, nine carried to Phase 6 with REV-274, none missing (AW7, AW11).
- **Changed**:
  - Study setup's *More values* offers every case path the study's lists do not show, the linear solver among them
    (rows Q05, Q07; AW10).
  - The results explorer's changed settings list the deviations a stage contributed, and say "None" only where the
    manifest counts none (FR-25).
  - The manifest's environment records `nicegui` and `fastapi`, and no longer `PySide6` (§5.3.3).
  - The specification's clauses that gated the Qt shell are the workbench's: P3, §2.5, §2.6, IF-09, QR-10, CON-08,
    CON-09, CON-11, ADR-004's packaging NOTE, VER-43, VER-44, VER-55, VER-60 and RSK-13 (S17; T5).
  - A hand-edited outline's description says "workbench"; an edit saved again takes a new digest.
  - The site copies the review and modularity registers, so their links to plans and reviews reach the repository
    (REV-228).
- **Removed**:
  - The PySide6 desktop shell (`nanopnp-gui`), the PyInstaller bundle and the packaging probe (`nanopnp-probe`), the
    `packaging/` directory and the `packaging` dependency group, and the Qt-only view-models. *Migration:* start the
    workbench with `nanopnp gui [<project>]`, and turn a case file into a project with `nanopnp project import`.
  - The guide's desktop page and its three pictures.
- **Fixed**:
  - The Qt Result tab's float wrapper leaves with the tab; the results explorer shows each number (REV-134).

## [0.6.0-alpha.21]

WP5.21: the Analysis suite, Phase 5's twenty-first package; tag `v0.6.0-alpha.21` once merged (§8.2.45 AU1 to AU3;
AG6; AN5; WB-50 to WB-52; REV-28, REV-30, REV-253, REV-260, REV-264, REV-240's colour maps). The sixth suite opens a
finished run and compares two. No golden moves; a new run's manifest and record carry its fields' norms. The
[plan](records/plans/phase-5/wp5.21-the-analysis-suite.md) records the work.

- **Added**:
  - Analysis, the sixth suite, each tool a page at `/analysis/<tool>` (FR-31; FR-33):
    - *Results explorer*: a study's run or sweep point; its field as a map on the pore's close-up or the whole
      domain, with an axial cut and probes placed by a click or typed, an *Outline* option, or in 3D on its mesh
      on the map's range (*Map · 3D*); the current against the bias of the study's runs; its recorded
      quantities, changed settings and folder (Q37 to Q41; VER-44);
    - *Comparison*: two runs as their difference over the fluids' overlap, side by side or mirrored about the
      axis on one scale, or both in 3D on one range, each with its recorded current and conductance, and the cut
      with a series per run (FR-32; AG6; AU3).
  - Comparisons in a project, `comparisons/<name>.yaml` (`nanopnp/comparison/v0.6`): `Project.new_comparison`,
    `comparison`, `set_comparison` (FR-32).
  - *Solve again*: a run whose solve was cleaned from the store is solved again on request and checked against its
    record, `Project.rebuild` and `run_state` (AN5; QR-08).
  - `post/fields.py`: a field at points, two runs' difference on one grid, readable quantity names (AG6).
  - Every plot of x against y is a uPlot 1.6.32 chart whose axes the user sets: linear, logarithmic or square root,
    each range typed, drag-zoom and hover (AU1; REV-253). Any Matplotlib colour map per map, `matplotlib` joining the
    `gui` extra (AU2).
  - A solve records each converged field's norms and integrals (`field_norms`); a reproduction that re-enters the
    solve compares them, so a record stopped at its solve compares the numbers its solve made (QR-08; REV-264).
- **Changed**:
  - Study › Runs: a recorded run draws its convergence replayed from its stored history, its rungs a table (VER-44;
    REV-260; WB-50).
  - A field's scene is written only when a tile opens it, once, and its host page fetches it from the server's
    origin, opening on the region and the theme it is given (REV-28; REV-30).
  - Sixteen labels, headings and pointers reworded by the workbench's five rules of wording, the pointers in
    Analysis links to Study (WB-52; REV-269).
- **Fixed**:
  - The render script's copied projects keep each run's manifest and case as the run wrote them.

## [0.6.0-alpha.20]

WP5.20: the meso suite, Phase 5's twentieth package; tag `v0.6.0-alpha.20` once merged (§8.2.44 AT1 to AT4; WB-43,
WB-44, WB-49; REV-259, REV-261's charge points; REV-240's overlay; REV-244's suite). A suite between Molecular and
Continuum draws the pore's shape and charge from the molecule, beside the molecule cut at its axis. No golden moves. The
[plan](records/plans/phase-5/wp5.20-the-meso-suite.md) records the work.

- **Added**:
  - Meso, the second Build suite, each tool a page at `/meso/<tool>` beside Mol*, side on and cut at the axis (FR-31;
    FR-33):
    - *Density*: stage 2's density and the reduced maps; a picked or typed point names the residues whose atoms
      reach it first, each at its distance in its atom's kernel widths (AT1);
    - *Outline*: stage 4's outline, built and edited, and the residues an edit moves into the water and into the
      protein, each with its copies, atoms and charge, marked in Mol* (AT1);
    - *Charge map*: the continuum model's own walk to stage 7, the lattice or the deployed charge, a residue named
      once with its copies and linked both ways, the conservation checks, and an overlay of the charge in 3D and its
      mean about the axis, smoothed to 0.4 nm (VER-60; AT2, AT4).
  - Each Meso tool's *Structure*: how Mol* draws the molecule, cartoon, ball and stick, spheres or surface (WB-49).
  - The charge map's *Map range*: its colour scale opens on the 99th percentile of the charge's size, its bar's ends
    marked where values pass them (WB-49).
  - `Project.charge_case`, a continuum model's case over its molecular model, walked to its charge, and
    `kept_artefacts`, the store digests a record or a model's build names, which a clean keeps (FR-27;
    FR-39).
  - `plot/data.py`: `ResidueCopies`, `ResidueCharges.residues`, `DensityAtoms`, `ResidueAtoms.moved`,
    `inside_outline`, `charge_volumes` and `colour_scale`.
- **Changed**:
  - Continuum's tools are Region, Mesh and Exposed values; Pore geometry's maps and outline are Meso's Density and
    Outline (WB-43; amends WB-41).
  - Study's Charge on the mesh is Meso's Charge map; a study graph's charge opens it on the study's continuum model
    (AT3).
  - A value's problem is placed in the suite that edits its value, by the model's kind (WB-43).
  - On the dark theme the charge map runs through a dark middle; units read as the panes write them, C m⁻², C m⁻³
    and e nm⁻³ (WB-49).
  - A worst plane within its tolerance is dashed in the muted grey; a key too wide for the drawing's corner stands
    above the drawing; a colour bar's ends are powers of ten where far from unity.
  - Stage 4's refusal is titled *Outline*, its numbers set with raised powers and the minus sign.
- **Removed**:
  - Study's `/study/charge` and Continuum's `/continuum/geometry`, their tools moved to Meso.

## [0.6.0-alpha.19]

WP5.19: the Study suite, Phase 5's nineteenth package; tag `v0.6.0-alpha.19` once merged (§8.2.42 AR3 to AR8; WB-43 to
WB-48; REV-205, REV-206, REV-209, REV-215, REV-247, REV-251, REV-252, REV-256). A study is made, set, swept, checked and
run in the workbench; a run records its thread count, which keys no result; `reproduce` stops at a stage; and a
supplied outline's exclusion shell takes the outline's own spacing. No golden moves. The
[plan](records/plans/phase-5/wp5.19-the-study-suite.md) records the work.

- **Added**:
  - The Study tools, each a page at `/study/<tool>` (FR-39):
    - *Overview*: the study as its files set it, the whole case in its place on request, its three models, its physics
      with who sets each value, and its runs;
    - *Study setup*: each model's exposed values first, then the rest, as a form and as a graph, and *New study*,
      pairing three of the project's models;
    - *Sweep*: axes over a value, a variable or a model, as *Every combination* or a *Stepped list*, its points as a
      table with each point's wave, the stages it builds and its run's state in the queue;
    - *Charge on the mesh*: Mol* side on and cut at the axis, with *One subunit*, beside the lattice map with its bar,
      axes and worst planes and the deployed charge, a residue linked both ways (FR-33; VER-60);
    - *Runs*: a run's convergence drawn across the view, its rungs listed in the pane, and the project's records
      (VER-44).
  - *Exposed values* in Molecular and Continuum, as in Physics: each suite's list, each entry named, ranged, removed,
    or added from its numeric fields (FR-39).
  - `Project.new_study`, `set_study_value`, `set_variable` and `study_values` (FR-39 (a)).
  - The queue's slots: *Solves at once* and *Threads per solve*, user settings; builds, runs and a sweep's members
    wait for a slot, a member for its earlier waves; a queue line's *Open* shows its run in Runs (AN1, AN6).
  - `plot/data.py:ResidueCharges`, the residue under a point of the map; `gui/render.py:render_charge_elements`, the
    deployed charge per element, its integral the record's `q_mesh_e`.
  - `nanopnp reproduce --upto <stage>`, reproducing a record that stopped at a stage; a recorded stage the
    reproduction does not make is a drift, and one served whole from the store that holds the run is refused (REV-41;
    QR-08).
  - `.claude/scripts/gui/redraw.cjs`, which times the charge screen's redraw after a pick.
- **Changed**:
  - A solve and its run record state the thread count they ran with; no key moves with it (FR-25; §5.3.3; AR3).
  - A sweep pairs a bias set through a variable for its rectification, by the resolved bias, and a sweep with no
    pair is refused naming its axes (VER-36; QR-12).
  - A supplied outline's exclusion shell takes the outline's recorded spacing, held between 0.025 and 0.05 nm; a
    repeated vertex is refused at resolve (VER-59; AP5; AR6, AR9).
  - The charge check's reach against a shifted outline is measured and stated (AP1; VER-55; AR5).
  - `Project.export` keeps every result and points its records at the copy (FR-32; REV-206).
  - A project opens with a walk of its first study to its charge, else to its mesh (REV-251).
  - Every box in a tool pane draws its text at its label's size; a field of several boxes is one box of shaded rows,
    each with its own mark and reset; the per-field *Expose* checkbox is gone (WB-47, WB-48).
  - A run's queue entry keeps its line; its convergence is drawn in Runs (WB-45).
  - A study's own keys, such as `outputs`, are counted and listed with the changes (WB-28).
  - Each part of a switch has the controls' edge.
- **Removed**:
  - The link window `gui/web/link.py` and its `st-charge` screen, replaced by Charge on the mesh.

## [0.6.0-alpha.18]

WP5.18: the Physics suite, Phase 5's eighteenth package; tag `v0.6.0-alpha.18` once merged (§8.2.41 AQ1, AQ2; WB-42;
REV-235's and REV-245's Physics points). Each registered model states its equations' terms, a physics model is shown
inside a study, a change of model sets its switches with an undo, the library's refusals read in ASD-STE100, and the
workbench gains its Physics tools. No golden moves. The [plan](records/plans/phase-5/wp5.18-the-physics-suite.md) records
the work.

- **Added**:
  - The Physics tools, each a page at `/physics/<tool>` beside the tool list: *Equations*, *Electrolyte*, *Conditions*
    and *Exposed values* (FR-31, FR-35, FR-39). Each shows its physics model inside the study picked in *Shown in*,
    the study's own physics values left out and listed, or over the project's continuum model where it holds no
    study (AQ1).
  - *Equations*: the registered model, its switches, element orders and stabilisation, and each equation written
    whole in LaTeX and drawn by KaTeX, with its corrections, its definitions and a table of its symbols. Choosing
    another model sets the switches it honours and removes the values it refuses, listing each change with *Undo*
    (AQ2; VER-56).
  - *Electrolyte*: the parameter set, the ions, the concentration, the temperature, the driver and the corrections;
    two graphs of the corrections, against the driver on a square-root axis and against the wall distance.
  - *Conditions*: the bias, the grounded side, the walls and each solid's permittivity; each boundary role's
    conditions, picked in the list or in the view, which draws stage 5's region by its named edges, the mesh shown
    on request (PHY-09).
  - *Exposed values*: the physics model's list, each entry named, ranged, removed, or added from its numeric fields.
  - `ModelDeclaration.terms` and `physics/terms.py`: each registered model's terms, from the PHY or NUM clause each
    comes from, with the switches and the correction leaf under which it is assembled; `role_conditions` gives
    each boundary's condition per field with the ground on either side (§5.4.3; VER-56).
  - `Project.physics_case`, `Project.choose_physics` and `Project.set_exposed` (§5.3.1's NOTE on model files).
  - The view's plot frame: axes scaled apart, linear or square-root, ticks and a key, with line, band and rule
    layers in data units.
  - An info colour, `--info`, for information such as a building stage (WB-42).
- **Changed**:
  - The refusals of `pipeline/`, `io/` and `api/project.py` follow ASD-STE100's writing rules, each keeping its
    rule, value, case path and remedy (FR-35's NOTE; QR-12).
  - `Project.problems` resolves each study and lists one that its own physics model cannot run with (FR-35).
  - A tool's card leads with one plain line, or the refusal's own words less the file and path it starts with; a
    preview in another study, and the field it names, take the warning colour, and a refusal that blocks a run stays
    red (WB-42). The tool whose value blocks a study is marked in the tool list.

## [0.6.0-alpha.17]

WP5.17: the Continuum suite, Phase 5's seventeenth package; tag `v0.6.0-alpha.17` once merged (§8.2.40 AP1 to AP4;
REV-170, REV-39, REV-56's workbench part, REV-242's keying; WB-41). Stage 5's two kinds of region share one interface, a
supplied outline runs beside its structure's charge, a continuum model builds alone, the generated mesh's parts take
typed sizes, and the workbench gains its Continuum tools. No golden moves (VER-62). The
[plan](records/plans/phase-5/wp5.17-the-continuum-suite.md) records the work.

- **Added**:
  - The Continuum tools, each a page at `/continuum/<tool>` with the tool list, a pane of the model's values and an
    (r, z) view that pans and zooms at equal scale: *Pore geometry*, *Region* and *Mesh* (FR-33,
    FR-35, FR-39). A tool builds the continuum model alone over the molecular model chosen in its pane.
  - *Pore geometry*: the density and the reduced (r, z) maps under the outline, each with its colour bar, and stages
    2 to 4's values; *Edit outline* edits the outline stage 4 built or the one the model supplies, measures and
    seeds the edit off the window's thread, and saves it as a continuum model that supplies the outline.
  - *Region*: the protein, the membrane and the electrolyte drawn as domains, each picked on the drawing or in the
    pane; the membrane's and the reservoir's values typed in the pane or on their labels in the view.
  - *Mesh*: the mesh's parts as a tree of domains and boundaries, each opening its one size field with the table's
    value as its hint and drawn in the view when picked; the quality gate's verdict; the elements coloured by
    material, SICN or gamma, with a histogram whose bar fills its elements in the view.
  - `numerics.mesh.sizes`: the protein's, the electrolyte's, the reservoir arc's and the pore axis's element sizes,
    each a base that `size_scale` multiplies; a part left out takes §5.2.2's table (§5.3.1; VER-53).
  - A case may carry `structure:` beside `inputs.profile` where it deposits a charge: the structure and its
    protonation run for the charge, stages 2 to 4 do not, and stage 5 reads the supplied outline (§5.3.1; VER-55).
  - The Changes tab lists the changed values a line each, beside the table; a line opens its tool at its field.
- **Changed**:
  - Stage 5's region of a structure and of an idealised pore share one interface, and the cylinder is described
    once, by `CylinderPore`; the wall's mesh size is set in `mesh/` alone. No mesh moves (VER-61, VER-62).
  - The tool list is a row per tool in both suites, its state a glyph, and the folded bar marks a suite's problem
    with ✕ and a running build with ●.
  - A tool page reads the model's case and its stored stages once per refresh: a page's keying on 2WCD falls from
    up to 0.32 s to at most 0.13 s.

## [0.6.0-alpha.16]

WP5.16: the Molecular suite, Phase 5's sixteenth package; tag `v0.6.0-alpha.16` once merged (§8.2.39 AO1 to AO4;
REV-121, REV-218, REV-231, REV-234, REV-239, REV-41's `prepare`). A pore's axis is found whatever the pore, a command
prepares a structure, and the workbench gains its five Molecular tools. No golden moves (VER-62). The
[plan](records/plans/phase-5/wp5.16-the-molecular-suite.md) records the work.

- **Added**:
  - The Molecular tools, each a page at `/molecular/<tool>` with the tool list, a pane of the model's values and
    the 3D view: *Prepare structure*, *Ensemble*, *Protonation*, *Charge edit* and *View* (FR-37, FR-38). A pane
    marks a changed value, resets it, exposes it to studies and filters to *Modified only*; it builds the model
    alone, and shows a blocked build as a card that goes to the field it names. Each tool in the list shows the
    state of the stage it builds, and a moving bar while it builds.
  - *Prepare structure*: open a structure from the project's inputs, from a path or from the system's file
    picker, pick its chains, estimate the pore's axis or type its tilt and azimuth, flip the *cis* end, place the
    registration residues, and save the prepared file. The view draws the membrane's two leaflets from the study
    that names the model, and a warning says where the registration residues sit off its centre.
  - *View* draws a model read from a PQR file, its atoms coloured by their residues' charge.
  - *Charge edit*: pin a residue's state, change its charge or scale its radius, and save the edits as a variant
    of the model, linked to its parent or a full copy (`variant_of:` in a molecular model's file; §5.3.1).
  - `structure.symmetry.axis: cavity` finds a pore's axis from the channel's empty space, for a single-chain or
    mixed pore; `structure.source.chains` takes groups of chains, as `A+B,C+D` (FR-02, FR-03; VER-48).
  - `nanopnp prepare <structure>` writes a structure with its pore axis on z and a record of the choices;
    `--axis` takes a typed axis (FR-37).
  - The setting *Charge colours*, which picks the colour of a positive charge.
- **Changed**:
  - **A positive charge is drawn blue and a negative one red** in the 3D view, on the charge map and in the
    charge and potential figures, as in biochemistry; before, positive was red. A figure made earlier looks
    inverted beside a new one; no number changes.
  - `symmetry.axis: auto` on a C1 pore, or on a pore whose chains differ, now finds the channel's axis and is no
    longer refused; `axis: z` is checked against the axis found, within 0.015 nm (§5.2).
  - A channel that is not straight to within 0.03 nm is built with a warning that names the measured value, and
    is no longer refused (§8.2.39 AO4).
  - The settings open as a window over the open tool; `/settings` stays as an address.
  - Folded, the left bar is the suites' icons, each with a dot for a problem or a running build; every tool's
    pane stands left of its view, the charge screen's too.
  - A build a check stops is *blocked*, the word the tools, the problems list and the glossary use, and is
    listed among the project's problems until a value changes.
  - A suite's icon opens the tool last used in it; the Molecular suite's page of links is gone.
  - Each setting's control stands at the right of its title and description.

## [0.6.0-alpha.15]

WP5.15: the frame on Quasar's components, Phase 5's fifteenth package; tag `v0.6.0-alpha.15` once merged (§8.2.34
AJ1, AJ2, AJ6 to AJ9; §8.2.38 AN1 to AN8; REV-203's frame part, REV-204, REV-207, REV-208, REV-210 to REV-214). The
workbench's frame is rebuilt from the components NiceGUI ships through Quasar, its settings become one declared list
on a page of their own, and the store gains a size cap and two clean-up actions. No artefact key or golden changes
(VER-62). The [plan](records/plans/phase-5/wp5.15-the-frame-on-quasars-components.md) records the work.

- **Added**:
  - The settings page, `/settings`: search beside the sections, *User* or *Project*, *Modified only*, and each
    value's mark and reset. A project's values live under `settings:` in its file and win over the user's where
    the setting allows (FR-31; §5.3.5).
  - The settings: theme, density, spacing, the 3D background, reduced motion, the shortcuts, the editing guard,
    the recent projects, opening the last project, the store's size cap, significant figures and the number style
    (FR-31).
  - The store's clean-up: *Remove the unused results* keeps what a run record, a sweep member or the open window
    names, with their inputs; *Remove every result* keeps nothing. The size cap removes unused results only. A walk
    in any program holds a lock on the store, and a clean-up that finds one held removes nothing (FR-27; §5.3.2).
    On a filesystem with no file locks, such as a cluster's parallel filesystem, a walk runs without the lock and
    warns, and a clean-up refuses.
  - The project file (`nanopnp/project/v0.6`, unchanged) gains `settings:`, the panels' sizes in pixels and the
    Physics suite's layout; an earlier alpha cannot open a project this one has saved.
  - A Physics suite in the activity bar, empty until its package; the suites show as those that build models
    (Molecular, Continuum, Physics) and those that use them (Study, Analysis) (WB-34, WB-35).
  - `python -m nanopnp.gui.web.server --project <folder>` opens a project and walks its first study to the charge.
- **Changed**:
  - **The suite shortcuts follow the bar: Alt+Shift+1 to 5 open Molecular, Continuum, Physics, Study and
    Analysis.** Study moves from Alt+Shift+3 to 4 and Analysis from 4 to 5; a binding of your own is kept (AN7).
  - The frame is Quasar's header, drawer and footer, and changing suite no longer reloads the page; the molecule
    is built once per window (VER-78 (m)).
  - The project rail is a tree headed by the project's name, which also names the browser tab and leaves the menu
    row; with no project open it offers *New*, *Open* and the recent projects (WB-36).
  - The command palette is one box, empty until a word is typed, that finds a command by its title or keywords;
    a command that cannot run is shown disabled with its reason, and each setting has a command (FR-31).
  - The changed values are one dense table grouped by item, each value in your significant figures and number
    style with its unit (FR-34).
  - A line parts the suites that build models from those that use them, and a menu's groups; the bottom panel's
    tabs stay in view while its rows scroll.
  - The frame has named navigation regions, a skip link, headings, live counts and a keyboard focus ring; Reset,
    *Reset layout* and *Quit* ask first while the editing guard is on; the Glossary holds the design document's 26
    terms, and About is a dialog.
- **Fixed**:
  - A change to the 3D background reaches an open viewer at once (REV-203).
  - Text on the theme's accent, such as a chosen toggle or a badge, is readable on the dark theme.

## [0.6.0-alpha.14]

WP5.14: sweep planning and the walk's keying, Phase 5's fourteenth package; tag `v0.6.0-alpha.14` once merged
(§8.2.36 AL22; CODE_REVIEW_036's candidates 2 and 6; REV-220, REV-221). A sweep planned in Python resolves each
member once, and one walk keys the run, the upstream lookup and the forecast. No artefact key, golden, layering edge
or public name changes (VER-61, VER-62, VER-72). The
[plan](records/plans/phase-5/wp5.14-sweep-planning-and-the-walks-keying.md) records the work.

- **Changed**:
  - `pipeline/run.py` holds the one keying walk: `_Walk.keyed` builds a stage to compute its key without a
    workspace and `_Walk.stored` reads the store; `stored_upstream`, the forecast's `keyed_walk` and the run's
    substitution use them, and `pipeline/forecast.py` is gone (FR-27, FR-39).
  - `stored_upstream` keys a session's own stages as the walk does and takes a case already resolved
    (FR-27, VER-64).
  - `build_plan` takes the base case in memory, so `plan_sweep` writes its files once, into the store, with no
    staging directory (FR-39). `plan_sweep` refuses an axis value that names an input file by a relative path, as it
    refuses one in the case, since its members are resolved beside the store's copy (CODE_REVIEW_050).
- **Fixed**:
  - A sweep from `plan_sweep` resolves each member once to plan it and once beside its stored files, and its
    `forecast()` and `run()` read those members; `run_point` and the parent lookup take a member the plan holds
    rather than resolving it again (REV-221; FR-39, §5.3.4).
  - A plan moved to another directory resolves its members there, where it served members resolved beside the
    first (REV-221; FR-39).

## [0.6.0-alpha.13]

WP5.13: case and model files, Phase 5's thirteenth package; tag `v0.6.0-alpha.13` once merged (§8.2.36 AL22,
AL23; CODE_REVIEW_036's candidates 1 and 5; REV-217, REV-219). Reading and editing a case each happen in one place,
and nothing a user computes moves: no artefact key, golden, layering edge or public name changes (VER-61, VER-62,
VER-72). The [plan](records/plans/phase-5/wp5.13-case-and-model-files.md) records the work.

- **Changed**:
  - One case reader pair, `io/models.py:read_case` and `read_case_text`, resolves `models:` and `variables:`;
    `io/case.py`'s readers, which refused both, are gone, and §5.3.1 says so (FR-39; AL23).
  - `substitute(document, assignments, *, base)` rebases a relative input path beside the case in each branch, a
    model swap's included, so `Case.with_` substitutes once (FR-25).
  - `io/case_paths.py` holds the one input-path seam, `input_paths`, `rewrite_inputs` and `rebase_inputs`, in place
    of four (FR-25, FR-32).
  - `ModelFile.body` carries the checked body that `read_model_file` reads once; `split_case_layers` splits a case
    for the project, and `mapping_changes` skips the header and `models:` (FR-34, FR-39).
  - Asked to swap a model or set a variable a case does not have, the refusal says to write `models:` or
    `variables:` in the case file.
- **Fixed**:
  - A case writing an expression at a value a model owns, such as `bias_V: v` or an ion's `z`, imports into a
    project: the model holds the resolved number and the study the expression, where the import was refused
    (REV-233; FR-32, §5.3.5).

## [0.6.0-alpha.12]

WP5.12: the knowledge base and the guide, Phase 5's twelfth package; tag `v0.6.0-alpha.12` once merged (§8.2.36
AL13, AL15 to AL21; §8.2.37 AM13 to AM18; 163 of CODE_REVIEW_039's findings, AUD-07 among them; REV-226).
The knowledge base states what was measured and verified and points to the specification for each rule; the
guide says what v0.6 does. No case schema, public API or result changes. The
[plan](records/plans/phase-5/wp5.12-the-knowledge-base-and-the-guide.md) records the work.

- **Added**:
  - **REV-227**, the source checklist: the author's verdicts on the six findings that rest on the ESI or the
    COMSOL model report, each edit landed (AM16, AM18).
  - **REV-228** (the site's links from the registers to the plans, accepted for WP5.27), **REV-229** (three
    proposed checks, after v1.0), **REV-230** (the correction file's comments), **REV-231** (a comment in
    `structure/axis.py`) and **REV-232** (three statements the physics reviewer doubted), the last three open.
- **Changed**:
  - Every `[verified]` claim of `knowledge/` names its source; a thesis claim the thesis does not support as
    worded reads "(unverified)"; `.claude/scripts/audit/markers.py` skips code spans (AL19).
  - `knowledge/01` backs §4, which governs: its copies of §4's equations and correction forms point to §4, and
    its errata are numbered as §4.6's six rows. The sodium diffusivity cap at 5.3 M is 8.113 × 10⁻¹⁰ m² s⁻¹ from
    the governing coefficients (AM13).
  - The concepts of `knowledge/` state a rule once, in its clause, and keep their measurements; their history
    moves to the plans' records (AL15, AL17, AL18). `knowledge/06` points to §6; `knowledge/04` and `05` state
    the rulings as current; `knowledge/07` states the software stack as it is.
  - `knowledge/09` names the current's evaluation boundary, the cis reservoir boundary, from the paper's main
    text, and its report footnotes give section and page.
  - The guide states that protonation runs before stage 2 (AL13), and describes v0.6's commands, desktop page
    and physics models.
- **Fixed**: refusal messages and comments in `structure/` and `density/`, and two descriptions in
  `io/defaults.py`, cite §5.2's NOTEs on stages 1 and 2, where those rules moved in WP5.11 (REV-226); two
  comments in `physics/` point to the concept that holds their measurement (AUD-216, AUD-351).
- **Amended**: §4.6, PHY-11, VER-03's row, §5.2's radius-band NOTE, VER-54 and Appendix B. The SHALLs still
  number 517.

## [0.6.0-alpha.11]

WP5.11: the specification's text and the agent instructions, Phase 5's eleventh package; tag `v0.6.0-alpha.11` once
merged (§8.2.36 AL8 to AL12, AL14, AL16 to AL18, AL21; §8.2.37 AM1 to AM12; CODE_REVIEW_039's 148 findings of its
lists and AUD-67; REV-216, REV-222). The specification and the agents' instructions say what the program does and
state each rule once. No code, case schema, public API or result changes. The
[plan](records/plans/phase-5/wp5.11-the-specifications-text-and-the-agent-instructions.md) records the work.

- **Added**:
  - **§5.3.5, the project folder**, `specification/05-software-design/03-5-project-folder.md`, which takes the
    project's NOTE from §5.3.1.
  - **`.claude/workflow/author.md`**, the author's page: *The In brief* and *Putting a choice to the author*, read
    where a step writes an In brief or puts a choice to the author.
  - **REV-223 to REV-225**, accepted for Phase 6: PHY-07's density continuity is not assembled (NUM-04's NOTE),
    NUM-28's consistency terms omit the pore charge's force (NUM-28's NOTE), and three tolerances lack a derivation.
- **Changed**:
  - §5.1's diagram draws the stage registry's edges, the case stage first; §5.2's stage cells name each stage and
    its requirement, so the two stages numbered 7 read apart.
  - §5.3.1's example becomes two, a structure case and a case that takes a supplied mesh, each of which
    `nanopnp validate case` accepts; the stage behaviour its NOTEs held moves to §5.2's design notes.
  - Twelve passages of §4 and §6 follow the code a test pins (AM1); CON-05, CON-06, §5.4.1 and ADR-001 state that
    the weak forms are written once against NGSolve (AL9, AL12).
  - The specification's SHALLs number 517, from 526, each difference traced to a finding in the plan.
  - The agent instructions state each procedure once: the changelog-and-tag rule in `CONTRIBUTING.md`, the push
    gate's mechanics in `CLAUDE.md`'s *Commands*, the two-lane rule in §8.4.4; `/np-plan`'s pause sits in its
    skill file; `AGENTS.md` points to `CLAUDE.md` and imports nothing (AM9).
  - `/np-ship phase`'s close check accepts the review log's end states (AM4).
  - The Phase 5 plan keeps each merged package's title, merged line and live constraints; the narratives move to
    its record. `docs/project/modularity.md` is a dated report that points to the live measurements (AL8).
  - The cost of the work is stated in sessions, agent hours and the author's touches, measured by
    `.claude/scripts/usage.py` (AM10 to AM12, at this plan's review).
- **Fixed**: `tag.yml` refused every tag, reporting a missing changelog section that was there. Its check piped
  `git show` into `grep -q` under `pipefail`, so the match's early exit failed the pipeline; it now reads the
  changelog first and greps it.
- **Amended**: §1, §2, §3 (CON-05, CON-06), §4, §5.1 to §5.6, §6 (NUM-04, NUM-28), §7.1 to §7.6, §8.1, §8.3,
  §8.4.4, §8.4.6, §9, §10 and Appendices A and B.

## [0.6.0-alpha.10]

WP5.10: the written knowledge's tools and rules, Phase 5's tenth package; tag `v0.6.0-alpha.10` once merged
(`SPECIFICATION.md` VER-79; §8.2.36 AL3 to AL7, AL14, AL27, AL28; CODE_REVIEW_039's AUD-251 and AUD-382). Scripts and
checks keep the project's written record level with the tree: every decision on one page, the module table checked
against the code, every plan in its phase's folder. No case schema, public API or result changes. The
[plan](records/plans/phase-5/wp5.10-the-written-knowledges-tools-and-rules.md) records the work.

- **Added**:
  - **The decisions register**, `docs/project/decisions.md`, in the site's Project section: 1,259 rows, one per
    ruling, plan decision, review, modularity and workbench row, open item and knowledge-base ruling, each with its
    source, decider, date, package and where it holds now. `.claude/scripts/decisions.py` writes it and with
    `--check` compares it; the commit hook, the push gate and CI's documentation job run the check. Where each
    ruling holds now moves from the history index to `specification/history/holds-now.yaml`.
  - **The architecture page**, generated by `docs/scripts/architecture.py` beside the modularity measurements.
  - **VER-79** (`tests/tier1/test_written_architecture.py`): §5.1's module rows equal the subpackages, the decisions
    page equals what the script renders, and every ruling has one holds-now entry.
  - **Ruff's `C901` (complexity 15) and `PLR0913` (eight arguments)**, with a `noqa` on the 26 definitions over
    them; none is refactored.
  - **`.claude/scripts/links.py`**, which checks every relative link of the tracked Markdown, in CI's documentation
    job.
  - **A `justfile`**, run with `uv run just`, which `uv sync` installs with the development tools (`rust-just`): it
    lists and runs the documentation build with CI's checks, the record scripts, the tests, the push gate into a
    log and gmsh's libraries. No recipe commits or pushes.
  - **The automatic checkpoint**: with `NANOPNP_AUTO_CHECKPOINT=1` a compaction checkpoint of `/np-implement` goes
    on instead of ending the turn, and with `NANOPNP_AUTO_SHIP=1` its pause runs `/np-ship`;
    `.claude/hooks/checkpoint.sh` gives the saved prompt to the compaction Claude Code makes when the context fills,
    and to the context after it.
  - **The kept task list**: `/np-implement` builds the app's task list from the work items and rebuilds it from the
    plan's ticks after each compaction; the session-start hook reminds it.
  - **The trial of xenon and import-linter**, `knowledge/07-software-stack/25-complexity-and-import-contract-tools.md`:
    it recommends neither, and the adoption is the author's.
- **Changed**:
  - Every plan moves into its phase's folder, `docs/plans/phase-<n>/`, and the standalone briefs and reviews into
    `docs/plans/sessions/`, with every link and written path rewritten; `.claude/scripts/index_records.py` writes
    the plans index by folder.
  - WP5.01 to WP5.09's entries sit under their version headings, and `/np-ship`'s preflight greps the heading
    `tag.yml` reads.
  - The workflow core's *Gate and push* re-runs `decisions.py` and `index_records.py` before a commit that adds a
    decision, a plan or a review; the prose-only gate runs the decisions page's check.
- **Amended**: §5.1's NOTE, §7.1's NOTE, §7.2 (VER-79), §7.6's every-push row, §8.4.1, §8.4.4, §8.4.5 (six kept
  scripts), §11's table and Appendix A.

## [0.6.0-alpha.9] - 2026-11-08

WP5.09: the physics model, Phase 5's ninth package; tag `v0.6.0-alpha.9` once merged (`SPECIFICATION.md` FR-25, FR-32,
FR-39; §8.2.34 AJ2, AJ3, AJ5; §8.2.35 AK1 to AK3). The equations, the salt and the voltages become a model of their own,
which a study pairs with a molecule and a pore, so one physics serves many pores and a pore many salts. No key, golden
number or case written inline changes (VER-62). The [plan](records/plans/phase-5/wp5.09-the-physics-model.md) records the work.

- **Added**:
  - **The physics model** (`nanopnp/physics-model/v0.6`), named by `models.physics`. It owns `physics`, `electrolyte`,
    `boundary_conditions`, `numerics.elements`, `numerics.stabilisation` and `numerics.wall_distance`; the continuum
    model keeps the geometry, the region and the mesh, and the study the Newton, continuation and linear-solver settings.
    A sweep may range over `models.physics`, and the manifest's input files gain the role `models.physics`.
  - **Exposed values**: each model lists the values a study shows first, each with its name, case path, unit, range and
    default (`ModelFile.exposed`, `ExposedValue`). Each kind has a default list (the salt and the bias for physics, the pH
    for a molecule, the mesh's size scale for a pore), and a file's `exposes:` list replaces it. `exposes:` keys nothing.
  - **The project**: `models/physics/`; a case imports split into three models and a study. The frame's rail lists
    *Physics models*, and the changed list covers them.
- **Changed**:
  - A continuum model holding a key the physics model now owns is refused, naming the key and the model it belongs
    to. A model file written since WP5.05 with the salt or the bias in a continuum model moves those keys to a
    physics model by hand; no release holds the format, so there is no migration.
  - A continuum model's `wall_h_nm: auto` follows the paired physics model's concentration, so a stronger salt can build
    a new mesh, as the sweep's forecast already warns; `numerics.mesh.wall_for_concentration_M` pins it (AK2).
- **Amended**: §5.3.1's NOTE on `models:` and the project NOTE, §5.3.2's model row, §5.3.3's inputs group, and the
  Appendix A rows of FR-32 and FR-39.

Outside the package sequence: the workflow also runs on the GitHub Copilot app (§8.2.25, §8.2.26;
the plan, `docs/plans/sessions/copilot-host.md` at the git tag `copilot-host`). No `src/`, `tests/`,
schema or public API changes.

- **Added**: `.claude/workflow/hosts.md` and `hosts/copilot.md` (each Claude Code tool's Copilot
  substitute), `.github/copilot-instructions.md`, `.github/hooks/nanopnp.json`, `.githooks/pre-push`
  with `gate.sh check-push`; REV-166 to REV-168, the probes still to run.
- **Changed**: `gate.sh` refuses with one exit-0 structured denial on both hosts and refuses a string
  payload's push (§8.2.26 AB1); `format.sh`, `session-start.sh` and `adapter.sh` take Copilot's shapes.

## [0.6.0-alpha.8] - 2026-11-05

WP5.08: the frame and the project folder, Phase 5's eighth package; tag `v0.6.0-alpha.8` once merged
(`SPECIFICATION.md` FR-31, FR-32, FR-34, FR-35, QR-16, VER-64, VER-78; §8.2.17 S11, S12; §8.2.18 T2, T8; §8.2.31 AG1; §8.2.33 AI1,
AI9 to AI14; REV-32, REV-52, MOD-13). The workbench gets its document, a project folder of plain files, and its window, a frame
with menus, a palette, the four suites, the queue, the changed and problem lists and the settings. **`nanopnp gui` takes a
project, not a case**: it opens a folder, creates one in a missing or empty folder, and with none opens the last project. The
[plan](records/plans/phase-5/wp5.08-the-frame-and-the-project-folder.md) records the work.

- **Added**:
  - **The project** (`nanopnp.Project`, `nanopnp/project/v0.6`): `nanopnp-project.yaml` with the item index, the open items,
    the current item and each suite's layout, beside `models/`, `studies/`, `comparisons/`, `inputs/`, `runs/`, `sweeps/` and
    `store/`. A case file imports split into its two models and its study and computes exactly what it did (every key but the
    first is the original's); a case that names model files brings them along, a different file of a taken name stored as
    `<name>-2`. Each input is copied in or linked where it lies, and `embed` copies a linked one in later. A project exports as
    a portable copy of readable files, the store only on request.
  - **The changed list and the problems list**: `Project.changes` gives each value away from its default and each study override
    with a reset each; `Project.problems` gives each missing file, mismatched name and item refused on loading, with its suite.
  - **The frame**: title bar with File, View and Help menus, the changed count and the palette; the four suites in the activity
    bar; the project rail; the bottom panel with queue, log, changed values and problems; the status bar. One command registry
    feeds the menus, the palette (`Ctrl+K`, `F1`) and the shortcuts, each rebindable; a chord bound twice, a chord the browser
    keeps and a chord without a modifier are refused. The key listener runs in the page, the command on the server.
  - **The settings**: theme (system, light, dark or your own, a plain file per user naming its base and the colours it changes),
    density, spacing (`tight` is new in `tokens.css`), the 3D view's background and the shortcuts, per user under `NANOPNP_CONFIG`.
    A theme you make sets its own contrast; the shipped ones are measured.
  - **The command line**: `nanopnp project new|import [--link]|embed|export [--with-store]` and `nanopnp store prune [--remove]`,
    which lists the entries an older release wrote with their count and size. `cli/` is split into a module per command family.
- **Changed**: `nanopnp gui` takes a project folder where it took a case; the four `--state` fixtures boot as projects. The `home`
  screen is gone: `/` goes to the current suite, and the stage badges and the charge screen's link are on the Study suite. The
  3D view reads its background from the `--canvas-3d` token. `Store(root, runs=, sweeps=)` and `run_directory(..., upto=)` keep
  every default path; VER-62's keys and walks do not move.
- **Fixed**: REV-32, REV-52 and MOD-13's command-line part. `ContributesDeviations` joins `SolveReporting` and `Forecastable` as
  an optional member the walk tests by `isinstance`.
- **Amended**: NOTEs on FR-32 (§5.3.1), the older entries of a store (§5.3.2) and the optional members of a stage (§5.5); VER-64
  and VER-78; the Appendix A rows of FR-31, FR-32, FR-34, FR-35 and QR-16; the design document's folder.
- **Open items**: REV-202 to REV-205, from the screen review: the problems list leads to a suite and not yet to a field (WP5.16 to WP5.19),
  the frame's accessibility and layout limits (WP5.26), the settings' guards and the changed list's units (WP5.16), and the Study
  page's fixture names and the charge screen's colour bar (WP5.19).

## [0.6.0-alpha.7] - 2026-11-04

WP5.07: variables and the rebuild forecast, Phase 5's seventh package; tag `v0.6.0-alpha.7` once merged
(`SPECIFICATION.md` FR-39, FR-24, FR-25, FR-27, IF-03, VER-24, VER-64, VER-72; §8.2.19 U4, §8.2.31 AG2 to AG5; REV-139). A
case can name values with their units and write any number as an expression of them, and a sweep says before it runs which
stages each swept value rebuilds. The [plan](records/plans/phase-5/wp5.07-variables-and-the-rebuild-forecast.md) records the work.

- **Added**:
  - **`variables:`** in the case (`nanopnp/case/v0.6` is unchanged): a name is `{value, unit}` or `{expression, unit}`, and
    a string at a numeric field is an expression. `io/variables.py` parses it from Python's syntax tree against a whitelist
    (numbers, names, `+ - * /`, `**`, six functions), so no code runs. A field's unit comes from its name's suffix; a
    value of the same dimension is converted exactly, in fractions, and one of another dimension is refused at the field.
  - **The dependency `pint`** (`>=0.25.3,<0.26`; BSD-3-Clause, pure Python), imported on first use (VER-72).
  - **Keys by resolved values**: `L: 2*a` with `a` = 2 nm shares every key with `L: 4`. The variables as written stay
    in the run's `case.yaml` and in the manifest's inputs group, which gains `variables` only for a case that has some.
    `Case.variables` and `Case.expressions` give them.
  - **A sweep axis over `variables.<name>`**: it moves every field the variable reaches, and the warm-start barriers and
    wall-size warnings read it as those fields.
  - **The forecast**: `sweep.forecast.forecast(plan, store=...)`, `Sweep.forecast()` and `Forecast`, built on
    `pipeline.forecast.keyed_walk`, which keys each stage without running one. `core.stages.NotBuilt` and the optional
    `Forecastable` protocol (`forecast_parameters`) let a stage be identified before its upstream exists; the mesh
    provides it. `run_plan` logs the warnings and `nanopnp sweep plan` prints a `forecast` line, also in `--json`, with
    `forecast_unavailable` giving the reason where it cannot be made. `Session.own_stages` gives a Session's registered
    stages. A plan records the variables as written and refuses a base case that moved them, and resolves each member once.
  - **The case JSON Schema** declares `variables:` and admits a string at each numeric field (VER-76).
- **Changed**: the region and solve stages key without reading an upstream payload they discard. No key moves
  (VER-62 unchanged at zero drift).
- **Fixed**: REV-139, REV-198 to REV-201. **Amended**: §5.3.1's NOTE on `variables:`, §5.3.3's inputs group, §5.3.4's axis over a variable
  and the forecast, §5.5's NOTE on the rebuild forecast, VER-72's list of deferred libraries, and the Appendix A rows of
  FR-39 and IF-03.
- **Open items**: REV-197, rectification does not pair a bias set through a variable (WP5.19).

## [0.6.0-alpha.6] - 2026-11-04

WP5.06: outputs and steric models as registries, Phase 5's sixth package; tag `v0.6.0-alpha.6` once merged
(`SPECIFICATION.md` MOD-09, FR-23, QR-04, PHY-05, PHY-22, VER-56; §8.2.18 T4, §8.2.28 AD5, §8.2.32 AH1). A new quantity of
interest, or a second way of modelling crowded ions, is one registration and needs no edit of the case schema, the
extraction stage or a physics model. The [plan](records/plans/phase-5/wp5.06-outputs-and-steric-registries.md) records the work.

- **Added**:
  - **`post/outputs.py`**: `register_output(name, *, needs, extract, parameters, export, refusal)`, `registered_outputs()`,
    `output(name)` and `provided(declaration)`. The six shipped words register there. An output's `needs` is a subset of
    `{"transport", "flow"}`, read from a model's declaration; a model provides every output whose need it meets, so the
    shipped models provide what they did before. An unregistered word is refused when the case is loaded, naming the
    registered outputs.
  - **`physics/steric.py`**: `register_steric_model(name, form)`, `registered_steric_models()` and `steric_form(name)`.
    `borukhov` (PHY-05) is registered; `none` stays the off value. Another registered name is a deviation, and its
    name enters the solve key as `electrolyte.steric_model`.
  - **`numerics/measures.py`**: `has_boundary` and `require_boundary`, one check that a named boundary exists, now used
    by the wall distance, the indicator, the reaction flux and the force extension.
- **Changed**:
  - Stage 11 builds one `Extraction` and calls each selected output's `extract`; `QoIArtefact` takes
    `output_parameters` in place of `extension_shell_nm`. The stage-11 key parameters are the same dictionary.
  - `electrolyte.corrections.steric.model` is any registered name, not `borukhov` alone. No key, golden number or case
    document of the shipped registries changes (VER-62).
  - **Removed**: `ModelDeclaration.quantities` (F4), `io/case.py:OUTPUTS` and `STERIC_MODELS`.
  - **Amended**: §5.5's registry sentence and a NOTE on the steric model, §5.4.3 and §5.3.1's NOTEs and VER-56 (AH1).
  - **Open items**: MOD-09 is `fixed`. REV-171's seam part is done; its cost items stay in Phase 6.

## [0.6.0-alpha.5] - 2026-11-04

WP5.05: named models and study overrides in the case, Phase 5's fifth package; tag `v0.6.0-alpha.5` once merged
(`SPECIFICATION.md` FR-39, IF-03; §8.2.18 T2, §8.2.31 AG4, AG12, AG13; REV-62). A case can name a molecular model
and a continuum model, each kept in its own file, and so become a study; the study may override any value of
them, and resolves to the one complete case its run writes. The [plan](records/plans/phase-5/wp5.05-named-models-and-study-overrides.md)
records the work.

- **Added**:
  - **`models:`**: `{molecular: <path>, continuum: <path>}`, at least one. A model file holds `schema`
    (`nanopnp/molecular-model/v0.6` or `nanopnp/continuum-model/v0.6`), `name` and only the keys its kind owns
    (`nanopnp.io.models.OWNERS`; the longest dotted prefix decides, and every other key is the study's). A model
    names no model, and a relative path is read beside the file that names it. The study is merged over the molecular
    model and then the continuum model; the models and the study's own keys must validate alone, or the model is
    refused naming its file, and a problem line carries `[from <file>]`.
  - **Overrides**: a value the study sets in a model's keys that differs from the model's. `Case.overrides` maps each
    path to the model's value and the study's, is recomputed on every edit and survives `with_` and sweeps, and
    `Case.dumps(study=True)` writes the study as written.
  - **A sweep over models**: an axis over `models.molecular` or `models.continuum` resolves the study again at each
    point, under its own values and overrides. Each value is its own warm-start root, the plan lists the model files,
    and the API sweep writes the study form as its base file.
  - **`inputs.mesh.artefact`** (REV-62): the 64-character store hash of a stage-6 mesh artefact. The mesh stage takes
    the store and returns the stored artefact unchanged, so a stored mesh keeps its hash. A hash the store does not
    hold is refused naming the hash and the store's root; `format` and `groups` beside it are refused.
  - **Manifest**: `inputs.files` gains the roles `models.molecular` and `models.continuum`, and `inputs.overrides`
    (`{path: {model, study}}`) appears when the case names a model.
  - **FR-39** (Tier 1 and 2): a study resolves to its case written inline and shares its keys; it reuses every stage
    its twin built; an override moves only the stages that read it; a run records its model files and overrides; a
    sweep over models resolves each member; every case leaf has one owner.
- **Changed**:
  - `models` is left out of every dump, hash and equality of a case, so a study equals and keys as its resolved case
    and a case without `models` keeps every key. A reader that does not resolve models (`read_case`) refuses a
    document carrying `models:`; `Case.load` and `pipeline.case.load_case` resolve them.
  - `inputs.mesh.artefact` is a `stage` leaf of the case (VER-71).
  - **Amended**: FR-39 (AG12, AG13) and its Appendix A row, IF-03's Appendix A row, §5.3.1's NOTEs on `models:` and
    on `inputs:`, §5.3.2's format table, §5.3.3's inputs group, §5.3.4, §5.2's stage-6 row, the workbench design's
    WB-16 row and *Override* entry, and the case-file reference's prose on `models:` and `inputs`.
  - **Open items**: REV-62 is `fixed`. REV-186 is open: a stored mesh beside `structure:` stays refused.

## [0.6.0-alpha.4] - 2026-11-03

WP5.04: the charge mutator's library step, Phase 5's fourth package; tag `v0.6.0-alpha.4` once merged
(`SPECIFICATION.md` FR-38, PHY-16 step 3; §8.2.17 S4, §8.2.19 U6, §8.2.31 AG9 to AG11). A case's
`charge.edits` pins a residue's protonation state, changes its charge by an integer on the titratable group,
or scales its radii; the result is a variant table kept beside its parent, with a `variant_of` record and no
deviation. The [plan](records/plans/phase-5/wp5.04-the-charge-mutators-library-step.md) records the work.

- **Added**:
  - **`charge.edits`**: each entry is a `residue` (`ASP 21`, `HIS 292A`) and one of `state` (`charged` or
    `neutral`; ASP, GLU and HIS under CHARMM), `charge_change_e` (a non-zero integer, spread evenly over
    PROPKA's charge-centre atoms of the residue, `data/charge/titratable_groups.yaml`) and `radius_scale`
    (every atom radius of the residue, hydrogens included). Each applies on every chain and frame. A state is
    pinned by wrapping PDB2PQR's `apply_pka_values` for the call, and a gate refuses a frame whose pinned residue
    does not hold it.
  - **`charge.protonation.variant_of`** in the manifest: the parent's protonation key, the edits, each residue
    that differs (charges before and after, atoms added and removed, largest radius change and displacement)
    and `Q_net` of both. The protonation artefact's payload gains `parent`, the unedited table.
  - **FR-38** (Tier 1): a pinned state holds and changes that residue alone; a charge change moves the
    projected charge by that residue alone; a radius scale moves stage 2's widths and the grid; every key is
    unchanged without edits; the titratable-groups file equals PROPKA's configuration; a charge edit keeps
    the parent's density key and a radius edit moves it; a radius edit scales stage 4's probe as it scales
    stage 2's widths.
- **Changed**:
  - Stage 2 under `protonated` multiplies the CHARMM radii by the table's radius scales; under `as_loaded` its
    key and map do not move. Stage 4's probe-radius profile scales the same atoms by the same factors, and
    its key carries the radius edits. Stage 2 keys on the protonation key with its charge edits dropped, so a
    charge variant reuses its parent's density, contour and mesh. A charge or radius edit reuses the parent's stored frames; a state edit
    protonates again with the residue pinned.
  - **Amended**: FR-38 (AG9 to AG11), PHY-16 step 3's NOTE on `charge.edits`, §5.2's stage 2 and 7 rows and the
    stage-7 note, §5.3.1's NOTE on `charge.edits`, §5.3.3's charge group, and Appendix A's FR-38 row.
  - **Knowledge**: `knowledge/07-software-stack/23-pinning-a-protonation-state-through-apply-pka-values.md`.
  - **Fixed**: REV-184 (stage 4's probe-radius gate ignored a radius scale) and REV-185 (a charge-only edit
    remeshed), both from the package's review ([code review 029](records/code_reviews/CODE_REVIEW_029.md)).

## [0.6.0-alpha.3] - 2026-11-03

WP5.03: protonation before the density, Phase 5's third package; tag `v0.6.0-alpha.3` once merged
(`SPECIFICATION.md` §8.2.19 U2, §8.2.31 AG8; REV-135). Stage 7's protonation walks before stage 2, and stage 2
smears the protonated atoms of every frame, hydrogens included, so a protonation state moves the density, the
contour and the mesh. The [plan](records/plans/phase-5/wp5.03-protonation-before-the-density.md) records the work.

- **Added**:
  - **`geometry.density.atoms`**: `protonated` (the default) or `as_loaded`, the reference's way. It is a switch away from
    the validated default, so the manifest lists it. Each protonated atom takes its CHARMM radius through its
    residue's state patch (`resolve_protonated_radii`), as PDB2PQR does; a disulfide's `1CB`, `1SG`, `2SG` and
    `2CB` take the set's `DISU` entries. `protonated` beside a produced protonation
    under a force field other than CHARMM is refused, naming both keys.
  - **VER-49** (Tier 1): a changed protonation state moves the density; the protonated radii equal PDB2PQR's on the
    2WCD fragment at pH 2 and 8; the ragged-frame deposit keeps the uniform arithmetic.
- **Changed**:
  - **The case schema is `nanopnp/case/v0.6`.** A `v0.5` document is refused, the message naming the migration: declare
    `nanopnp/case/v0.6`, and a case with `structure:` that keeps v0.5's density adds `geometry.density.atoms: as_loaded`.
  - The walk order is `structure`, `protonation`, `density`, …; a walk to stage 2 under `as_loaded` does not protonate.
    The stage 2 key under `as_loaded` is unchanged. `ProtonationTable` lives in `structure/protonated.py`.
  - Examples 06 and 07 take the default. Example 07's VER-62 walk is re-pinned: conductance 0.9734 nS → 0.9598 nS
    (−1.40 %), transport number 0.5428 → 0.5421, on 6059 elements against 6223. `2wcd-charged`, `2wcd-shell`, VAL-05,
    VAL-06 and the Tier 3 cases set `as_loaded` and do not move.
  - **Amended**: PHY-16 and its NOTE, FR-04, §5.2's stage 2 and 7 rows, and §5.3.1's NOTEs on `inputs:` and
    `geometry.density`.
  - **Open items**: REV-135 is `fixed`.

## [0.6.0-alpha.2] - 2026-11-03

WP5.02: the framework spike and the visual-feedback workflow, Phase 5's second package; tag `v0.6.0-alpha.2`
once merged (`SPECIFICATION.md` §8.2.30 AF1 to AF4). The hard screen was built in NiceGUI and in React over one
server and measured; the author ruled NiceGUI, and both trial builds left the tree, their report kept in
[docs/design/spike/report.md](records/design/spike/report.md). The [plan](records/plans/phase-5/wp5.02-framework-spike.md)
records the work.

- **Added**:
  - **`nanopnp gui`**: serves the browser workbench on `127.0.0.1` with `[case]`, `--state`, `--port`,
    `--no-browser`, `--dev` (reload on a change) and the common flags (`--json` writes the ready line as
    `{"ready": <url>}`). It prints one `nanopnp-gui ready <url>` line, refuses a
    foreign `Host` and a request without the launch token or its cookie, and stops when its standard input
    closes or on SIGINT or SIGTERM (ADR-004's NOTEs). It needs the `gui` extra, which gains fastapi, uvicorn and
    nicegui.
  - **The first screens** under `nanopnp.gui.web`: a screen registry, the fixture states `empty`,
    `charged-tube`, `uncharged` (a charge with no structure behind it) and `refused`, the link between a residue and its charge on the pore map in both directions,
    and Mol* served unmodified (MIT, with its notice).
  - **VER-78** (Tier 1): every state loads every screen with its controls and no console error, and the server
    keeps its contract. `gate.sh run` and CI's tier-1 leg require a browser (`NANOPNP_REQUIRE_BROWSER=1`).
  - **`/np-gui render shell`** and the non-text contrast measure of WCAG 2.2 1.4.11 in `shoot.cjs`.
  - **Notes** on CON-08 and CON-11 for the browser shell; the renderer table in `docs/design/workbench.md`.

- **Changed**:
  - The light theme's `--control-edge` is `#7c8290`, 3.2:1 on a selected row (REV-143).
  - `write_charged_tube` and its constants live in `nanopnp.validation.charged_tube`.
  - The `structure` extra asks for `pdb2pqr>=3.8`, and the PQR reader accepts 3.8's `NTER` and `CTER` terminal patches. 3.8 does not pin `docutils`, so `structure` and `gui` install together with `pip` (REV-175).
  - **Open items**: REV-137, REV-138, REV-141, REV-143, REV-174, REV-175 and REV-176 are `fixed`; the study's mockups stay as dated evidence (REV-176).

WP5.01: the workbench design study, Phase 5's first package, in the second lane beside Phase 4. It
merges before `v0.5.0` and takes no tag, so its entry waits here (`SPECIFICATION.md` §8.2.17 S15,
S19). It critiques the Qt shell, holds a design round with the author, draws the areas as choice
panels and two whole-workbench mockups, and writes the design document and its requirements. No
`src/`, `tests/`, case schema or public API changes (S1). The
[plan](records/plans/phase-5/wp5.01-workbench-design-study.md) records the work.

### Added

- **`/np-gui` with five levels**: `render`, `review`, `publish`, `collect` and `grill`; the
  `gui-reviewer` agent; and the scripts `.claude/scripts/gui/shoot.cjs` and `capture_qt.py`
  (§8.2.17 S22).
- **The design document** `docs/design/workbench.md`, on the documentation site. It gives the Qt
  shell's capability list and critique, four suites in a project (Molecular, Continuum, Study,
  Analysis), the look and feel with its tokens in `docs/design/tokens.css`, the tools, the four live
  links, the project folder, the guided route, the later tools, and the decision log WB-01 to WB-32.
- **The concept boards, style tile, choice panels and mockups A and B** under `docs/design/`, with
  their generators and review records. Mockup A is chosen and revised.
- **`SPECIFICATION.md`**: FR-31 to FR-43 and QR-16; the browser shell's restatements of P3, IF-09,
  QR-10, CON-09, the packaging NOTE of ADR-004, RSK-13, VER-43, VER-44, VER-55 and VER-60, each a
  NOTE that replaces its clause when Qt leaves (S17); and the rulings of §8.2.18 on the inherited
  review rows.
- **Open items** REV-134 to REV-139 and REV-141, ruled in §8.2.19: REV-134 carried until Qt leaves;
  protonation to move before the density, the protonated density the validated default (REV-135, a NOTE
  beside PHY-16); REV-136 and the sweep's design round to `/np-plan amend 5`; REV-137, REV-138 and
  REV-141 to WP5.02. REV-140 was raised and fixed in the same package. The review raised REV-142, fixed by
  restoring the charge and radius edits to FR-38 (U6), and REV-143, the control edge's contrast, to WP5.02 (U7).

## [0.5.0] - 2026-11-02

**Phase 4, polish and user testing.** The architecture's modularity was measured, and its findings were
fixed or ruled. The subpackages no longer form an import cycle (the `top` relation, one component of ten
subpackages at `v0.4.0`, has none), the backend is a registry, and the stages describe themselves. The case
file's schema is `nanopnp/case/v0.5`, the Python interface is a `Case` and a `Session`, the figures and six
notebooks stand on one plotting layer, and the command line was read by a person who ran five scripted
sessions. The specification is a bundle, the knowledge base is an Open Knowledge Format bundle, the tests keep
only what can fail silently, and the development loop is one commit hook and one push gate. The review register
holds 173 rows; 129 are `fixed` and the others each carry a ruling that names their owner. No computed number
moved beyond the bounds the number-stability golden records (VER-62), which holds on Linux, macOS and Windows.
The end-of-phase report, with every number measured again on the close's own tree, is in
[docs/plans/phase-4/phase-4-polish-and-user-testing.md](records/plans/phase-4/phase-4-polish-and-user-testing.md).

The release gathers 26 work packages. Package WP(34+N) is `v0.5.0-alpha.N`; the close is described here and
tagged `v0.5.0` alone (§8.2.5 E5, §8.2.7 G11):

- WP35, the modularity exploration (`v0.5.0-alpha.1`);
- WP36, the stage protocol and the walk (`alpha.2`);
- WP37, the cycle cuts, the exit codes and the backend guard (`alpha.3`);
- WP38, the `io` split (`alpha.4`);
- WP39, the backend registries (`alpha.5`);
- WP40, the stale refusals (`alpha.6`);
- WP41, the accuracy fixes (`alpha.7`);
- WP42, the verification checks and the case schema `v0.5` (`alpha.8`);
- WP43, the development loop (`alpha.9`);
- WP44, the loop simplified (`alpha.10`);
- WP45, the prose strip (`alpha.11`);
- WP46, the small fixes (`alpha.12`);
- WP47, the knowledge base as an OKF bundle (`alpha.13`);
- WP48, the bundle backfilled and the pending ledger closed (`alpha.14`);
- WP49, the cost study (`alpha.15`);
- WP50, the test scope (`alpha.16`);
- WP51, the plotting library and the notebooks (`alpha.17`);
- WP52, the documents: the specification and the plans split (`alpha.18`);
- WP53, the workflow: three commands with levels (`alpha.19`);
- WP54, the notebooks and figures revised (`alpha.20`);
- WP55, the user-testing protocol (`alpha.21`);
- WP56, the command line read by a person (`alpha.22`);
- WP57, an idealised pore as geometry, and the Python interface rebuilt on a `Case` and a `Session` (`alpha.23`);
- WP58, documentation increment 4 (`alpha.24`);
- WP59, the architecture review's fixes (`alpha.25`);
- WP60, the close, described here and tagged `v0.5.0` alone.

WP5.01, the workbench design study of Phase 5, merged in the second lane before this release. It takes no tag,
and its entry waits under `[Unreleased]` (§8.4.1).

### Added

- **The close's own measurements** (WP60; §8.2.9 I3, §8.2.12 M2): the cost study re-run on a clean tree, the
  report's numbers measured again, and the release named. No share is over its threshold: stage 1 projects to
  1.15 GB at 1,000 frames (limit 4 GB), building forms is at most 0.69 % of stage 10 (limit 5 %), and store IO
  is at most 0.84 % of a cold walk (limit 10 %) (REV-116).
- **`SPECIFICATION.md` §8.2.29 AE5**: the source's prose share at the close, 11.9 % of `src/nanopnp`
  and 2.7 % of `tests/`, is accepted as measured.

### Changed

- **The workflow prose is plainer** (WP60; §8.2.27 AC6). `CLAUDE.md`, `.claude/workflow/core.md` and the
  `np-*` skills use shorter sentences (mean 14.3 to 11.6 words) and state each repeated rule once, in its owner.
  Every normative rule and word cap is kept. The steward skill and the Copilot host map follow at the author's call
  (mean 16.4 to 10.4 words; sentences over 25 words 20 to 3), with every heading, number, identifier and command kept.
- The two findings logs, `docs/project/modularity-findings.md` and `docs/user-testing/findings.md`, read
  `closed`: every row is terminal. The ruling index has no `open:` marker for a package of Phase 4.
- WP33's test-duration targets are retired (REV-47). §7.6's NOTE on the loop's timings replaces them, and the
  close reports the measured durations.

### Fixed

- **The cost study's quick-start leg** (REV-116) walks `examples/01-quickstart/quickstart.case.yaml`. It meshed with
  a command that WP57 removed, so the leg failed; the record in `docs/project/cost-study.json` was re-run on a clean
  tree and shows `dirty: false`.

### Breaks and their migration

Each break of `v0.5.0-alpha.1` to `alpha.25`: what broke, the migration, and the pre-release that broke it. A
case file written for a release before this one first takes the schema change at the head of the list.

**The case file**

- **The schema identifier.** `nanopnp/case/v1` and `v2` are retired. Write `schema: nanopnp/case/v0.5`
  (`alpha.8`).
- **Unread leaves.** A model refuses a leaf it does not read when the leaf is set away from its default. For
  `pb`, `pb-linear` and `poisson`, omit the fluid and correction blocks; for `pnp`, omit the viscosity and
  density blocks and leave `variable_density` and `inertia` `false` (`alpha.8`).
- **Two settings that were recorded and never applied.** `physics.variable_density: false` beside a density
  correction with no varying fit, and `physics.dielectric_gradient_forces: true` beside a permittivity
  correction with no concentration fit, are refused. Remove the setting or the correction (`alpha.8`).
- **The inf-sup check** runs only when the model reads `numerics.elements.u` and `physics.flow` is true. A case
  that set an element pair for a model without flow now loads (`alpha.8`). `load_case` refuses an
  inf-sup-unstable pair, an unregistered model, stabilisation mode or linear solver when it loads the case, not
  when it resolves it. Choose a stable pair or a registered name (`alpha.4`).
- **`inputs.mesh: artefact:`** is refused when the case is resolved, so `nanopnp validate case` exits 3 on it.
  Supply the mesh as a file (`alpha.6`).
- **The JSON schema of `numerics.mesh.backend`, `numerics.linear.solver` and `numerics.stabilisation`** is a
  string, not an enumeration. Every valid document stays valid; a name that no registry holds is refused when the
  case is checked (`alpha.5`).
- **A mesher setting that names a shared entry** (`backend`, `wall`, `table`, `grading`, `gate`, `exclusion`) is
  refused, not merged over. Rename the setting (`alpha.5`).
- **A relative path in a case** is read beside the case file, not against the working directory. A case written
  for another working directory needs its paths made relative to the file (`alpha.23`). A relative path in
  `Case.load` was first made absolute against the file (`alpha.20`).
- **Inputs now refused.** A trajectory with no frame, a second Cα at one residue, a chain split across the periodic
  box (consecutive Cα over 1.0 nm apart) and a density map whose spacing lies outside 0.025 to 0.05 nm (it is
  written in ångströms) are refused, naming the file, residue or chain. Repair the input (`alpha.12`).
- **Two correction files of one file name** are refused, not keyed as one. Rename one (`alpha.23`).
- **`default_ladder`** refuses a Dirichlet wall potential and a wall surface charge together, two models of one
  wall. Choose one (`alpha.23`).

**The numbers**

- **A supplied fixed-charge field** is assembled at order 8. The golden moves within the bounds it records
  (2.9 × 10⁻⁵ on `example-02-epnpns`, 1.1 × 10⁻⁵ on `example-03-charged`). Solve the case again; no case
  file changes (`alpha.7`).
- **Newton stops on per-field relative updates** or an absolute residual floor of 10⁻¹², not on the relative
  residual alone. The golden moves by 1.6 × 10⁻⁶ at most (`2wcd-charged`). Solve the case again (`alpha.7`).
- **Stage 10's key** carries `algorithm_revision` and the Newton record's `field_floor_ratio`, and a supplied
  charge field's artefact carries its `quadrature_order`. A solution stored by an earlier build misses and is
  solved again (`alpha.8`).
- **Stage 6's key** leaves the Debye length out, and the charge-grid key names `lattice_record`. Stored stage-6
  keys change once, so an existing store meshes again once, and stored charge grids are deposited again once
  (`alpha.12`).
- **A non-finite Newton trial residual** is no longer a forced step. The damping is cut; at the minimum the solve
  restores the iterate and raises `NewtonDivergenceError`, naming the residual, the iteration and the damping.
  Read the error and lower the bias step or change the ladder (`alpha.25`).
- **The solve writes `newton_history.json`.** An artefact stored before `alpha.17` lacks it and draws "history not
  recorded". Solve the case again to record it (`alpha.17`).

**The Python interface**

- **The public names `run_document`, `resolve`, `load_case`, `loads_case`, `dump_case`, `dumps_case`,
  `CaseDocument`, `plan_from_document`, `run_plan`, `Stage` and `registered_stages` are gone from
  `nanopnp.PUBLIC`.** Build a case with `Case.load`, `Case.loads` or `Case.cylinder` and run it with
  `Session(store).run(case)`. The functions stay in their modules (`alpha.23`).
- **`mesh_cylinder`**, public since `alpha.20`, is gone with `nanopnp mesh cylinder`. Declare the pore
  (`geometry.pore`, `numerics.mesh`) in the case, and stage 6 meshes it (`alpha.23`).
- **`run_case`** is gone. Use `Session(store).run(Case.load(path), upto=..., only=...)`; the hooks are arguments of
  `run` (`alpha.23`).
- **`Case.cylinder(..., store=...)`, `Case.run` and the `"debye"` wall** are gone. Build the case, then run it with
  a `Session`; `wall_h_nm` is a number or `"auto"` (`alpha.23`).
- **`nanopnp.sweep.sweep`** is gone. Use `session.sweep(case, axis=..., values=...)`, which returns a
  `SweepResult` (`alpha.23`).
- **`nanopnp.pipeline.reproduce`** moved to `nanopnp.api.reproduce.reproduce` (`alpha.23`).
- **The `check_routes` stage option and `QoIStage.deviations`** are gone: NUM-26's cross-check of the two current
  routes always runs (`alpha.23`).
- **`SolveHook` gains `rung_solved(name, seconds, iterations)`.** An implementation adds the method; a no-op is
  enough (`alpha.23`).
- **`SolutionFields` and `solution_fields`** moved to `nanopnp.post.export` (`alpha.20`).
- **A stage written outside the package defines `key(inputs)`.** A `StageDescription` built by hand gives its six
  new keyword-only fields (`takes_workspace`, `takes_store`, `key_is_artefact`, `weight`, `needs_section`,
  `optional_inputs`). `register()` refuses an input that is neither `case_path` nor an earlier stage, a weight that
  is not finite and positive, and an optional input that is not one of the stage's inputs (`alpha.2`).
- **The walk runs stages in registration order**, read by `walk_order()`. A stage registered later is walked after
  the built-in ones (`alpha.2`).
- **A stage that writes a payload and is built without `workspace=`** raises `MissingWorkspaceError`; a workspace
  that already holds files raises `WorkspaceInUseError`. Pass an empty directory, or `overwrite_workspace=True`
  (`alpha.12`).
- **`StageInputs(case=...)` is `StageInputs(resolved=...)`**, a `ResolvedCase` that the assembler builds once.
  `solve.state.restore` takes `resolved=` (`alpha.4`).
- **`ResolvedCase.physics_model()` and `.model_declaration()`** are removed. Read the fields `declaration` and
  `essential_boundaries`, and build the model with `physics.models.case_model(resolved)` (`alpha.4`).
- **`pipeline.run.stored_upstream`** takes `feeding=`, the stage whose inputs it gathers (`alpha.4`).
- **The models' `fixed_charge`** is a `FixedCharge`, a density with its integration rule, and
  `fixed_charge_rule_order` is gone from the models and from `default_ladder`. A bare density raises `TypeError`
  (`alpha.8`).
- **`LadderResult.stabilisation*`** and the per-rung records raise `ValueError` on a missing or non-mapping entry,
  and the electrostatic models record stabilisation `none` (`alpha.7`).
- **`resolve_wall_size` and `case_debye_length_nm`** take the keyword `permittivity_0` (`alpha.3`).
- **`Session.open`** reads a run's artefacts from the store its record names, unless the session was given a store.
  `RUN_SCHEMA` and `RUN_RECORD_FILENAME` live in `nanopnp.io.manifest` and stay importable from
  `nanopnp.pipeline.run` (`alpha.25`).

**Internal modules** (`IF-01`: an internal path is not API; no old path is kept)

- **Moved in `alpha.3`:** `solve.gates`, `solve.linear` and `solve.newton` to `numerics.gates`, `numerics.linear`
  and `numerics.newton`; `physics.measures` to `numerics.measures`; `mesh.distance` to `physics.distance`;
  `mesh.profile` to `geometry.profile`; `materials.fields` (except `blend` and `nearest_solid_permittivity`) to
  `charge.dielectric`; `mesh.primitives.TOL_NM` to `geometry.tolerance.TOL_NM`; `cli.errors` to `core.errors`.
- **Moved in `alpha.4`:** `io.case`'s loading, resolving and stage code to `pipeline.case`; its option helpers
  to `pipeline.checks`; `ResolvedCase` and its parts to `io.resolved`; the field-path helpers to `io.case_paths`;
  `io.case.build_model` to `physics.models.build_case_model`; `io.run` and `io.reproduce` to `pipeline.run` and
  `pipeline.reproduce`; `io.fields` to `post.export`; the solution-field names to `io.vocabulary`
  (`physics.models` no longer exports `VELOCITY_AXIS` or `PRESSURE_MEAN`).
- **Moved or removed in `alpha.5`:** `numerics.linear.AVAILABLE_SOLVERS` and `mesh.generate.gmsh_backend` are
  removed; `mesh.generate.mesh_shape` is `mesh.meshers.mesh_shape`. Use the registries
  (`register_mesher`, `register_solver`).
- **Removed in `alpha.2`:** `io.run`'s `PIPELINE`, `PAYLOAD_FREE`, `STRUCTURE_STAGES`, `WORKSPACE_STAGES` and
  `STORE_STAGES`. Use `walk_order()` and `describe(name).<fact>`.

**The command line and the repository**

- **`nanopnp mesh cylinder`** is gone. Declare the pore (`geometry.pore`, `numerics.mesh`) in the case, or write it
  with `nanopnp geometry cylinder --out FILE.yaml` and mesh it with `nanopnp mesh FILE.yaml` (`alpha.23`).
- **`nanopnp run --upto X`** walks the stages X reads, and no others. `--upto materials` no longer meshes or builds
  the charge; name the last stage you need (`alpha.4`).
- **`nanopnp inspect`** reads by schema and prints a summary, not the raw manifest. `--json` prints what it
  printed before; `--section GROUP` prints one group of a manifest (`alpha.22`).
- **A refusal's text** names its requirement, not a release that has shipped; exit codes are unchanged
  (`alpha.6`).
- **Session 03's coarse case** is `wall-100.case.yaml`, after its mesh (`alpha.22`).
- **The knowledge base** is `knowledge/`, no longer `.knowledge/`, and the old files `knowledge/0N-*.md` are gone.
  Cite a concept by its bundle path (`alpha.13`).
- **The specification** is `SPECIFICATION.md` as the entry point over `specification/`. A link to a section anchor
  of the old single file follows the map in `SPECIFICATION.md` (`alpha.18`).
- **The workflow commands** are `/np-plan`, `/np-implement` and `/np-ship`, with no alias for `/phase-plan`,
  `/wp-plan`, `/wp-implement` and `/wp-ship` (`alpha.19`).
- **For contributors:** `pytest --nightly` replaces `--extended` (`alpha.16`); the coverage job, `diff-cover` and
  `pytest-cov` are gone (`alpha.16`); the commit hook runs the lock check, ruff, the format check, mypy and
  Tier 1, and the impact recorder, selector, map, budget enforcer and agent guard are deleted (`alpha.10`); a pull
  request runs lint, the documentation build and Tiers 1 and 2 in two shards on Ubuntu, and macOS, Windows and the
  `nightly` walks run after a merge, nightly and before a release (`alpha.9`, `alpha.10`).

## [0.5.0-alpha.25]

WP59: the architecture review's fixes, Phase 4's last-but-one package (`SPECIFICATION.md` §8.2.27 AC1, AC2, AC5;
§8.2.29 AE1 to AE4, its review's items; the verdicts of [CODE_REVIEW_024](records/code_reviews/CODE_REVIEW_024.md)). A case owns the record of where it came from, the
command line checks and reads a run through the same two objects the workbench will use, and a solve that meets an
invalid number stops. It discharges NUM-16's NOTE on a non-finite trial residual and IF-01's NOTE on the interface.
No QoI moves (VER-62 holds). The [plan](records/plans/phase-4/wp59-architecture-review-fixes.md) records the work.

- **Added**: `Case.source`, the text, file and base directory a run of the case records, as a frozen `CaseSource`;
  `Session.check(case, files=True)`, which checks the files the case names, resolves it and lists the stages a run
  walks, as a frozen `CaseCheck`; and `Session.read(directory)`, which reads a finished run's record without its stored
  results, a static method. `RUN_SCHEMA` and `RUN_RECORD_FILENAME` now live in `nanopnp.io.manifest` and are still importable from
  `nanopnp.pipeline.run`.
- **Changed**: a non-finite Newton trial residual is no longer a forced step. Above the minimum damping the damping is
  cut; at the minimum the solve restores the iterate the step started from and raises `NewtonDivergenceError`, naming
  the residual, the iteration and the damping, unless a state gate refuses the trial first, naming the field and where
  (NUM-16, NUM-17). A non-finite Newton direction raises `NewtonDivergenceError` naming the linear solve, before any
  trial. `Session.open` reads a run's artefacts from the store its record names unless the session was given a store.
  `nanopnp validate case`, `validate case-hash`, `inspect` and
  `plot` of a run go through `Case` and `Session`, and `plot` reads the run once; `cli/__init__.py` imports nothing from
  `pipeline`. Their output is unchanged.
- **Fixed**: equal cases hash equal (`-0.0` and `0.0` hashed apart); `Case.load` resolves its path once, so a run records
  the file it read whatever the working directory; `cylinder` and `from_structure` read the corrections once; a
  generated mesh with no `wall` segment, which carries no `wall` group, is refused by the wall-size gate by name, not
  raised as a bare `KeyError`; and REV-169: the Phase-1 reference case, the five ClyA validation cases and example 05's
  header name their mesh beside the case file, as §5.3.1 reads a relative path.

## [0.5.0-alpha.24]

WP58: documentation increment 4, Phase 4's penultimate package, a currency and plainness pass over the guide
(`SPECIFICATION.md` §8.2.24 Z1 to Z4; §8.2.21 W1, W6; UT-02, UT-05, UT-08, UT-09, UT-11). WP59 gathers its changes
into `[0.5.0]`. No `src/`, `tests/`, `data/`, case file or tagged block changes, so no case hash and no recorded
number moves. It claims no identifier. The
[plan](records/plans/phase-4/wp58-documentation-increment-4.md) records the work.

- **Added**: `docs/guide/python.md`, the narrative of the Python interface (build a case, run it through a session,
  read the result, draw its figures, sweep, a stage of one's own, reopen a run), every snippet run once;
  `docs/guide/notebooks.md`, the six notebooks with the command that opens each; a figures section in
  `docs/guide/outputs.md`; the `plot` and `--progress` rows of the running page. REV-169 records one open item.
- **Changed**: the site banner, `docs/index.md` and `README.md` give the v0.5 scope as in progress and not yet
  tagged; the guide states that a relative path in a case file is read beside it (§5.3.1), not against the working
  directory; the extras are listed in full; example 01 is three commands; the logs say that each row is read at
  review, the withdrawn VER-63 test being gone; the running page, the getting-started page, the meshes page and the
  provenance page point at each command's help and name the causes of a run that does not reproduce.
- **Fixed**: two Tier 1 tests that failed on macOS and Windows (the nightly and the main push): the idealised-pore
  mesh test pinned the reference environment's mesh hash on every platform (VER-62 pins it there only; elsewhere it
  holds the 392 elements), and the case-text test read the example with newline translation where `Case.load` keeps
  the file's bytes; the review register's `areas` lists `provenance` and `tooling`; the project index names all its pages;
  the reference index no longer claims a test that is gone.

## [0.5.0-alpha.23]

WP57: an idealised pore as geometry, and the Python interface rebuilt on a `Case` and a `Session`
(`SPECIFICATION.md` §8.2.21 W4, W7; §8.2.22 X1 to X8; §8.2.23 Y1 to Y11; UT-02, UT-10; `MOD-11`; REV-111,
REV-120, REV-122, REV-144, REV-145, REV-153, REV-155, REV-157). The
[plan](records/plans/phase-4/wp57-idealised-pore-and-python-interface.md) records the work.

### Added

- **`geometry.pore` and `numerics.mesh.maxh_nm`**: a cylindrical pore is declared in the case (radius) and
  meshed by stage 6 under `numerics.mesh` (`maxh_nm`, `wall_h_nm`), like any other pore. It meshes to VER-62's
  recorded mesh (`546c34f4…`) bit for bit. `maxh_nm` and `wall_h_nm` are refused beside `inputs.mesh`.
- **`nanopnp geometry cylinder --out FILE.yaml`** writes the geometry as a region file that `nanopnp plot` draws;
  **`nanopnp mesh FILE|reference`** meshes a geometry file and prints its groups and hash (VER-32).
- **`boundary_conditions.wall_charge_C_m2`**: a uniform fixed surface charge on the lumen wall, a boundary condition of the
  Poisson equation, checked against Grahame's relation and the Gauss balance (PHY-09, VER-77).
- **`Case` and `Session`** (`nanopnp.api`). A `Case` is the case document: `Case.load`, `loads`, `cylinder`,
  `from_structure(..., orient=...)` and `with_`, which edits by copy and takes dotted keys, unique leaf names
  or a whole typed block. The blocks are public in `nanopnp.case` (`Charge`, `Mesh`, ...) and frozen.
  A `Session(store, write=..., workspace=...)` holds the store and runs, opens, sweeps and describes every case,
  the command line's, the sweep runner's and the window's included; each run takes its own `progress`,
  `cancel`, `on_stage`, `on_solve` and `on_artefact`.
- **`session.register_stage(function)`**: a function whose parameters name stages is a stage of one's own, keyed
  by the digest of its code and its inputs; it belongs to that session.
- **`RunResult.plot_field`, `plot_cutline`, `field_choices`, `quantity_rows`** and **`SweepResult.plot_iv`,
  `figure`** draw from what a run or a sweep returns; `SweepResult` also holds `dataset`, `plan`, `directory`
  and `rows`.
- **`SolveHook.rung_solved(name, seconds, iterations)`**: the end of a continuation rung; the progress line
  prints the manifest's seconds for the last rung (REV-157).
- **A correction file by path**: `electrolyte.parameters` and a correction's `model` may name a file by an
  absolute or case-relative path; its hash enters the stage-8 key and the manifest, and it is listed as a
  deviation (REV-122).
- **`post.forces.check_force_surface`** refuses a force surface whose two sides are not one pair of materials,
  exit 4 (NUM-29, QR-12; REV-120). **`validation.examples.untagged_commands`** finds a console command that no
  test runs (REV-155).

### Changed

- **A relative path in a case is read beside the case file**, as a correction file already was, so a case runs
  the same from any folder. A case held in memory carries the directory of the file it came from, so an edited
  copy and a member of a sweep over it read what the case file read; only a case that never had a file reads
  against the working directory. Migration: run from the case's folder no longer matters; a case written for
  another working directory needs its paths made relative to the file.
- **`post.forces.check_force_surface` compares the sides of a force surface by material, not by domain name**
  (NUM-29's NOTE, amended; REV-163). `electrolyte`, `cis` and `trans` are three names for one fluid, so a body
  straddling the seam between the lumen and a reservoir on a supplied mesh now passes; a surface meeting a
  fluid on one side and a solid on the other is still refused.
- **The case schema** (`nanopnp/case/v0.5`) gains `geometry.pore`, `numerics.mesh.maxh_nm` and
  `boundary_conditions.wall_charge_C_m2`; the definition titles of its JSON Schema change (the root is `Case`).
- **`Session.sweep`** returns a `SweepResult`; sweep members walk through the session's store.
- **`MOD-11`**: `with_section` and `register` stay internal; the API page names `Case.with_` and
  `session.register_stage`.
- **Notebooks 01 to 06, examples 01 to 04 and sessions 01 to 05** import only `nanopnp` and declare the pore
  in the case instead of meshing it first.
- **The knowledge base**: the no-MPI claim keeps what the lock file and the configuration show; the
  rectification sentence no longer asserts that a fixed-charge asymmetry alone rectifies (REV-111, REV-155).
  `inspect run --section charge` is example 07's reading of the manifest's charge group.

### Fixed

- **The nightly walks of examples 06 and 07** (the failure of the `v0.5.0-alpha.22` release run): example 07's
  step 3 reads the manifest's `charge` group with `inspect run --section charge`, since `inspect` prints a
  reading; the tests of examples 06 and 07 compare the absolute path a manifest records.
- **The review's fixes** ([CODE_REVIEW_021](records/code_reviews/CODE_REVIEW_021.md)): `poisson` adds the `r`-weight
  quadrature order to its surface-charge term as it does to its stiffness and its volumetric source (NUM-07's
  NOTE; no number moves at P2); a surface charge applied to a boundary matching nothing is refused on every
  model, through one guard (NUM-06, QR-12); `register_stage` refuses a name outside `[a-z][a-z0-9_-]*` and a
  keyword-only or variadic parameter, as §5.5's NOTE lists; `untagged_commands` reads a command written with a
  `uv run` prefix, which VER-46's check had passed over; `reopen` and `sweep_isolevels` read a relative path
  beside the case file, as the walk does; `stage --list` answers from the registry alone; and
  `check_force_surface` matches boundary edges in one pass and refuses a surface no element owns.
- **The review's open items** ([CODE_REVIEW_021](records/code_reviews/CODE_REVIEW_021.md), ruled by the author):
  a correction file named by a path keys stage 8 and the solve by its content and its file name, not by where
  it sits, so one calculation in two folders keys one artefact (REV-158); two correction files of one file name
  are refused rather than keyed as one; an edited case, a sweep member and the sweep's own plan read a relative
  path beside the case file, and a factory case resolves a path-named `parameters` as it already resolved
  `charge` (REV-159); the manifest refuses rather than records a null hash for a correction file it cannot find
  (REV-161). The surface charge's sign is written once, in `physics.poisson.surface_charge_term`, which takes
  the side of the equation the term is added to; every model and both Poisson-Boltzmann branches go through it,
  so `PoissonModel`'s sign is the one VER-77 and VER-31 exercise (REV-162). `default_ladder` refuses a
  Dirichlet wall potential and a wall surface charge together, which are two wall models for one wall
  (REV-164). The Gauss-balance benchmark records its own two quadrature errors, 8e-7 in the radial rule and
  1.4e-5 in Simpson, measured by refining each: its `rel=1e-3` assertion has a factor of 48 in hand, and no
  tolerance changed (REV-165).

### Removed

Each break, with its migration:

- **`nanopnp mesh cylinder`**. Declare the pore (`geometry.pore`, `numerics.mesh`) in the case; or write the
  geometry with `nanopnp geometry cylinder --out FILE.yaml` and mesh it with `nanopnp mesh FILE.yaml`.
  `mesh_cylinder` leaves the public names with it.
- **`run_case`**. `Session(store).run(Case.load(path), upto=..., only=...)`; the hooks are arguments of `run`.
- **The public names `run_document`, `resolve`, `load_case`, `loads_case`, `dump_case`, `dumps_case`,
  `CaseDocument`, `plan_from_document`, `run_plan`, `Stage` and `registered_stages`.** They stay importable
  from their modules (`nanopnp.pipeline.run`, `nanopnp.pipeline.case`, `nanopnp.io.case`,
  `nanopnp.core.stages`, `nanopnp.api.sweep`); for a case use `Case.load`, `Case.loads` and `Case.dumps`.
- **`Case.cylinder(..., store=...)`, `Case.run` and the `"debye"` wall**. Build the case, then
  `Session(store, write=...).run(case)`; `wall_h_nm` is a number or `"auto"`.
- **`nanopnp.sweep.sweep`**. `session.sweep(case, axis=..., values=...)`, or `nanopnp.api.sweep.sweep`.
- **The `check_routes` stage option and `QoIStage.deviations`** (REV-160). The NUM-26 cross-check between the
  two current routes is always run; no case, session or command line could ever turn it off, so the deviation
  it contributed could never be recorded. `indicator_band_nm` and `extension_shell_nm` stay as what they are:
  settings of stage 11 read when it is invoked directly, with no route from a case file.
- **`nanopnp.pipeline.reproduce`**. `nanopnp.api.reproduce.reproduce`.
- **`SolveHook` gains a method.** An implementation adds `rung_solved`; a no-op is enough.

## [0.5.0-alpha.22]

WP56: the command line read by a person, the fix of the first user-testing round's command-line findings
(`SPECIFICATION.md` §8.2.21 W2 to W6, W8; UT-01 to UT-09, UT-11, UT-12; REV-154). The
[plan](records/plans/phase-4/wp56-command-line-read-by-a-person.md) records the work.

### Added

- **`nanopnp plot TARGET [STAGE] --out PATH`**: draws a stage's figure of a case, of a finished run directory
  (default `solve`) or of a sweep, to `.png`, `.svg` or `.pdf`. A wrong suffix, an unknown stage, a stage with no
  figure, or a case file without a stage is refused before anything runs (FR-44).
- **`nanopnp inspect A B`**: two run directories compared, the case fields that differ, each run's deviations
  from the validated model, and each quantity side by side with `(B − A)/|A|`; `--json` gives the same.
- **`--progress/--no-progress` on `run` and `stage`**: each stage and continuation rung on standard error as it
  starts, with each rung's accepted Newton steps and seconds; on by default when standard error is a terminal.
  Standard output and `--json` do not change.
- **`reference/field-document.md`**: the field document's keys, generated from the models, beside the case-file
  reference.
- `pipeline.run.read_run` and `open_run`, and `sweep.collect.read_dataset`: one reader of a run directory and of
  a sweep dataset. `Manifest.from_document` rebuilds a manifest and refuses one whose hash no longer matches,
  exiting 3 (`ManifestHashError`; QR-08).

### Changed

- **`nanopnp inspect` reads by schema**: a run as a summary (model, stages, rungs with their Newton steps and
  seconds, quantities, every deviation, or the reason a group did not run), a sweep dataset as a table with its
  rectification ratios, a stored artefact as its schema, key, parameters and summary. `--section GROUP` prints
  one group of a manifest. `--json` prints what it printed before (IF-02).
- **The wall-distance refusal names a setting the run reads**: `numerics.mesh.wall_h_nm` for a mesh the case
  generates, and for a supplied mesh its file and `nanopnp mesh cylinder --wall-h-nm` (NUM-34, QR-12; REV-154).
- **Help**: `mesh cylinder` groups its flags as geometry and mesh; `reproduce` says when a run fails to
  reproduce; `sweep run` says how workers are pinned to threads.
- Session 03's coarse case is `wall-100.case.yaml`, after its mesh (UT-08).

### Fixed

- **A field document that states its charge twice with opposite signs is refused when read**: a form's charge
  parameter (`gaussian_ring`'s `charge_e`) and `q_net_e` of opposite sign, or one zero beside the other, exit 4
  naming both keys, and the producer leg of the conservation check names both for a form (QR-03, PHY-19, QR-12).

## [0.5.0-alpha.21]

WP55: the user-testing protocol. Five sessions that the author runs as a nanopore modeller would, a log for
what they find, and a nightly test that keeps every session's commands working (`SPECIFICATION.md` §8.2.6 F3,
§8.2.7 G7). No `src/` change. The [plan](records/plans/phase-4/wp55-user-testing-protocol.md) records the work.

### Added

- **`docs/user-testing/protocol.md`**: how to install the release into a fresh environment, copy one session
  out, time-box it and record what happens. Sessions: the command line, the model's corrections and the salt,
  mesh refinement and a refused mesh, the Python interface in a notebook with a stage of one's own, and a sweep
  over voltage and salt. Each states a task and a property of the model to expect, never a number.
- **`docs/user-testing/findings.md`**: the empty `UT-nn` log, ruled at the second `/np-plan amend 4`.
- **VER-69**, `tests/tier2/test_user_testing_sessions.py` (nightly): each session's tagged commands run as
  written on VER-46's runner, and none is left untagged.

## [0.5.0-alpha.20]

WP54: the notebooks and figures revised, the library's cylinder and case factories, a one-axis sweep in Python,
and the notebooks and stage figures rebuilt on one plotting layer (`SPECIFICATION.md` §8.2.20 V1 to V17). The
[plan](records/plans/phase-4/wp54-notebooks-and-figures-revised.md) records the work.

### Added

- **`nanopnp.mesh_cylinder`** (and `nanopnp.mesh.generate_cylinder`): the CLI's cylindrical-pore mesher moves
  into the library and the public surface, and the CLI calls it (FR-37, as amended).
- **`nanopnp.orient_pore`**, structure preparation in the library: it keeps the chains named, estimates the
  pore axis, points +z at the end the user names *cis* and places a registration centroid on the axis.
  Example 06's `prepare.py` calls it, and `core.paths.structure_file` takes a full file name, searching
  `tests/data/structures/` in a checkout (FR-37, §8.2.20 V1).
- **`Case.cylinder` and `Case.from_structure`**: factories that build a case on the validated ePNP-NS model,
  with its species, corrections and solid permittivities read from the parameter file (FR-30, §8.2.20 V3).
- **`nanopnp.sweep.sweep(case, axis=, values=, origin=)`**, returning a `Sweep` whose `run()` plans, runs and
  collects the dataset (FR-30, VER-36).
- **`RunResult.current_nA`, `conductance_nS` and `fields`**: the run's current, conductance and solved fields
  in SI (FR-30).
- **Panels in `nanopnp.plot`**: `plot_field`, `plot_mesh`, `plot_axial_cutline`, `plot_radial_cutline` and
  `plot_iv`, with `plot_charge` and `mark_constriction` in `nanopnp.plot.panels`, and the cutlines in
  `nanopnp.plot.data` (FR-30).
- **Notebook 05**, the cylindrical pore, in four steps: the mesh, its wall sized fixed or at λ_D/5, the solve,
  profiles along and across the pore on debounced sliders, and the I-V sweep of the cis ring (FR-30,
  §8.2.20 V2, V8, V9).
- **`Case.cylinder(wall_h_nm="debye")`** sizes the pore wall as NUM-30 does, `min(0.05 nm, λ_D/5)` of the
  case's salt; the fixed 0.35 nm stays the default (NUM-30, §8.2.20 V9, V14).
- **`nanopnp.structure.prepared_pore`** writes `orient_pore`'s file once, named by the source's bytes and the
  choices, and `plot.data.field_menu` and `default_potential_range_mV` give the notebooks their menu and
  default range (FR-37, FR-30, §8.2.20 V17).
- **`plot_field(halfrange=)`** sets the colour scale's reach about zero, and `nanopnp.plot.data.qoi_rows`
  lists the quantities of interest in display units (FR-30, §8.2.20 V6).
- **`plot_mesh(edges_only=True)`** draws the element edges alone, in grey on white (FR-30, §8.2.20 V12).

### Changed

- **`Case.load` makes relative input paths absolute** against the case file (FR-25, QR-08).
- **`SolutionFields` and `solution_fields` move to `nanopnp.post.export`**, keeping the six-node cells (FR-30).
- **The stage figures are rebuilt on the panels**: the potential in mV centred on zero; each concentration as
  log10(c/c_bulk); u_z with streamlines; the mesh as its edges, the whole domain by size and the lumen by SICN,
  with a λ_D/5 bar;
  the charge about zero with the χ = 0.5 contour; the constriction and the operating concentration marked; the
  rectification ratios and G on the I-V (FR-30, NUM-30).
- **Notebooks 01, 02 and 06 run on `orient_pore` and `Case.from_structure`**, from the deposited 2WCD entry,
  with no `os.chdir`, `only=True` or call into an example: one case in all three, so they share their stages
  from the store; the preparation, protonation, salt and solve in forms, the contour's isolevel on a slider,
  and 06's solved fields one figure each, as in 03 (FR-30, FR-37, §8.2.20 V1, V2). 01 and 06 choose the mesh
  size scale and show a measured table of its cost; 01's isolevel spans 0.01 to 0.99 and shows a gate's
  refusal in place of the figures; 06 shows its stage figures and Newton history in one row of tabs
  (§8.2.20 V10 to V12).
- **`Case.from_structure` writes the `geometry` block** at its defaults, so `with_` can edit a contour or
  membrane setting; the stage keys do not move.
- **Notebooks 03 and 04 run on `Case.cylinder`**, from a shared store (`$NANOPNP_STORE`, else
  `notebooks/.store`), with form-gated solves, one figure per field and debounced cutline sliders (FR-30,
  §8.2.20 V2). Their figures pan and zoom in a running notebook, and the potential's colour range is a
  slider, by default twice the bias (§8.2.20 V6, V7).

### Fixed

- **A `Case.load` run reproduces.** The run records the case as held in memory, so a reproduction checks the
  case file it wrote (FR-25, QR-08).
- **A sweep's panels share the cis-referenced bias and keep failed points**; a failed point whose side of the
  ground is unknown is left off (FR-30).
- **The code review's findings** (§8.2.20 V16, V17): `sweep()` accepts numpy values and names its directory by the
  plan's hash; `plot_iv` refuses a sweep that is not over the bias; the case's path fields are read from the
  schema; `structure_file` tries a name as given before adding `.pdb`; `Case.cylinder`'s cached mesh is keyed by
  the mesher's identity; a solve is restored once for its figures and `RunResult.fields`; forces show in pN; the
  concentration panels draw against the bulk the solve imposed on each species, and the lumen close-up is read
  from the pore wall (FR-30, NUM-30).

`orient_pore` logs a warning where its registration centroid is more than 0.1 nm off the estimated axis
(§8.2.20 V15). REV-146, REV-147, REV-148, REV-150 and REV-152 are fixed; REV-151 (centring on the axis) waits for
its own package, and REV-149 (changing residues in notebook 01) is deferred by §8.2.20 V13.

## [0.5.0-alpha.19] - 2026-10-22

WP53: the workflow, three commands with levels, workers and a current checkout (`SPECIFICATION.md`
§8.2.16 R5 to R7, R12).

### Changed

- **The workflow is three commands with levels.** `/np-plan <project | phase n | amend n | wp n>`,
  `/np-implement [wp n]` and `/np-ship [wp n | phase n]` replace `/phase-plan`, `/wp-plan`,
  `/wp-implement` and `/wp-ship`, with no aliases. Each `SKILL.md` routes to a shared core,
  `.claude/workflow/core.md`, and the file of its level, so an invocation loads only the rules it
  needs. `/np-plan project` re-plans the project; `/np-ship phase n` confirms a phase's close and
  tags its release.
- **Rulings and amendments are written where §8.2.16 R3 and R4 put them**: a ruling's table to a new
  `specification/history/` record, its standing rule to §8.4, and a phase plan's amendment to the
  phase's record.
- **The session-start hook keeps the checkout current.** It fetches `origin main` into the primary
  checkout, fast-forwards a clean `main` that is behind it, and warns when the checkout lacks its
  commits. Nothing in it fails the session.
- **The workflow was reviewed and reworded.** A review fixed 21 inefficiencies, contradictions and
  flaky steps: among them, `/np-implement` and `/np-ship` find the package's PR the same way, the
  gate has one waiting rule, and `/np-ship` tags after the merge. The text follows ASD-STE100's
  writing rules.
- `CLAUDE.md`, §8.4.3, §8.4.4 and the live pointers name the new commands.

## [0.5.0-alpha.18] - 2026-10-22

WP52: the documents, the specification and the plans split (`SPECIFICATION.md` §8.2.16 R2 to R4, R9, R10).

### Changed

- **The specification is a bundle.** `SPECIFICATION.md` is the entry point, with the reading rule and a
  map from section and identifier to file; the text is in `specification/`, one file per numbered
  section, with §5, §7 and §8 split by subsection, and the Phase 0 exit criteria and §8.2.1 to §8.2.16
  moved verbatim to `specification/history/`. No clause is reworded. §11 gains three rows.
- **§8.4, the development process.** The rulings in force that no clause carries, restated once, each
  with its ruling. `specification/history/index.md` lists where each of the 119 rulings holds now.
- **`.claude/scripts/clause.py`** reads the bundle and prints every definition of an identifier, each
  labelled with its file and line range. The site copies the bundle, its navigation is generated from
  the bundle's index pages as the knowledge base's is, and the guide's anchored links point into it.
- **The Phase 4 plan states its current scope.** Its amendments and its earlier text are in
  `docs/plans/phase-4/phase-4-record.md`.

## [0.5.0-alpha.17] - 2026-10-22

WP51: the plotting library and the notebooks (`SPECIFICATION.md` §8.2.14 P1 to P6; FR-30).

### Added

- **`numerics.mesh.wall_for_concentration_M`.** Sizes `wall_h_nm: auto` at the Debye length of a design
  concentration, so a salt sweep above 1.474 M can share one mesh. The run's own NUM-30 ratio is still
  recorded. Refused beside an explicit `wall_h_nm`. FR-10, VER-53; §8.2.14 P10.
- **I-V and flow figures, and larger figures.** A sweep's figure leads with the I-V curve (nA) and the
  electro-osmotic flow rate (µm³/s); `plot.figure` and `RunResult.figure` take `scale`; the notebooks
  take a `scale` and an `interactive` value. Example 03's charged case now outputs `eof_rate`
  (§8.2.14 P9).
- **`nanopnp.plot`**, behind the `plot` extra (Matplotlib): `plot.figure(artefact, inputs=None)` draws
  the figure of any stage's artefact and of a sweep. Figures of the aligned atoms, the density, the
  reduced map, the contour, the regions, the mesh, the protonation states, the charge and dielectric
  grids, the corrections against the driver the electrolyte declares, the solve (fields, Newton
  history, continuation rungs) and the quantities. No name joins `PUBLIC` (F4). `plot` follows `post`
  in the layer order and imports no backend; `modularity-layering.yaml` records it (VER-61).
- **Notebook display.** `Artefact` and `RunResult` answer `_repr_mimebundle_` (text and HTML with the
  figure embedded). `RunResult` gains `resolved` and `figure(stage)`.
- **Stage registry.** `core.stages.register(..., figure="module:function")`, `register_figure`,
  `figure_target`, `draw` and `FIGURE_FREE` (`case`, `report`). Every builtin stage declares a figure or
  is figure-free; `draw` turns a missing Matplotlib into `MissingExtraError` naming `plot`.
- **A new payload.** The solve stage writes `newton_history.json` (payload key `newton_history`): per
  rung, the residual, update, damping and trials of every Newton step. An artefact cached before this
  release lacks it and draws "history not recorded".
- **Extras.** `plot`, `notebook` (`plot` and marimo) and `examples` (`plot`).
- **`nanopnp.Case`** (`pipeline/handle.py`, in `PUBLIC`): `Case.load(path, store=...)`, `case.run(upto=..., bias_V=0.1)`, `case.with_(...)` and `case[name]`. A field is named by its dotted case-file path or by a leaf name only one field ends in; a shared name is refused. §8.2.14 P8.
- **`notebooks/`**: six marimo notebooks (geometry, charge, solve, sweep, and the cylindrical pore and 2WCD each end to end), each run headless every night. Each is one block of cells per stage: what the stage is, its settings as plain values (dotted case paths, edited through `nanopnp.Case`), the line that runs it with `only=True`, and what it stored; no widgets. Notebooks 02 and 03 start mid-pipeline and open with a labelled set-up cell. A notebook prepares its own input (the structure, or the pore mesh), so nothing is run before it. `pyproject.toml` sets marimo's `on_cell_change = "lazy"`, so editing a cell marks the later ones stale instead of re-running the solve.

### Changed

- `post/export.py` gains `restored` and `sampled_fields`, the one restore and sampling path of the
  IF-07 export and the figures. The export's output is unchanged.

## [0.5.0-alpha.16] - 2026-10-19

WP50: the test scope (`SPECIFICATION.md` §8.2.13 N1 to N5).

### Changed

- **Tests only where a silent wrong answer is possible** (N1): 378 Tier 1 tests of repository
  self-checks, interface wording and refusals are deleted; the physics, numerics, core mechanisms and
  the licence and architecture guards stay.
- **`nightly` replaces `extended`** (N4): `pytest --nightly`; the per-push selection holds example 01
  and example 02's ePNP-NS leg with their VER-62 goldens; a failed nightly run opens an issue.
- **VER-63, VER-67, VER-68 and VER-75 are withdrawn; VER-72 keeps its import guard** (N3).
- **Review gaps closed:** the VER-62 golden-file, solution-state, VER-71 classification, charge-input, manifest-group and VER-76 tests stay or are restored; the OKF and findings-log check functions are deleted (REV-117, REV-118 fixed).

### Removed

- The coverage job, `diff-cover` and `pytest-cov` (N2); `knowledge/pending.yaml`.

## [0.5.0-alpha.15] - 2026-10-18

WP49: the cost study (`SPECIFICATION.md` §8.2.12 M2; REV-112, REV-113; VER-76).

### Added

- **The case schema as JSON Schema** (VER-76): `nanopnp.io.case_paths.case_json_schema()` and
  `schema_leaves`, generated from the case document's own model; the documentation build publishes
  it as `reference/case.schema.json`. A test fails when its leaves and `case_fields()` differ.
- **The cost-study script** (REV-112): `python -m nanopnp.validation.costs`, whose record is
  `docs/project/cost-study.json`. The measurement found no cost over its threshold: stage 1 projects
  to 1.14 GB at 1,000 frames (limit 4 GB), building forms is at most 0.33 % of stage 10 (limit 5 %)
  and store IO at most 0.51 % of a cold walk (limit 10 %), so nothing was changed. The review's
  harness fixes raise the last two to at most 0.54 % and 0.69 %; the record is re-run at the Phase 4
  close (REV-116).

### Fixed

- **Main's CI on macOS and Windows** (VER-72): the check of the ngsolve stub file runs only where the
  wheel ships it.

## [0.5.0-alpha.14] - 2026-10-17

WP48: the OKF bundle backfilled and the pending ledger closed (`SPECIFICATION.md` §8.2.7 G3, G8,
VER-68; REV-103 closed). No code path of the solver changes, and VER-62 is untouched.

- **The ledger closed** (G3, G8): all 361 open claims from WP47 are resolved. `pending.yaml` is empty
  (`{}`), `CEILING` is 0, and `[tested: pending]` is refused unconditionally in `nanopnp.validation.okf`
  and `test_okf_bundle.py`.
- **The claims backed** (VER-68): all 100 pending test-evidence claims are backed by assertions on
  existing computations and D5 source citations; 90 library behaviour claims are backed in
  `tests/tier1/test_library_behaviour.py`; 51 NGSolve trap claims are backed in
  `tests/tier1/test_ngsolve_traps.py`; 63 physics and numerics domain claims are backed across
  existing domain suites and `tests/tier1/test_knowledge_arithmetic.py`.
- **The verified audit** (G8, REV-103): all 56 `[verified]` markers across the bundle are audited. 15
  deterministic checks in `tests/tier1/test_knowledge_arithmetic.py` cover executable calculations, and
  source readings and historical observations carry source footnotes (`verified_unsourced` is 0).
- **Library Behaviour versions** (VER-68): all 17 `Library Behaviour` concepts declare non-empty
  `tested_with` mappings matching `uv.lock`. Missing, non-mapping, empty, empty-version and stale
  metadata are refused.
- **Specification amendment**: `VER-68` (3) updated so `[tested: pending]` is refused and trailing
  WP47-ceiling wording replaced with empty `pending.yaml` and zero ceiling; (5) holds a package
  that `uv.lock` resolves at two versions to the older one; §11's description of the ledger follows.

## [0.5.0-alpha.13] - 2026-10-14

WP47: the knowledge base as an Open Knowledge Format bundle (`SPECIFICATION.md` §8.2.6 F6, §8.2.7
G12, VER-68). No code path of the solver changes, and VER-62 is untouched.

- **The folder** is `knowledge/`, no longer `.knowledge/`: the bundle is published and tested, so it is
  no longer hidden. Every citation, the check's patterns, the gate and the documentation build follow.
- **The bundle** (VER-68): `knowledge/` is a directory per note and a concept per `##` section,
  121 in all, each with a header (`type` from a closed list, `sources`, `generated`, `verified`), an
  `index.md` per directory, a root `index.md` declaring `okf_version: "0.2"`, `log.md` and
  `pending.yaml`. The old files `knowledge/0N-*.md` are gone: **a citation of one is a break**, and
  every address in the repository, the plans and this file's released sections names a bundle path.
- **The check** (VER-68): `nanopnp.validation.okf` and `tests/tier1/test_okf_bundle.py` refuse a
  concept without a typed header, an address that reaches no concept or heading, a legacy
  `knowledge/0N §x` form, a `[tested: …]` naming no test, a bare `[tested]`, a `verified` list that
  differs from the claims, a footnote that is no source, an older `tested_with`, and a pending list
  that differs from the files or exceeds 361. `markdown` joins the `dev` group, so the comparison of
  heading ids with the documentation build runs in every test leg.
- **The navigation** (G12 7): the knowledge base's menu is generated from the `index.md` files into
  `mkdocs.yml` by `docs/scripts/generate.py`; a stale block fails Tier 1. The pinned correction file's
  comment now names the errata concept, which moves the pinned v0.5 solve key (VER-59); nothing computed moves.
- **The ledger** (G3, G8): 69 claims name a test, 314 are `[tested: pending]` and 47 `[verified]`
  claims name no source; WP48 empties the list.
- **The gate** (VER-45): `prose-only.sh` reads `knowledge/` and any Markdown that cites it as
  not prose; the documentation site renders the bundle through its index pages, with the
  `footnotes` extension.

## [0.5.0-alpha.12] - 2026-10-14

WP46: the small fixes (`SPECIFICATION.md` §8.2.9 I2). Fifteen register rows are fixed, each with
its test; no computed number moves beyond round-off, and VER-62 holds.

- **Radial grid `.npz`** (VER-29, REV-14): carries `origin_nm` and `spacing_nm` and reads them back
  bit for bit; an axes-only file still reads; `charge/stage.py` deposits the grid it summed.
- **Stage-6 key** (VER-53, VER-54, REV-16): leaves the Debye length out, so a salt sweep below
  about 1.5 M meshes once. Stored stage-6 keys change once, so an existing store re-meshes once.
  The manifest's `sizing` block takes its Debye entries from the run's own case, not from the
  summary of the mesh another salt stored.
- **`Store.put`** (VER-26, REV-18): stages the entry in a sibling directory and renames it; the
  first complete entry stays and every writer returns it.
- **Stage 1 refusals** (VER-48, REV-19, REV-57): a trajectory with no frame, a second Cα at one
  residue and a chain split across the periodic box (consecutive Cα over 1.0 nm apart) are refused
  naming the file, residue, or chain, pair, frame and distance; a DCD's frame times come from its
  header without decoding.
- **Density maps** (VER-49, REV-40): an interchange map whose spacing lies outside 0.025 to 0.05 nm
  is refused saying maps are written in ångströms.
- **Example 05** (REV-15): `#SBATCH` values are written raw, and one sbatch cannot read is refused.
- **VAL-05** (REV-59): `attribute_to_construction` refuses a `strict=False` comparison with
  `GeometryComparisonError`.
- **Housekeeping** (REV-43, REV-49, REV-50, REV-51): `chain_characters` lives in
  `structure/ensemble.py` (a chain-key overflow raises `EnsembleFormatError`, exit 4, not
  `PQRError`); `Measures.at_order`; the axis-weight test uses `innermost_crossings`; `ReopenedRun`
  carries its `ResolvedCase`. REV-24 measured no duplicate (one build per solve).
- The shipping skill and the steward unsubscribe from a green, mergeable PR after one report.
- **Review fixes** (REV-98 to REV-102): `Store.put` returns a stored key's entry before copying
  anything and removes staging directories a killed put left more than a day ago; the charge-grid
  key names `lattice_record`, so stored charge grids are deposited again once; `frame_times`
  decodes the frames when a DCD reader has no header attribute.

**Breaking.** A stage that writes a payload and is constructed without `workspace=` raises
`MissingWorkspaceError` naming the argument; it no longer picks a directory under the default store
root (REV-25, REV-55). A caller that built `MeshStage()` or any other stage by hand passes
`workspace=<directory>`, which the stage writes into; a run through `run_case` or the CLI already
does. The structure, density, symmetry, contour, region and solve stages refuse at the start of
their run, before the work they would lose; `ReportStage` hands its workspace to the solve it runs
when no solve artefact is offered. A stage also refuses a workspace that already holds files
(`WorkspaceInUseError`, REV-98), because a second run would overwrite what the first run's
artefact points at: give it an empty directory, or construct it with `overwrite_workspace=True`
(`run_case(..., overwrite_workspace=True)` for a walk) to replace them.

## [0.5.0-alpha.11] - 2026-10-14

WP45: the prose strip (`SPECIFICATION.md` §8.2.11 L4 amended, L5, L9, L10; VER-75). Docstrings and
comments fall from 33.0 % to 10.6 % of the lines of `src/nanopnp` and from 18.8 % to 2.1 % of `tests/`,
with no instruction changed (`.claude/scripts/same_tree.py` proves every commit). L4 now asks a condensed
docstring on every public function, class and method, NumPy-style parameters where name and type do not
say, none on a test or private code; ruff's D101 to D103 and D106 now hold in `src/nanopnp`. Derivations found nowhere else moved to `knowledge/`. It discharges
VER-75; REV-93 to REV-97 are fixed, REV-91 is deferred and REV-92 declined.

## [0.5.0-alpha.10] - 2026-10-13

WP44: the loop simplified (`SPECIFICATION.md` §8.2.11 L2, L3, L4 in rule, L6 to L9). A commit runs the
lock check, ruff, the format check, mypy and all of Tier 1; the push gate runs the whole suite with
`--extended` once, without coverage, and the push guard stays; a pull request's two shards are Tier 1 and
Tier 2. The impact recorder, selector and map, the budget enforcer, the duration record, the agent guard
and roster, `model-policy.md` and two agents are deleted; the CI-log classifier runs on Haiku (L9). A plan holds at most 1,500 words and six
decisions (VER-72 g); the docstring and comment rule is written down and D101 to D107 and D417 are off.
VER-73 and VER-74 are withdrawn. REV-80 and REV-81 are fixed by removal.

## [0.5.0-alpha.9] - 2026-10-12

WP43: the development loop (`SPECIFICATION.md` §7.6, §8.2.10 J1 to J12). A commit runs only the
tests a recorded impact map finds its change to touch, the push gate runs once in the background
and follows up on its selection, and a pull request runs one ubuntu leg in two shards, the
platforms and the `extended` walks after a merge, nightly and before a release. Python 3.14 is the
working version. It discharges VER-73 and VER-74 and §8.2.10 J2 to J5 and J7 to J11, and leaves
REV-80 to REV-83 open for the author's ruling on the missed budgets.

### Added

- **VER-74:** `tests/impact.py`, a pytest plugin that records each test's executed functions,
  read files, listed directories and started processes through `sys.monitoring` and audit hooks,
  and a selector that falls back to the development selection, naming why, whenever a change is
  one it cannot attribute. `gate.sh map` records the map; the commit hook selects from it.
- **VER-73:** `.github/budgets.yaml` and `.github/scripts/ci_budget.py`: CI fails a pull-request run
  whose critical path, or any development-selection file, exceeds its budget by more than 50 %;
  the gate logs its own times to `<git-dir>/nanopnp-gate.log`.
- The push guard: the commit hook refuses a branch push whose tree `gate.sh run` has not passed in
  full (J3). After a pass, `gate.sh run` follows up with the selection of the change since the
  passed tree, under coverage and `diff-cover` against it.
- `--shard i/N` in `tests/conftest.py`, packing whole files by `tests/durations.json`.
- The agent roster in `.claude/agents/` (gate-runner, surveyor, ci-log-classifier,
  physics-reviewer), `.claude/scripts/clause.py`, and `.claude/hooks/agent-guard.sh` on every
  `Agent` call (J8); `.claude/scripts/reading_set.py` and `usage.py` (J11).
- `## In brief`, a plain-language summary of at most 250 words, in every plan from WP43 on, the
  Phase 4 plan, `current.md` and the pull-request body (J9).

### Changed

- **Breaking (contributors):** a pull request runs lint, the documentation build and the
  development selection in two shards on ubuntu, Python 3.14; `CI result` is the one required
  check and posts `ci/tested-tree`. macOS, Windows and the `extended` walks run after a merge,
  nightly and before a release; `full: true` runs the release matrix (§7.6, J4, J10).
- The working Python is 3.14 (`.python-version`); VER-62 holds on it at round-off (J5).
- The `extended` walks run without coverage; changed-line coverage is over the development
  selection (§7.6 NOTE).
- `CLAUDE.md`, the skills and the model policy are cut to their word targets, with the physics and
  Python rules in path-scoped `.claude/rules/`; an Execution brief is capped at 1,600 words (J11).

### Fixed

- `clause.py` prints on a cp1252 console.
- The push guard answers a `git push` only where one runs: a commit message, an `echo` or a pull
  request body that names it is text, and `bash -c 'git push'` is a push (VER-74, J3).
- The selection names no test file that is gone, and the hook takes pytest's exit 5 for a new
  file whose tests the marker expression deselects; `gate.sh map` installs a map only from a green
  run, and the recorder empties the source's `functools` caches before each test, so a test a warm
  cache served still depends on what it answered (VER-74).
- `--strict-markers` knows `no_cover` without pytest-cov; the agent guard also reads `Task`; the
  development container runs the working Python.

## [0.5.0-alpha.8] - 2026-10-10

WP42: the verification checks (`SPECIFICATION.md` §5.3.1, §5.4.3; §8.2.7 G6; §8.2.9 I1, I2).
Every comparison in a gate module outside `gui/` is verified against passing NaNs;
every case leaf is classified and verified either to alter the assembled forms or stage keys,
or to be declared unread or provenance-only; case schema moves to `nanopnp/case/v0.5`, retiring
pre-release `v1` and `v2` identifiers; models declare and refuse non-default leaves they do not read;
the `pnp` model honours only `flow: false`, `variable_density: false`, and `inertia: false`;
inf-sup checks are gated on flow models; Example 06 stage-7 keys and per-ion Einstein ratios are pinned;
and duplicated test fixtures and constants are consolidated. It resolves REV-11, REV-12, REV-13,
REV-23, REV-29, REV-34, REV-42, REV-44, REV-48, REV-66, REV-71, REV-74, REV-75, REV-76, REV-77,
REV-72, REV-73, REV-78, and REV-79, discharging VER-70, VER-71, QR-12,
FR-25, PHY-13, PHY-21, PHY-22, IF-03, VER-56, and VER-62 (at 10⁻⁸).

### Added

- **VER-70:** AST gate lint `nanopnp.validation.modularity.nan_permissive_gates` ensuring gate checks
  do not pass NaNs, with 38 comparisons rewritten to negated forms and six recorded exemptions (QR-12).
- **VER-71:** Case leaf taxonomy in `nanopnp.validation.case_leaves` classifying all 105 case leaves
  across seven kinds (`solve`, `solver`, `stage`, `post`, `fixed`, `checked`, `provenance`).
- `ModelDeclaration.unread` declaring unread leaves per model, with `pipeline.checks._check_unread`
  refusing cases that set unread leaves to non-default values (PHY-21).
- `materials.models.applies_part` and `pipeline.checks._check_correction_parts` refusing disabled
  correction parts where no fit exists (PHY-22), and `_check_driver` refusing `ionic_strength` on 1:1 salts (PHY-13).
- Consolidated root fixtures in `tests/conftest.py`: `cylindrical_pore_case`, `val05_frozen_case`,
  `as_yaml`, `reference_triangles`, `d10_figures`, and `exclusion_2wcd`.

### Changed

- **Breaking:** Retired `nanopnp/case/v1` and `nanopnp/case/v2` schemas entirely. Cases declare
  `schema: nanopnp/case/v0.5` (G6).
- **Breaking:** Models refuse unread case leaves set away from schema defaults (PHY-21).
- **Breaking:** The `pnp` model honours only `variable_density: false` and `inertia: false` (REV-42).
- **Breaking:** The load-time inf-sup check runs only when `numerics.elements.u` is read by the model
  and `physics.flow` is true (REV-66).
- **Breaking:** Stage 10's key carries `algorithm_revision` (`SOLVE_ALGORITHM_REVISION`, bumped by
  any change that moves a converged number) and the Newton record's `field_floor_ratio`, and a supplied
  charge field's artefact carries its `quadrature_order`; a solution stored by an earlier build misses
  and is solved again (REV-71, §5.3.2). The `-v` flag given before and after a subcommand adds up (REV-78).
- **Breaking:** `physics.variable_density: false` beside a density correction that applies no varying
  fit, and `physics.dielectric_gradient_forces: true` beside a permittivity correction with no
  concentration fit, are refused: each was recorded as a deviation and never applied (REV-73, PHY-22).
- **Breaking:** The models' `fixed_charge` is a `FixedCharge` (a density with the integration rule it
  is assembled with) and `fixed_charge_rule_order` is gone from the models and from
  `default_ladder`; a bare density is refused with a `TypeError` (REV-72, PHY-19).
- `exclusion_shell` refuses a non-finite profile coordinate with a `RegionGateError` naming the vertex
  (REV-79, QR-12).
- Stage-10 solve hashes re-recorded for `pnp-ns`, `pnp`, `pb`, and `pb-linear` under amended case
  variants, with fingerprints proven bit-identical to the unedited cases when unread checks are lifted (VER-56).
- Example 06 stage-7 keys pinned in `test_validation_identity.py` (REV-13).
- Per-ion Einstein ratios (Na⁺, Cl⁻) pinned to within 1e-3 in `test_corrections.py` (REV-23).
- The drawn slab is solved once per module in `tests/tier2/test_stern_layer.py` via `drawn_slab` fixture (REV-44).
- The number-stability golden is unchanged at 10⁻⁸ (VER-62).

### Migrating a case file to nanopnp/case/v0.5

Cases written for pre-release schemas update their schema identifier to `nanopnp/case/v0.5`:

- **Schema identifier:** Change `schema: nanopnp/case/v2` (or `v1`) to `schema: nanopnp/case/v0.5`.
- **Model unread leaves:** Ensure keys not read by the selected `physics.model` remain at their schema defaults. For electrostatic models (`pb`, `pb-linear`, `poisson`), omit fluid and correction blocks; for `pnp`, omit viscosity and density correction blocks.
- **PNP switches:** For `physics.model: pnp`, specify `variable_density: false` and `inertia: false` (or leave at default `flow: false`).

## [0.5.0-alpha.7] - 2026-10-08

WP41: the accuracy fixes (`SPECIFICATION.md` §4.4, §5.3.1 NOTEs on `inputs:`, `inputs.charge`,
`inputs.eps_r`, NUM-07, NUM-16; §8.2.9 I2, I4). Fixed charge assembly threads an explicit order-8
quadrature rule through all models; Newton converges on a per-field relative-update criterion
with an absolute residual floor; a supplied field's model frame is declared and checked against
mesh generation; the ionic-strength correction driver clamp is logged and counted; stabilisation
provenance is classified as operator keys so prose rewrites do not fail warm starts; electrostatic
models explicitly record stabilisation `none` and `LadderResult` refuses missing or non-mapping
entries. It resolves REV-06, REV-07, REV-08, REV-09, REV-17, and REV-26, discharging QR-03,
NUM-07, NUM-13, NUM-16, PHY-13, PHY-19, FR-25, FR-27, IF-05, QR-12, and VER-37.

### Added

- Optional `model_frame_centre_z_nm` field to `FieldDocument` (`nanopnp/field/v1`), exported by stage 7
  and validated on mesh generation (FR-27, IF-05, QR-12).
- `Measures.volume` and `Measures.integrate` accept explicit `rule_order` (NUM-07, PHY-19).
- `field_floor_ratio: float = 1e-6` in `NewtonSettings` (NUM-16).

### Changed

- **Breaking:** A case with a supplied fixed-charge field solves with its source assembled at order 8,
  matching the conservation gate to 4 × 10⁻¹⁶; the number-stability golden moves within D3's bounds
  (2.9 × 10⁻⁵ on `example-02-epnpns`, 2.7 × 10⁻⁵ on `example-02-classical`, 1.1 × 10⁻⁵ on
  `example-03-charged`; 10⁻⁸ elsewhere) (QR-03, PHY-19).
- **Breaking:** Newton convergence stops on per-field relative updates (`max_f ||δu_f|| / max(||u_f||, ρ max(||u||, 1)) ≤ rtol`)
  or absolute residual floor 10⁻¹²; the relative residual test `||R|| ≤ rtol ||R0||` no longer closes
  rungs; the golden moves within D5's bounds (1.6 × 10⁻⁶ on `2wcd-charged`, 6.8 × 10⁻⁷ on
  `example-03-charged`, 5.2 × 10⁻⁸ on `example-07`; 10⁻⁸ elsewhere) (NUM-16).
- **Breaking:** Electrostatic models (`poisson`, `pb`, `pb-linear`) record stabilisation `none`,
  `{}` and `create("none").provenance`. `LadderResult.stabilisation*` and per-rung records read
  without defaults, raising `ValueError` on missing or non-mapping entries (NUM-13, FR-25).
- **Breaking:** `model.stabilisation_provenance` is moved from `SPACE_KEYS` to `OPERATOR_KEYS`
  in `solve/state.py`; differences are recorded in the solution manifest rather than refusing
  valid warm starts (VER-37).
- Both golden stability re-pins applied to every recorded mesh under D3 and D5 bounds: the three
  `linux-x86_64` levels, and the darwin-arm64 and win32-AMD64 cylinder meshes from CI's printed
  records. Every walk's mesh-moved tolerance is unchanged.

## [0.5.0-alpha.6] - 2026-10-07

WP40: the stale refusals (`SPECIFICATION.md` §5.3.1 NOTEs on `inputs:` and `numerics.nonlinear`;
§8.2.8 H1, H8). Every refusal that schedules a feature names its requirement and either the
release that schedules it or that none does. It fixes `MOD-14` and discharges VER-67 and IF-02.
No number moves, and no stage key changes (VER-62).

### Added

- **VER-67**: `nanopnp.validation.modularity.tagged_releases` reads the tagged releases from this
  file's milestone headings, and `stale_release_literals` finds every non-docstring string of the
  package naming one; a Tier-1 test keeps the package free of them. `requirement_releases` and
  `release_pairing_mismatches` also find a string pairing one requirement with a release its row
  in §3.2 does not give.
- A Tier-1 test fails on an `inputs:` key the resolved case does not carry, `input_files` does not
  hash or no stage reads (VER-47).

### Changed

- **Breaking:** `inputs.mesh: artefact:` is refused when the case is resolved, so `nanopnp validate
  case` exits 3 on it where it exited 0; `run` refused it at stage 6 before, with the same exit
  code. The text names REV-62, deferred to v0.6.
- **Breaking:** The refusal texts of `inputs.mesh`, `inputs.charge` and `inputs.eps_r` named by
  store hash, of `numerics.nonlinear.strategy: hybrid` and of `numerics.nonlinear.damping:
  backtracking`, and the configuration reason of `numerics.mesh.backend`, name their requirement
  rather than a release that has shipped. Exit codes do not change (VER-47).
- Internal `pipeline.checks._UNCONSUMED_INPUTS` and `_UNREAD_CHARGE_KEYS`, both empty, are removed
  with their refusal loops. `validation.modularity.VERSION_LITERAL` matches any `vX.Y`.

## [0.5.0-alpha.5] - 2026-10-06

WP39: the backend registries (`SPECIFICATION.md` §5.1, §5.3.1, §5.5; §8.2.8 H5 to H7, H11, H12;
§8.2.9 I3). The mesher, linear solver and stabilisation mode each become a registry in uniform
shape; `numerics.mesh.backend`, `numerics.linear.solver` and `numerics.stabilisation` become
strings validated against them. It fixes `MOD-06`, `MOD-07` and `MOD-16`, asserts H6's target
acyclic `top` relation, and resolves REV-05, REV-36, REV-37 and REV-38, discharging VER-66,
QR-14, IF-03 and QR-11. `core/public.py` empties both upward layering lists. No number moves, and
no stage key changes (VER-62).

### Added

- **Backend registries**: `nanopnp.mesh.meshers` (`register_mesher`, `registered_meshers`,
  `create_mesher`), `nanopnp.numerics.linear` (`register_solver`, `registered_solvers`,
  `create_solver`), matching `nanopnp.physics.stabilisation`.
- **`nanopnp.core.public`** holds `__version__` and `PUBLIC` (REV-05).
- **Subpackage acyclicity**: VER-61 asserts that the `top` subpackage import relation has no
  components of more than one subpackage (H6).

### Changed

- **Breaking:** The JSON schema of `numerics.mesh.backend`, `numerics.linear.solver` and
  `numerics.stabilisation` is now `str` rather than a closed enumeration. Every valid document
  remains valid; unregistered values are refused by `check_document` and on validation (F4).
- **Breaking:** Internal `numerics.linear.AVAILABLE_SOLVERS` and `mesh.generate.gmsh_backend` are
  removed, and `mesh.generate.mesh_shape` moves to `mesh.meshers.mesh_shape` (IF-01, D2).
- **Stage-6 recipe:** a mesher whose settings name an entry every backend shares (`backend`,
  `wall`, `table`, `grading`, `gate` or `exclusion`) is refused rather than merged over it, which
  would key two different meshes alike.
- **Gmsh session cleanup:** A borrowed session leaves the caller's logger untouched (REV-36).
  Failure of `gmsh.initialize()` raises `GmshInitialisationError`, translated to
  `MissingExtraError` naming `gmsh` and the initialisation's own remedy (REV-37). Each undo step
  is recorded once its change is made and every one runs, in reverse order, so a session this
  module opened is finalised even when the setup fails, a borrowed session's model is never removed
  in place of one that was never added, and a cleanup failure is a note on the error in flight
  rather than raised over it (REV-38).

## [0.5.0-alpha.4] - 2026-10-06

WP38: the `io` split (`SPECIFICATION.md` §5.1; §8.2.8 H1, H6, H12; §8.2.9 I3). `io` is the base
layer, directly above `core`, and a new subpackage, `nanopnp.pipeline`, is the assembler above the
stages. It fixes `MOD-04`, `MOD-15`, the `io/case.py` part of `MOD-13`, and `MOD-03`, whose only
upward edge left is `cli -> nanopnp`. It resolves REV-03, REV-27, REV-54 and REV-63, extending
VER-45, VER-61, VER-64 and VER-65. No number moves, and no artefact key changes (VER-62).

### Added

- **`nanopnp validate case <file>`** loads and resolves a case and makes every check a run makes
  before it meshes, printing the model, the stabilisation and the stages a run would walk; a
  refusal exits 3 with a run's text. `--json` prints the same as an object (REV-27).

### Changed

- **A stage is handed the resolved case.** `StageInputs(case=…)` is `StageInputs(resolved=…)`, a
  `ResolvedCase` the assembler builds once, and `solve.state.restore` takes `resolved=`. Anyone
  implementing `Stage` reads `inputs.resolved` rather than resolving `inputs.case`.
- **`ResolvedCase.physics_model()` and `.model_declaration()` are removed.** The declaration and
  the essential boundaries are the fields `ResolvedCase.declaration` and
  `ResolvedCase.essential_boundaries`, and `physics.models.case_model(resolved)` builds the model.
- **`load_case` and `loads_case` refuse an inf-sup-unstable element pair**, and an unregistered
  model, stabilisation mode or linear solver, when the case is loaded rather than when it is
  resolved; the text is unchanged (NUM-03, IF-03). The desktop shell's commit refuses them too
  (QR-11). A document with an uninstalled correction or parameter file reports that first, alone.
- **`nanopnp run --upto X` walks the stages X reads, and no others** (REV-63): `--upto protonation`
  on example 07 is `case`, `structure`, `protonation`. `--upto materials` therefore no longer
  meshes or builds the charge. Each stage is handed only the artefacts it declares; `solve`
  declares `charge`, and `qoi` and `report` declare `mesh` and `charge` (FR-27, VER-64).
- **`pipeline.run.stored_upstream` takes `feeding=`**, the stage whose inputs it gathers (`"solve"`
  by default), instead of walking to `materials`.
- The solution-field names `POTENTIAL`, `VELOCITY`, `VELOCITY_AXIS`, `PRESSURE` and
  `PRESSURE_MEAN` live in `nanopnp.io.vocabulary` (REV-03). `physics.models` no longer exports
  `VELOCITY_AXIS` or `PRESSURE_MEAN`.
- Six of `PUBLIC`'s module strings move: `load_case`, `loads_case` and `resolve` are at
  `nanopnp.pipeline.case`, and `run_case`, `run_document` and `RunResult` at
  `nanopnp.pipeline.run`. Their meaning is unchanged, and `from nanopnp import …` is unaffected.
  The type-checker mirror is checked module by module (REV-54, VER-45).
- No import path is kept at an old location (IF-01: internal paths are not API):

  | Was | Is |
  |---|---|
  | `nanopnp.io.case`'s `load_case`, `loads_case`, `resolve`, `CaseStage`, `GRID_SPACING_RANGE_NM` | `nanopnp.pipeline.case` |
  | `nanopnp.io.case`'s `registry_options`, `options_at`, `PROFILE_KEYS`, `SMEARING_KEYS`, `PROTONATION_KEYS` | `nanopnp.pipeline.checks` |
  | `nanopnp.io.case`'s `ResolvedCase`, `ResolvedStructure`, `ResolvedProtonation`, `SOLVE_IRRELEVANT_PROVENANCE`, `parse_chains` | `nanopnp.io.resolved` |
  | `nanopnp.io.case`'s `UnknownCasePathError`, `FieldReference`, `field_at`, `case_fields`, `schema_default`, `field_description`, `field_bounds`, `value_at`, `substitute`, `with_profile`, `with_section`, `NEUTRAL_SECTIONS`, `SEQUENCE_INDEX` | `nanopnp.io.case_paths` |
  | `nanopnp.io.case.build_model` | `nanopnp.physics.models.build_case_model` |
  | `nanopnp.io.run` | `nanopnp.pipeline.run` |
  | `nanopnp.io.reproduce` | `nanopnp.pipeline.reproduce` |
  | `nanopnp.io.fields` | `nanopnp.post.export` |
  | `nanopnp.mesh.primitives`'s `POTENTIAL`, `VELOCITY`, `VELOCITY_AXIS`; `nanopnp.physics.models`'s `PRESSURE`, `PRESSURE_MEAN` | `nanopnp.io.vocabulary` |

## [0.5.0-alpha.3] - 2026-10-06

WP37: the cycle cuts outside `io`, the exit codes, and the backend guard (`SPECIFICATION.md`
§8.2.8 H1, H3, H6, H11). It fixes `MOD-05` of the modularity findings log and works toward
`MOD-03`, discharging VER-65 under QR-13 and extending VER-61. No number moves: the moves change no
arithmetic, and no artefact key changes (VER-62).

### Changed

- **A new subpackage, `nanopnp.numerics`, holds the solver kernel**, below the weak forms and the
  ladder (H11). Every module-scope import that pointed up the layer order outside `io` is cut, so
  the five-subpackage cycle `MOD-03` measured outside `io` is gone; only `cli -> nanopnp`, which
  closes no cycle, is left, for WP39. Nothing in `PUBLIC` moves, and
  no import path is kept at an old location (IF-01: internal paths are not API). Anyone who
  imported a moved module should import it from its new home:

  | Was | Is |
  |---|---|
  | `nanopnp.solve.gates` | `nanopnp.numerics.gates` |
  | `nanopnp.solve.linear` | `nanopnp.numerics.linear` |
  | `nanopnp.solve.newton` | `nanopnp.numerics.newton` |
  | `nanopnp.physics.measures` | `nanopnp.numerics.measures` |
  | `nanopnp.mesh.distance` | `nanopnp.physics.distance` |
  | `nanopnp.mesh.profile` | `nanopnp.geometry.profile` |
  | `nanopnp.materials.fields`, except `blend` and `nearest_solid_permittivity` | `nanopnp.charge.dielectric` |
  | `nanopnp.mesh.primitives.TOL_NM` | `nanopnp.geometry.tolerance.TOL_NM` |
  | `nanopnp.physics.models`'s `POTENTIAL`, `VELOCITY`, `VELOCITY_AXIS`, `CoupledBoundaries`, `DEFAULT_BOUNDARIES` | `nanopnp.mesh.primitives` (`physics.models` still re-exports the last three) |
  | `nanopnp.cli.errors` | `nanopnp.core.errors` (`nanopnp.cli.errors` is removed) |

- **The exit-code table and `classify` live in `nanopnp.core.errors`** (`MOD-05`), so the sweep
  runner, the example walker and the desktop shell no longer import the CLI. The codes are
  unchanged (VER-47).
- **`resolve_wall_size` and `case_debye_length_nm` take `permittivity_0`**, the case's
  `eps_r,f0`, as a keyword argument, so meshing reads no correction file of its own. Stage 6 and
  the mesh stage pass `resolved.electrolyte.permittivity_0`; a sweep plan reads the same number
  from the parameter file.
- `ResolvedCase.model_declaration()` returns the case model's declaration, beside
  `physics_model()`.

### Added

- **VER-65, the backend guard** (QR-13, H3): the subpackages that import NGSolve or Netgen, in any
  of the four kinds, equal the `backend:` list of `docs/project/modularity-layering.yaml`, twelve
  of them. A new one fails naming the module and the line; one that stops fails until the record
  shrinks.
- **VER-61's upward ratchet**: the module-scope edges pointing up the layer order equal the file's
  `upward:` list, so an import cut by moving it under `TYPE_CHECKING` cannot come back unnoticed.
  It holds the nine edges into `io`, which WP38 cuts, and `cli -> nanopnp`.
- **VER-61's deferred ratchet** (§8.2.8 H12): the edges pointing up the layer order from an import
  inside a function equal the file's `deferred_upward:` list, so a cut cannot come back as a
  deferred import (WP37 D12). It holds `gui -> nanopnp`. Every row of either ratchet names its
  finding.
- **The review register** (§8.2.8 H12): `docs/project/review-findings.md`, `REV-nn`, with
  `docs/project/review-items.md`, keeps what a work package's implementation or review leaves
  open until it is resolved. VER-63 checks it.
- **The commit gate's prose rule** treats `SPECIFICATION.md` and the findings reports as read by
  tests, so an edit to a ruling or a finding's heading runs VER-63 (REV-10). `CLAUDE.md` exempts
  `scipy` from the import rule and one `%` over a whole numeric array from the f-string rule
  (REV-21, REV-22).

## [0.5.0-alpha.2] - 2026-10-05

WP36: the stage protocol and the walk (`SPECIFICATION.md` §8.2.8 H1). It fixes `MOD-01`,
`MOD-02` and `MOD-12` of the modularity findings log, discharging VER-64 under FR-27 and IF-01.
Every walk computes what it computed before: the order, the keys and the work are unchanged
(VER-62).

### Changed

- **`nanopnp.Stage` gains `key(inputs)`**, returning the artefact `run` will produce without its
  payload. **Break:** a stage written outside the package must now define it. The case and
  materials stages define it too, and their `run` returns their `key`.
- **The walk reads each stage's facts from the registry.** `StageDescription` gains six required
  keyword-only fields: `takes_workspace`, `takes_store`, `key_is_artefact`, `weight`,
  `needs_section` and `optional_inputs`. `registered_stages()` descriptions and
  `nanopnp stage --list --json` carry them, an additive change. A description built by hand must
  now give all six.
- **A stage whose case drops one of its required inputs is not walked**, and naming it as the
  walk's target is refused, naming the input. `optional_inputs` lists the inputs a stage runs
  without; every built-in stage declares the ones a case can drop, so no built-in walk changes.
- **The walk runs the stages in registration order**, read by the new
  `nanopnp.core.stages.walk_order()`, with the case stage registered first. A stage registered
  later is walked after the built-in ones.
- **`register()` refuses more**: an input that is neither `case_path` nor a stage registered
  before it, a progress weight that is not finite and positive, and an optional input that is not
  one of the stage's inputs. A walk refuses a `needs_section` that names no case section.

### Removed

- `nanopnp.io.run`'s `PIPELINE`, `PAYLOAD_FREE`, `STRUCTURE_STAGES`, `WORKSPACE_STAGES` and
  `STORE_STAGES`. They were never in `PUBLIC` (IF-01), but anyone who imported them should use
  `walk_order()` and `describe(name).<fact>` instead.

### Added

- **VER-64, stage conformance**: every registered stage defines `describe`, `key(inputs)` and
  `run(inputs, *, progress, cancel)`, read from the syntax tree. Each declared fact is checked
  against the code it describes, and `io/run.py` writes no collection of stage names.
- **The `PUBLIC` mirror check** (`MOD-12`, under VER-45): `nanopnp.PUBLIC` and its
  `TYPE_CHECKING` re-exports name the same set.

## [0.5.0-alpha.1] - 2026-10-05

WP35: the modularity exploration (`SPECIFICATION.md` §8.2.7 G1, G4, G10). It measures the
architecture against FR-16, FR-20, FR-27, QR-13, QR-14, ADR-002 and ADR-005 and logs 17 findings,
`MOD-01` to `MOD-17`, for the author to rule. It refactors nothing: every file of `src/`, `data/`
and `examples/` computes as it did at `v0.4.0`.

### Added

- **The modularity report** (`docs/project/modularity.md`) and its findings log
  (`docs/project/modularity-findings.md`), with the measurements page generated from
  `nanopnp.validation.modularity` on every documentation build.
- **VER-61, the layering guard**: the subpackage import relation, read from the syntax tree in
  four kinds, equals `docs/project/modularity-layering.yaml` in both directions, and module-level
  imports stay acyclic.
- **VER-62, the number-stability golden**: seven gated walks assert their quantities against
  values recorded on `v0.4.0`'s tree, keyed by the deployed mesh: at 10⁻⁸ relative on a recorded
  mesh, and at a tolerance derived from the measured spread between recorded meshes (capped at
  10⁻³) on an unseen one, except in the pinned reference environment, where an unseen mesh fails.
  `nanopnp.validation.stability` holds the mechanism for any later golden. The largest drift per
  walk, and which comparison it answered, is printed at the end of a run.
- **NumPy's SIMD dispatch is capped at `X86_V3`** in CI and the commit gate
  (`NPY_DISABLE_CPU_FEATURES`), so every x86-64 Linux leg deploys the same PDB-derived mesh.
- **VER-63, the findings-log check**: every `docs/**/*findings.md` is parsed and checked, and a
  log whose header says `closed` refuses a row that is not terminal.

### Changed

- `.github/scripts/prose-only.sh` reads a `*findings.md` as not prose, so a ruling edit runs the
  check that reads it.

Discharges VER-61, VER-62 and VER-63.

## [0.4.0] - 2026-10-04

**Phase 3, the charge pipeline.** A PDB entry, or a supplied PQR, is protonated with PDB2PQR and
PROPKA, and its fixed charge is deposited on the deployed mesh as the closed-form azimuthal mean of
each atom's Gaussian. It is gated for conservation per plane and handed to the solve. The run goes
from a structure to a current. VAL-06 compares our Poisson with APBS on 2WCD: max 0.41 %, rms
0.10 % and axis 0.23 %, against 3 %, 1 % and 1.5 %. The phase closes on its Tier 1 and Tier 2
evidence. The ensemble legs that need the author's archive are carried to Phase 6
(`SPECIFICATION.md` §8.2.5 E1, §8.2.6 F1). The end-of-phase report is in
[docs/plans/phase-3/phase-3-charge-pipeline.md](records/plans/phase-3/phase-3-charge-pipeline.md).

The release gathers nine work packages, each tagged except the last:

- WP26, the physics-model interface (`v0.4.0-alpha.1`);
- WP27, protonation and the PQR artefact (`v0.4.0-alpha.2`);
- WP28, fixed-charge deposition on the deployed mesh (`v0.4.0-alpha.3`);
- WP29, VAL-06 against APBS (`v0.4.0-alpha.4`);
- WP30, the derived dielectric and the ion-exclusion shell (`v0.4.0-alpha.5`);
- WP31, the charge pipeline in the desktop shell (`v0.4.0-alpha.6`);
- WP32, documentation increment 3 and example 07 (`v0.4.0-alpha.7`);
- WP33, the test suite's duration (`v0.4.0-alpha.8`);
- WP34, the phase close, described here and tagged `v0.4.0` alone (§8.2.5 E5).

### Added

- **A golden's case identity names a deposited charge and a derived `χ`** (VAL-03; §8.2.5 E3;
  closes OPN-07). A depositing case's identity carries the structure, the protonation and the
  kernel's parameters. A deriving case's carries the dielectric transition and the structure, and
  a non-zero `charge.exclusion_offset_nm` now moves any case's. pH, force field, titration,
  `smearing.sharpness`, the structure and a PQR's contents move it. The export lattice's spacing,
  the element order and the protonation gates' tolerances do not. Non-producer identities, every
  solve key and `fields.charge` are unchanged. `nanopnp validate case-hash` on a `structure:` case
  needs the `structure` extra and its files on disk; `validate compare` and `export-golden` read
  the structure and protonation the run recorded instead.
- `Measures.weight_extra_order`, the seam NUM-07's measurement runs through. No case key reaches it,
  and at 0 every form is unchanged. The measurement is in the NUM-07 NOTE. One extra quadrature
  order for the `r` weight leaves VER-18's finest-pair rates unchanged and lowers its error at fixed `h`. On
  example 05 it moves no compared number by more than 7.6 × 10⁻⁸ relative. Phase 6 decides.
- `SPECIFICATION.md` §8.2.5 (E1–E5) and §8.2.6 (F1–F6), and the Phase 3 end-of-phase report.

### Changed

- **The phases are re-planned** (§8.2.6). Phase 4 is polish and user testing (v0.5), opened by an
  exploration of the architecture's modularity. Phase 5 is the graphical interface (v0.6). The
  validated release is Phase 6 (v0.7). Stable v1.0 follows, its content the author's (OPN-08). The
  repository's mentions of the validated release now say v0.7 and Phase 6, including FR-21's
  `geometry.analyte` refusal, which now names v0.7.
- **The case schema and the public API may change in any phase before v1.0** (§8.2.6 F4,
  superseding "stable from v0.2 onward"). Each break will be listed here with its migration.
- `with_section` stays out of `nanopnp.PUBLIC`. Phase 4's API pass reviews it with the rest of the
  surface.

### Removed

- `.github/scripts/renumber-tags.sh`, which ran once on 30 September 2026. Re-run after Phase 4's
  first tag, it would retire live tags. `.github/renumbered-tags.txt` is removed too: `release.yml`
  now checks `CITATION.cff` against the version only for the highest milestone tag, so
  re-dispatching an older milestone's release no longer needs a list of exceptions (§2.7,
  Versioning NOTE). The stray retired tag `v0.5.0-alpha.5` is deleted from origin, and the
  `v0.5.0` names are now Phase 4's (§8.2.5 E2, §8.2.6 F2).

## [0.4.0-alpha.8] - 2026-10-03

WP33: the tier 1–2 suite's duration cut without losing a check, under the §7.6 NOTE on a gated
test's runtime. Serial test time 1,508.9 s → 1,334.5 s, and the four-worker wall 458 s → 394 s.
No kept test's tolerance or oracle changes; seven duplicated tests are removed and one recorded
test is `slow`, as listed below.

### Changed

- **Planning a sweep is faster**: the §8.3 reference sweep's 3,675 members plan in 7.0 s rather than
  12.3 s. A correction file's cached parse is copied structurally rather than with `copy.deepcopy`,
  and a case field's validator is built once per declared type (VER-36's assertions unchanged).
- **The shared 2WCD seed runs to the default-size mesh**, and the protonation starts from stage 1,
  so under `pytest-xdist` PROPKA no longer waits for the density. Each seeded module asserts the
  stages it reads `cached`.
- **VER-58 computes each mesh, lattice and closed form once** and is split into two files; the
  ClyA reference mesh is generated once per session; the duplicated climbs of the stabilised-mode,
  solution-state and VER-55 files are shared or coarsened where their gates allow (VER-34, VER-42,
  VER-49, VER-55, VER-58, VER-59, NUM-12, NUM-14, NUM-17).
- **`uv run pytest` is the development selection**: it leaves out the 54 `extended` tests, the
  executed examples and the 2WCD walks, and runs in 168 s on four workers rather than 394 s.
  `uv run pytest --extended` is the whole of Tiers 1–2. CI runs it on every push, on every leg, and
  so does `.claude/hooks/gate.sh run` before a skill pushes; the commit hook runs the development
  selection (§7.6 NOTE, VER-46).
- VAL-05's recorded frozen-case conductance on 2WCD is `slow`.

### Removed

- Seven Tier-1 tests whose claim another test on every push already gates on the same input: a
  refactor pin on the wall size, the profile fixture's digest and conditioning, the packaged
  correction file's existence, the example-tag literal, and two schema-constant checks.

## [0.4.0-alpha.7] - 2026-10-03

WP32: documentation increment 3, the charge pipeline documented and executed (QR-15 in part), the
seventh package of Phase 3 and its phase criterion 7. No weak form, gate, tolerance or case key
changes. Stage 7's artefacts stop recording wall-clock time, and their schema versions move to v2.

### Added

- **The guide page *From a structure to a charge*** (`docs/guide/charge.md`): protonation and its
  keys, `inputs.pqr` and the `.pqr` export, the deposit and why it is not interpolated, the
  conservation report and where to read it, the two FR-15 switches, and which models take a charge.
  *Charge and permittivity fields* becomes the supplied-field page, and the case-file, provenance,
  concepts, geometry, desktop and physics-model pages link the new one.
- **Example 07, from a PDB entry to a charged run** (VER-46). The prepared 2WCD entry walks every
  stage to an ePNP-NS solve, exports its PQR and its charge, deposits the same charge from the PQR
  supplied back, turns both FR-15 switches on, and shows the exported lattice refused by stage 7's
  quadrature-agreement check when supplied back through `inputs.charge`. Its test asserts `Q_net`
  against the PQR's charge column, each conservation leg and worst plane against its tolerance,
  `t₊ > ½`, the FR-23 route agreement, the PQR's byte-identical deposit, and the switches'
  deviations.
- **The examples' executor mirrors a sibling example** that a command names by `../`, so example 07
  runs example 06's `prepare.py` rather than a copy of it.

### Changed

- **Stage 7 records no wall-clock time** (VER-23). `deposit.npz`, the `charge-grid` summary and the
  `charge` summary drop their `seconds`; the timings go to the log, and the stage's total stays in
  the run record. The same deposit now writes the same bytes, and two charged runs of one case share
  a manifest. Stage 7's schemas move to `nanopnp/fields/v2` and `nanopnp/charge-grid/v2`, so an
  entry stored before this release is a cache miss and stage 7 runs once more, rather than serving
  the old timings into a new manifest.
- **The case editor's bounded numbers** (VER-60). A bounded integer is a `QSpinBox` stepping by
  one, and a field that admits `null` is never a spin box, which cannot say "unset". No field of
  today's schema changes widget.

### Removed

- `ChargeWidget.build` and its `store` argument, which nothing called: the window builds the charge
  through the Geometry tab and calls `follow`.

## [0.4.0-alpha.6] - 2026-10-02

WP31: GUI increment 3, the charge pipeline surfaced in the desktop shell (IF-09, QR-10, QR-11), the
sixth package of Phase 3 and its phase criterion 6. No weak form, gate, tolerance, stage key or case
key changes; every number the shell shows is read from a stage's own artefact.

### Added

- **The Charge tab.** *Build charge* runs stages 1 to 7 (`upto: charge`) on the Geometry tab's run
  control, and the tab shows four panes. *Protonation* shows the titratable groups of each frame,
  with applied charge, pKa, expected charge, the recorded unapplied states, per-chain differences
  and warnings. *Charge map* shows the export lattice in the model frame, reduced by
  trapezoid-weighted block means that keep its recorded charge to 10⁻¹², on a diverging scale
  centred on zero, with the worst planes marked. *Deployed field* shows the coefficient the solve
  assembles, ρ or the derived χ, drawn by the render child into `viewer/charge.*` and
  `viewer/chi.*`. *Conservation* shows each leg against its recorded tolerance, and a leg not run
  with its reason.
- **Bounded numbers and *Add section* in the case editor.** A number whose schema declares both
  bounds, such as `charge.ph`, is a spin box over exactly that range, and it writes only on an
  edit. *Add section* writes an empty section, for the sections whose empty form resolves exactly
  as their absence (`io.case.NEUTRAL_SECTIONS`, today `charge` alone).
- **The probe carries PDB2PQR and PROPKA** (RSK-13, CON-11). `--selftest` protonates
  `GLU 18`–`LEU 26` of 2WCD chain A, shipped as `data/structures/2wcd-a-18-26.pdb`, at pH 2 and
  pH 8, and requires 0 e and −3 e. A missing PDB2PQR data tree fails naming `pdb2pqr`. Charges that
  ignore the pH, or a missing `propka.cfg`, fail naming `propka`. The licence notice gains both,
  and PDB2PQR's own dependencies.
- **VER-60.** The views, the render child and the probe at Tier 1 on a charged tube and the 2WCD
  fragment, and the prepared 2WCD dodecamer at Tier 2: its picture carries −60 e to 10⁻¹², its
  conservation view is its record, and its protonation view shows −60 e, no chain difference and
  `CYS 285` and the `LYS 8` N-terminus unapplied in every chain.

### Changed

- PROPKA, MDAnalysis and GridDataFormats are collected into the bundle as source files rather than
  into its module archive, so that each LGPL component can be replaced in place (ADR-004's
  packaging NOTE).
- The IF-09 vocabulary check matches `propka` only as a string literal, and gains `CHARMM`,
  `PEOEPB` and `SWANSON`.

## [0.4.0-alpha.5] - 2026-10-02

WP30: the dielectric field and the ion-exclusion shell (FR-15), the fifth package of Phase 3. Both
switches stay off by default, the validated model, and at 0 every key and record is unchanged.

### Added

- **The ion-exclusion shell** (`charge.exclusion_offset_nm`, `a`). Stage 5 dilates the profile by
  `a` with round joins, closes it by `2h_c`, fills and records any pocket it encloses, resamples
  its ring at arc length near `h_c`, and gates the ring. The shell is a fourth domain, `exclusion`, carved against an unchanged membrane. `wall`
  moves to its outer surface, so the no-slip and no-flux surfaces and the PHY-02 distance source
  move with it. Its seams are `interface`. It is meshed at the wall size, and on netgen each of its
  `wall` edges is cut into `⌈L/(1.1 h)⌉` equal segments, so it meshes at every wall target the
  salt range resolves to, 3 M included. An offset that closes the
  constriction is refused naming the z interval, and so is an outer surface deeper than
  `max(h_c²/a, a/100)` inside the offset.
- **The derived solid fraction** (`charge.dielectric_transition_nm`, `δ`). Stage 7 builds
  `χ = S(s/δ + 1/2)`, a C¹ cubic step over the signed distance to the profile's water-facing part,
  on a `δ/20` lattice, with every solid but the protein held at 1. It is gated by VER-30's range
  and registration gates, and the solve, the restore and the export read it from stage 7's
  artefact.
- **VER-59.** The goldens of the zero-key case, recorded before the code changed
  (`tests/tier2/test_exclusion_keys.py`). The shell's geometry and refusals, and the dielectric's
  step, gates and refusals, at Tier 1. Gauss's law across a generated shell on a cylindrical tube at
  Tier 2, to 1.3e-4 against 1 % (`tests/tier2/test_exclusion_stern.py`). VER-31's slab rebuilt from
  a generated shell. 2WCD with the shell meshed at 0.15 M and at 3 M, and with both switches walked
  to stage 12.

### Changed

- `exclusion`'s mean `χ` is held below 1/2 rather than 0.1, for a supplied `χ` as for a derived
  one (VER-30).
- The case refuses either key beside `inputs.mesh` or without a profile, `δ` beside
  `inputs.eps_r` or a model declaring no solid fraction, `0 < δ < h_c` and `0 < a ≤ 2h_c`. The
  "not delivered" refusal of the two keys is gone.

## [0.4.0-alpha.4] - 2026-10-01

WP29: VAL-06, Poisson against APBS, the fourth package of Phase 3 and the third leg of its gate.

### Added

- **VAL-06's driver**, `nanopnp.validation.apbs`. It gives APBS 3.4.1 our electrostatic problem
  as maps on one cubic grid. Stage 7's export lattice goes on as hat weights, conserving its charge
  and first moments to round-off. The assembled permittivity goes on as three staggered maps, each
  edge the harmonic mean of eight samples. Our solution goes on the box faces (`bcfl map`). The
  driver runs APBS and samples both potentials on the probes: nested-grid nodes in the fluid, at
  least 0.3 nm from every solid and 0.4 nm inside the faces. A box that would cut the charge is
  refused, naming the face. An APBS run that fails or hangs is named, with the end of its log.
- **The gated leg** (`tests/tier2/test_val06_2wcd.py`). `poisson` is solved at `P2` and `P3` on
  the protonated 2WCD and compared with APBS at 0.1 nm. The refinement budget (APBS at 0.1 against
  0.2 nm, plus ours `P3` against `P2`) must lie within half the tolerance, and the charge must
  move the probes by at least 10 `τ_rms`, before the agreement is read. The tolerance is 3 % max,
  1 % rms and 1.5 % on the axis, and 2WCD measures 0.41 %, 0.10 % and 0.23 % (`SPECIFICATION.md`
  §7.4, the NOTE on VAL-06). The report is written as JSON.
- **A closed-form benchmark** (`tests/tier2/test_val06_ring.py`): a Gaussian ring in a grounded
  dielectric sphere, summed as a three-region Legendre series. APBS and our `P2` are each held to
  half the tolerance of it, and eight broken constructions of the maps must each exceed that.
- Under `-m slow`: the recorded leg, with APBS's own `spl4` charge and `smol` surface from the PQR
  and our membrane imposed, compared per probe ring. Also a focused 0.05 nm grid, which measures
  APBS's order at 1.6 (`knowledge/07-software-stack/03-charge-and-electrostatics.md`). At Tier 3, recorded: the ClyA-AS ensemble from the
  archived PQRs (`tests/tier3/test_val06_archive.py`).
- The test-only dependency group `apbs` (`apbs-binary` 3.4.1.1 on Linux x86_64 and macOS), a
  default group so that the gate runs VAL-06. It never reaches a wheel (CON-07).

### Changed

- CI sets `NANOPNP_REQUIRE_APBS=1` on every leg but Windows, so VAL-06 fails rather than skips
  where the wheel exists. Windows has none, and skips by name under `-rs`.
- The driver's three refusals (`BoxError`, `ApbsError`, `Val06Error`) exit 4, as gates. The
  VER-32 enumeration now counts `AssertionError` as a root, which it had missed.

## [0.4.0-alpha.3] - 2026-10-01

WP28: fixed-charge deposition on the deployed mesh and its gates (FR-13, FR-14, QR-03's producer
path; retires RSK-08), the third package of Phase 3.

### Added

- **Stage 7 deposits the fixed charge.** The `charge` stage sums PHY-16 step 5's closed-form
  azimuthal mean of each atom's 3D Gaussian over the `protonation` artefact's atoms and frames, on
  a 0.005 nm (r, z) export lattice in the model frame, each atom renormalised to its own charge. It
  deposits the sum on the deployed mesh by `r`-weighted L² projection, as element-wise
  polynomials of the potential's order, so the assembled source is the lattice's integral against
  every test function (PHY-16 NOTE on the deposition, VER-58).
- **Its gates**: the producer leg (lattice against `Q_net`), the consumer leg (mesh against
  lattice), the quadrature agreement and the boundary ring, and the cumulative charge below 12
  planes compared with the source atoms in closed form, for the lattice and for the mesh, each at
  10⁻³ (VER-01, VER-02; §4.4 NOTE on the producer path). Lattice charge falling on no element, or
  less than half of `Σ|q_i|` centred in the solids, is refused naming its location or the share and
  the frame shift (QR-12).
- The lattice is its own cached artefact, `nanopnp/charge-grid/v1`, keyed without the mesh, so a
  change of mesh size or element order re-deposits without re-summing.
- `nanopnp stage charge CASE --export X.yaml` writes the lattice as a `field1` document and its
  `.npz`, which reads back through `inputs.charge` to the same digest; `.dx`, `.mrc` and `.ccp4`
  write the grid (IF-05).
- The manifest's Charge group records `Q_net`, the conservation report, the solid share, each
  material's charge, the lattice and deposit sizes, and the timings (FR-25).

### Changed

- **A `structure:` or `inputs.pqr` case solves charged.** Where the case protonates and its model
  declares `fixed_charge`, a walk runs `protonation` and `charge`; otherwise the manifest records
  them as not run, with the reason (WP27 D3 retired). `inputs.pqr` beside a model without a fixed
  charge is refused naming the model.
- The solve, the restore of a solved state and the `rho_fixed` export read a deposited charge only
  from stage 7's artefact; a producer case handed none is refused naming stage 7. The stage-7
  artefact names the `protonation` and `charge_grid` artefacts among its inputs.
- `charge.smearing.sharpness` is read, a switch whose validated default is 0.5, and
  `charge.smearing.grid_spacing_nm` a configuration value; a spacing above half the narrowest
  kernel width is refused naming the atom. `charge.smearing.axis_cutoff_nm` away from its default is
  refused naming PHY-18, and either smearing key is refused beside `inputs.charge` or where the case
  has nothing to deposit.
- The PHY-16 NOTE on the reference's 2D construction is corrected: the two constructions differ
  pointwise at first order in `w_i/r_i`, odd about each atom, and carry the same charge and z-marginal.

## [0.4.0-alpha.2] - 2026-10-01

WP27: protonation, the PDB2PQR driver and the PQR artefact (FR-12; adds to IF-03, FR-27, QR-12),
the second package of Phase 3.

### Added

- **A `protonation` stage**, the first half of stage 7, runs PDB2PQR 3.7 with PROPKA on every frame
  of stage 1's ensemble with PHY-16 step 3's flags at `charge.ph` and `charge.forcefield`, and emits
  a per-frame atom table in stage 1's frame: each atom's charge and radius, `Q_net` per frame, and
  every titratable residue's charge, histidine tautomer and PROPKA pKa. A state PDB2PQR cannot apply
  under CHARMM, `CYS 285` of 2WCD and a terminal pKa among them, is recorded as unapplied, derived
  from PROPKA's groups and never from the log (PHY-16 step-3 NOTE). It shares the number 7 with
  `charge`, so stages 8 to 12 keep their numbers (§5.2). Until WP28's deposition reads it, a walk
  runs it only when it names it, as `nanopnp stage protonation` (VER-57).
- Each frame is cached under its own key, the digest of the heavy-atom PDB PDB2PQR is given, so a
  changed frame selection re-protonates only the frames it adds. PDB2PQR and PROPKA's warnings are
  collected, counted and logged once each.
- **`inputs.pqr` runs**: a PQR of one frame, or one `MODEL` per frame, read by PDB2PQR's fixed
  columns with a whitespace-separated fallback, and refused naming the line where the two disagree.
  Beside `structure:` each frame is registered to its stage-1 frame to 0.01 Å, and a frame count,
  a residue or a frame that does not match is refused naming the frame. It needs no extra.
- `nanopnp stage protonation CASE --export X.pqr` writes the artefact as a PQR in stage 1's frame,
  which supplied back through `inputs.pqr` gives the atom table bit for bit (IF-02 export NOTE).
- The manifest's Charge group records the protonation: `Q_net` per frame beside the structure's
  `variant`, the force field, pH, titration, PDB2PQR and PROPKA versions, the unapplied states, the
  radii checked against the stage-2 CHARMM table, and the registration. PROPKA's version is
  recorded among the distributions.

### Changed

- `charge.ph` is a number in [0, 14], and `charge.forcefield` one of `CHARMM`, `PEOEPB` and
  `SWANSON`: AMBER, PARSE and TYL06 give charged atoms a zero radius. `charge.titration` and
  `charge.forcefield` are switches whose validated defaults are `propka` and `CHARMM`, listed as
  deviations when set otherwise.
- A case carrying `charge:` resolves. `charge.ph` away from its default is refused beside
  `titration: none`; a protonation key away from its default is refused beside `inputs.pqr` or
  `inputs.charge`, or where the case has nothing to protonate; and `charge.smearing`,
  `charge.exclusion_offset_nm` and `charge.dielectric_transition_nm` away from their defaults are
  refused naming the stage that will read them (WP28, WP30).
- A protonation gate exits 4; a malformed or mismatched `inputs.pqr` exits 3 (IF-02).

## [0.4.0-alpha.1] - 2026-09-30

WP26: the physics-model interface (FR-20, QR-14), the first package of Phase 3.

### Added

- **A model is one class and a declaration.** `register_model(name, builder, declaration)`
  registers a model with a `ModelDeclaration` readable before anything is built: the options its
  builder takes, the switch values it honours, whether it carries solids, which supplied
  coefficients it accepts, whether it reads the PHY-02 distance field, the continuation strategies
  it admits, the quantities it provides, and whether it solves transport. Case validation, the
  mesh gate, the solve, stage 11, the IF-07 export and the GUI read the declaration and the built
  model's members, and no longer the model's name or class (§5.4.3 NOTE, VER-56).
- `PhysicsModel`, `TransportModel`, `ModelDeclaration`, `register_model` and `registered_models` are
  public (IF-01).
- **`poisson` runs from a case file**: electrostatics over the whole domain with the membrane and
  protein at their `physics.solid_permittivities`, the fluid at `ε_r,f⁰`, and `inputs.charge` and
  `inputs.eps_r` accepted. It is the configuration VAL-06 compares with APBS (PHY-21 NOTE).
- **`pb` and `pb-linear` run from a case file** on a mesh with no solid domain, with the Debye
  length of the case's own salt, temperature and `ε_r,f⁰`. A salt that is not symmetric
  monovalent is refused (FR-19).
- A developer page, *Adding a physics model*, walks `poisson` through the interface.

### Changed

- `nanopnp.physics.models.register(name, builder)` is replaced by
  `register_model(name, builder, declaration)`: a model cannot be registered without saying what it
  admits. A builder must return a model under the name it is registered by, and only `epnp-ns` and
  `pnp-ns`, the models the NUM-18 ladder ends at, may admit `numerics.continuation: default_ladder`.
- Every refusal a declaration makes names the model, the key and the values or models that are
  admitted. `pnp` admits `numerics.continuation: none` only, as §6.5 already required. An
  `outputs:` word the model does not provide is refused when the case is resolved rather than at
  stage 11: `pnp` does not provide `eof_rate` or `analyte_force`, and the electrostatic models
  provide no quantity (`outputs: []` or `[fields]`).
- For a model without solids, a mesh carrying a solid domain is refused naming the model and the
  domain, rather than asking for a `solid_permittivities` entry the case would then refuse; a case
  that generates its mesh, which always carries a membrane and a protein, is refused when resolved.
- The stage-10 key of every model runnable before this release, the model of every rung of the
  NUM-18 ladder, and the coupled models' stage-11 scalars on the quick-start case are unchanged,
  the scalars bit for bit (VER-56).

### Fixed

- A `pnp-ns` case that left its corrections on, the schema default, solved and was then refused at
  stage 10: whether the distance field is read was asked of the case's electrolyte, which `pnp-ns`
  overrides to `none`. It is now asked of the model the case builds, the rule each ladder rung
  already followed, so such a case stores and restores its state, and its results equal the same
  case with every correction written as `none`, bit for bit. No stored state is affected, because
  this configuration never stored one.

## [0.3.0] - 2026-09-30

**Phase 2, the geometry pipeline.** A PDB entry or an MD trajectory becomes a gated mesh by six
stages: alignment on the Cₙ axis, a smeared density map, the reduction to (r, z), the contour, the
region and the mesh, on netgen or the optional Gmsh backend. Each stage stores a content-hashed
artefact, can be exported and hand-edited, and is shown in the desktop shell. VAL-05 compares the
generated ClyA geometry with the published reference polygon. The 2WCD leg passes on every push.
The ensemble leg passes on the constriction radius (−0.039 nm) and the rms (0.089 nm), and misses
ε_G at −5.56 % against 5 %. The author waived that miss (`SPECIFICATION.md` §8.2.4 D7), and the
tolerance is unchanged. The end-of-phase report is in
[docs/plans/phase-2/phase-2-geometry-pipeline.md](records/plans/phase-2/phase-2-geometry-pipeline.md).

The release gathers nine work packages, each tagged, each with its own entry in this file:

- WP17, case schema v2 and the Python 3.11 floor (`v0.3.0-alpha.1`);
- WP18, structure ingestion, alignment and the Cₙ axis (`v0.3.0-alpha.2`);
- WP19, the density map and the reduction to (r, z) (`v0.3.0-alpha.3`);
- WP20, contour extraction, conditioning and its gate (`v0.3.0-alpha.4`);
- WP21, CAD assembly and meshing from a profile (`v0.3.0-alpha.5`);
- WP22, VAL-05 against the reference geometry (`v0.3.0-alpha.6`);
- WP23, the optional Gmsh mesher backend (`v0.3.0-alpha.7`);
- WP24, the geometry pipeline in the desktop shell (`v0.3.0-alpha.8`);
- WP25, documentation increment 2 and example 06 (`v0.3.0-alpha.9`).

### Added

- The Phase 2 end-of-phase report, and `SPECIFICATION.md` §8.2.4 D7, which closes the phase.
- The Phase 3 delivery plan, `docs/plans/phase-3/phase-3-charge-pipeline.md` (WP26–WP32), with the author's
  rulings recorded as §8.2.4 D2–D5. These cover the closed-form charge kernel deposited on the
  deployed mesh, VAL-06 against APBS, per-frame protonation and the exclusion shell.
- VAL-16 and VAL-17: Tier 3 compares the paper's published current–voltage relationships and
  in-pore averages, and that comparison gates v1.0 (§8.2.4 D6).
- `.github/renumbered-tags.txt` and `.github/scripts/renumber-tags.sh`, which re-create the retired
  tags under their new names.

### Changed

- **Versions are renumbered so that the minor version names the phase** (§8.2.4 D1). Phase 1's
  `v0.5.0` is now `v0.2.0`, and Phase 2's `v0.9.0-alpha.N` are now `v0.3.0-alpha.N`. `release.yml`
  skips its `CITATION.cff` check for a renamed tag.
- The COMSOL field comparison, VAL-01 to VAL-04, is kept but no longer required. The export
  contract says so.
- `SPECIFICATION.md` §2.6 and CON-09: PROPKA is LGPL-2.1, not BSD.

### Fixed

- `Z_MD`, the MD structure's Cα centroid that registers 2WCD axially, is 5.655 nm, not 5.63 nm. The
  old constant included residue 7, and the ensemble measures 5.6553 nm over residues 8–292. The 2WCD
  leg's ε_G moves from −8.08 % to −8.49 %, and example 06's `prepare.py` places the centroid at the
  corrected height (VAL-05, WP22 D6).

## [0.3.0-alpha.9] - 2026-09-29

WP25: documentation increment 2, the geometry pipeline (Phase 2 criterion 5). The tag also
carries the fixes of CODE_REVIEW_003, which merged after WP24.

### Added

- `nanopnp stage <name> <case> --export PATH` writes the artefact a stage stored, in the format
  the suffix names: the aligned ensemble as a PDB with a DCD beside it; the density map as `.npz`,
  OpenDX or CCP4/MRC; the reduced map as `.npz`; the stage-4 profile and a stage-6 mesh byte for
  byte. A stage or suffix it does not write exits 2 before any stage runs, and a failed write
  leaves no file. No key moves (the IF-02 export NOTE, IF-05, VER-32).
- Two user-guide pages: *Structures and trajectories*, for stage 1, and *From a structure to a
  mesh*, for stages 2 to 6, the membrane's registration, hand edits and exports (QR-15 in part).
- Example `06-pdb-to-mesh`. The deposited 2WCD entry is refused by stage 1's orientation gate; a
  preparation script that uses no nanopnp code orients it; the prepared entry is walked to a gated
  mesh, its artefacts are exported, and the exported profile meshes to the same mesh again as a
  supplied input. Executed at Tier 2 (VER-46).
- The example executor's `refused` tag: every command of such a block must exit `4`, the gate
  class, and a command that exits otherwise fails naming both codes (VER-46).

### Changed

- **The density map's OpenDX and CCP4/MRC files are in ångströms** (§8.2.2 B10), the unit
  molecular viewers read and the one the PDB export is in. `DensityMap.read` converts back to nm.
  A map exported by an earlier version is in nm and must be exported again. The `.npz` and the
  `(r, z)` field grids stay in nm (IF-05, VER-49).
- `DensityMap.read` names the GridDataFormats reader instead of letting it guess from the
  extension, which it could not do for `.map` (IF-05).
- The getting-started page lists all four extras, `structure` and `gmsh` included.

### Fixed

Findings of [CODE_REVIEW_003](records/code_reviews/CODE_REVIEW_003.md), the Phase 2 review. CR-1 to
CR-7, CR-9, CR-11 and CR-13 each have a regression test that fails on the previous code.

- A run or build child that dies without reporting (the OOM killer, a fault in a compiled
  library) now settles the run as `failed`; the Run and Geometry tabs no longer stay locked
  (CR-1, FR-27).
- A truncated walk (`nanopnp run --upto`, **Build geometry**) writes its own run directory
  and no longer replaces the run record of a full run of the same case (CR-2, QR-08, FR-25).
- `structure.ensemble.frames.last_ns` keeps its inclusive window on DCDs whatever the sign of
  the float32 timestep's rounding error (CR-3, FR-01).
- Stage 5 accepts a step whose flat edge lies on a bilayer plane; the §5.2.1 NOTE on the
  membrane junction says so (CR-4, FR-09).
- `read_plan` re-derives each point's id and the plan hash, and refuses an edited plan (CR-6).
- `run_case` reads the case file once (CR-10); `load_profile` reads a `Path` as a path whatever
  its suffix (CR-11).
- A sweep plan records the content hash of every input file its points name and keeps it in its own
  hash. Building a member refuses a file that has changed or gone, naming the path and both
  digests. **Existing plan files must be re-planned**, and sweep directory names move (CR-5, QR-12).
- The assess and render helper processes report when they die without answering, and the Geometry
  tab says so instead of showing "measuring" or "drawing" for ever (CR-7).
- `AlignedEnsemble.export` keeps chains distinct when their keys are longer than one character:
  each gets a single character and the key goes in the segid columns (CR-9).
- `structure.source.variant` no longer keys stage 1 or enters its payload header, so relabelling does
  not re-align the ensemble. **Every stored structure artefact and everything keyed on it re-keys
  once**; case hashes do not move (CR-13, OPN-04).
- Stage 2's `canonical_grid` no longer copies the float32 ensemble to float64 (CR-8); the packaging
  probe writes its scene to a private temporary directory (CR-12).

## [0.3.0-alpha.8] - 2026-09-29

WP24: the geometry pipeline surfaced in the desktop shell (Phase 2 criterion 4).

### Added

- A **Geometry** tab, after Case, builds stages 1 to 6 from the shell (`upto: mesh`, in the run's
  spawned child and with its cancel token) and shows each stage's artefact as it lands. It shows
  the structure record, the density section, the (r, z) mean and both variances, the contour,
  the region, and the mesh by material beside its quality figures. Every picture names its frame
  (IF-09, QR-11, FR-27).
- A contour editor. It moves, inserts and deletes vertices with undo and redo, and never smooths.
  An edit is saved as a `nanopnp/profile/v1` document with `provenance.source: hand-edit`, and a
  derived case, written by the new `nanopnp.io.case.with_profile`, runs it through
  `inputs.profile`. The original case file is never modified.
- The §5.2.1 criteria are measured on an edit in a spawned child, against the case's own stored
  stages, and are shown but not enforced. A contour stage 4 refused can seed the editor
  (§8.2.2 B9).
- `ArtefactHook` (`on_artefact` on `run_case`) reports each stage's schema, hash and cache state
  after the artefact is in the store. It is bound after every key is taken, so it moves no key.
- `nanopnp.geometry.contour.measure`: stage 4's gate without its raise. `gate` is now built on it,
  and its messages and record are unchanged.
- The packaging probe carries and exercises MDAnalysis, gemmi, scikit-image, Shapely (with GEOS)
  and Gmsh, and fails naming the payload that does not work. The bundle carries Gmsh as the
  optional backend (§8.2.2 B8), and its licence notice names every new payload.
- VER-55 at Tiers 1 and 2, the latter on the prepared 2WCD.

### Changed

- The profile loader's messages for a negative radius and for coincident vertices now name the
  vertex index. `ContourGateError` carries the (r, z) it names as numbers, `location_nm`.
- `profile_digest` moved to `nanopnp.mesh.profile`. `nanopnp.geometry.region` re-exports it.

## [0.3.0-alpha.7] - 2026-09-29

WP23: the optional Gmsh mesher backend of ADR-002.

### Added

- `numerics.mesh.backend: gmsh` meshes a generated region with Gmsh, through the `gmsh` API called
  directly (CON-12). Gmsh meshes the region stage 5 assembled with `netgen.occ`, read from its named
  edges into Gmsh's built-in kernel, and assembles none of its own. The mesh joins netgen's route at
  the MSH 4.1 writer, so the naming, permittivity, quality and wall-size gates are the ones a netgen
  mesh passes. Its size field applies §5.2.2's table and states as graded fields what netgen does
  implicitly: grading from each domain's boundary, refinement near short edges, and the membrane
  held to its own thickness (§5.2.2 NOTE on the Gmsh backend's size field; FR-10, QR-12).
- The stage-6 key names the backend and, for Gmsh, its algorithm, smoothing and size-field rules.
  Netgen's recipe is byte-identical to before, so no stored key moves. The mesher's version is
  recorded beside the key in the mesh's sizing record (§5.3.1 NOTE on `numerics.mesh`).
- VER-54 at Tiers 1 and 2: the region graph against the record, the same region through the same
  gates on both backends, and WP22's frozen case on both backends' meshes within 1e-3 (measured
  1.24e-4). The VAL-05 tests record the Gmsh mesh beside netgen's (WP22 D10).

### Changed

- `backend: gmsh` is no longer a case refusal. Without the `gmsh` extra, stage 6 refuses the run
  naming the extra and the import error, a missing native library included (exit code 3, CON-10).
- CI lists every skip with its reason (`-rs`), and sets `NANOPNP_REQUIRE_GMSH=1` on every leg, so
  a Gmsh test fails rather than skips when `gmsh` does not import. The ubuntu jobs install the X
  and GL libraries the gmsh wheel loads.

## [0.3.0-alpha.6] - 2026-09-28

WP22: VAL-05, the geometry pipeline against the reference pore polygon, and the Phase 2 gate. The
tag also carries the codebase-review fixes merged on `main` since `v0.3.0-alpha.5`, listed under
*Fixed* and *Changed*.

### Added

- `nanopnp.validation.geometry`, the VAL-05 harness. It compares a model-frame polygon with the
  delivered 185-vertex table on the 282 mid-planes of its z extent. It gates three quantities per
  leg: `ε_G`, the first-order relative conductance change of a bulk series resistor; the rms lumen
  deviation; and `Δr_c`, the difference of the two *trans* constriction radii, each located on its
  own polygon. A plane the generated polygon leaves uncrossed outside 2h of a tip is refused naming
  z, and a tolerance failure names the leg, the quantity, the value, the threshold and where (QR-12).
  It also registers a structure to the MD frame by its C-alpha centroid, maps a polygon through the
  reference's `pqr2grid` binning erratum at L = 15 nm, and sweeps the isolevel on a cached map
  (§7.4 NOTE on VAL-05).
- VAL-05's 2WCD leg at Tier 2, gated to the author's 10 %, 0.1 nm and 0.2 nm. It records the
  attribution to the reference's construction, the isolevel sweep, the mesh against §5.2.2's figures,
  one frozen case's conductance on the generated mesh against the fixture's, and the Cₙ variance
  (FR-06, FR-07, FR-09, FR-10).
- VAL-05's ensemble leg at Tier 3, the Phase 2 gate, gated to 5 %, 0.1 nm and 0.1 nm on DCD frames
  48–97 at `centre_z_nm = 0`. It pins the MD structure's C-alpha centroid, 5.63 nm, to 0.01 nm, and
  skips naming `NANOPNP_REFERENCE_DATA` without the archive.

### Fixed

- The permittivity is no longer evaluated where the ions do not exist (author ruling 13). The ion-exclusion
  shell and the water share of a solid-fraction blend inside a solid are ion-free water, `ε_r,f⁰`,
  set as such; before, the salt correction was evaluated on concentrations that read zero there
  and happened to land near 78.15 by the clamp. Where the blend reaches into the fluid it now honours
  `χ` and goes towards the nearest solid's `ε_p`; before, the fluid side discarded `χ`. The exported
  `eps_r` field carries the blend the solve used (PHY-20, FR-15, VER-30, §4.4 NOTE).
- A sweep over a case that generates its mesh warm-starts. The member runner keyed each parent from
  its bare case, which raised for every generated mesh and was caught as a cold fallback, so every
  member climbed the full continuation ladder. The parent is now keyed through the artefacts its own
  walk stored, and only a parent that has not run falls back cold; any other error fails that member
  rather than the sweep (FR-24, VER-37).
- `numerics.wall_distance.max_distance_nm` set away from 3.0 nm is recorded as a deviation, and a
  cap, `electrolyte.concentration_M` or `boundary_conditions.bias_V` that is not finite (or, for
  the first two, not positive) is refused at resolve time, so a sweep plan rejects it in seconds
  (FR-25, PHY-02, QR-12).
- A field comparison over a mask that retains no probe point is refused rather than reported as
  exact agreement, and the probe grid's point lookup treats only NGSolve's "not in mesh" error as
  outside the mesh (VAL-01, QR-12).
- The attribution ladder's identity check is relative to the largest `E_k`. At an absolute 1e-14 it
  aborted a correct report whenever the golden was small enough for `E_k` to exceed about 10
  (VAL-04).
- A golden archive whose manifest records no `golden_hash` is refused instead of loading unchecked.
- The manifest's Materials group hashes every correction file the models read, not only the
  reference one (FR-25).
- A correction file carrying a per-species `fw` on an ion diffusivity or mobility is refused. The
  ion properties take the file's shared `ion_wall_function`, and the per-species fit was accepted
  and never applied (FR-16, PHY-11).

- A case whose `electrolyte.temperature_K` differs from the temperature its parameter file is
  fitted at is refused, naming both. The solve took every property and `V_T` from the file while
  the manifest recorded the case's temperature (FR-16, FR-25).
- A case asking for a wall condition other than `slip: no_slip` and `ion_flux: no_flux` is refused.
  Nothing applied the other values, which were recorded in the manifest all the same (FR-25).
- A case with `ground: trans` reported a negative conductance and an inverted rectification ratio.
  Stage 11 now reports its quantities against the cis-referenced bias, and a sweep orients its
  rectification pairs by the biases the members recorded (NUM-24, NUM-27).
- The MSH reader refuses a mesh carrying quads, curved triangles or any other cell that is not a
  straight-sided triangle or a line segment, as the NGSolve reader already did. It dropped them with
  a debug log, leaving a hole whose edge took the free condition (IF-06, QR-12).
- The NUM-26 route-agreement check fails when either current is not finite, in total and per
  species. A NaN reaction-flux route compared as agreeing and was recorded as checked (QR-04).
- A supplied field document whose `q_net_e` or `axis_cutoff_nm` is NaN or infinite is refused. A
  NaN `q_net_e` switched off three of the five charge-conservation gates (VER-29, QR-12).
- `nanopnp reproduce` reports a quantity that became NaN or infinite, or stopped being one, as a
  drift. The NaN difference passed the tolerance test and the run was declared reproduced (QR-08).
- A zero-bias case runs through stage 11. The transport number and the conductance are reported as
  undefined there, and the NUM-26 route check, a relative difference of two round-off currents, is
  not applied and is recorded as not applied; before, every zero-bias case aborted whatever
  `outputs:` asked for (NUM-26, NUM-27).
- The VAL-01 mask gate leaves the margin band out, as the norms already did. It compared our
  margin-shrunk mask with the golden's raw one, so a COMSOL export, which has values next to every
  interface, would have been refused as a geometry difference on every concentration field (VAL-01).
- The stage-8 key hashes every correction file a case reads, not only `electrolyte.parameters`. A
  correction model naming a second file took its fits from there, and an edit to it was served
  from the store unchanged. A case reading one file keeps its key (FR-16, FR-25).
- `dielectric_gradient_forces: true` with the permittivity correction off, or its concentration
  part off, assembles with a zero sensitivity instead of raising `AttributeError` (PHY-23).
- A run removes its scratch workspace under `<store>/tmp` when it ends. The store holds a copy of
  every payload, so each member of a sweep left a duplicate of its mesh, field export and solution
  on disk (QR-06).
- Damped Newton counts a NaN trial residual accepted at minimum damping as a forced step, which is
  never convergence. It counted as unforced, so convergence could be declared on the update alone
  with a NaN residual (NUM-16).
- A correction file edited while a process runs, the GUI or an in-process sweep, is read again for
  its fit coefficients. They were cached by model name, so the result mixed new reference values
  with old fits under the new key (FR-16).
- The truncation gate on a supplied field no longer treats a first grid column on the axis as a cut
  edge. Charge on the axis aborted as "the supplied grid is truncated", though the padding there
  discards nothing (VER-29).
- Sweep member records, run manifests, their case copies, run records, sweep plans and datasets are
  written atomically, as the store's files already were, so collection never reads a torn record
  written by a member still running. Temporaries carry a random token as well as the process id,
  which repeats across the hosts of a job array (QR-06).
- The packing-fraction, potential-increment and wall-distance gates fail on a NaN sample, as the
  positivity gate already did, and a pore profile with a NaN or infinite vertex is refused naming
  it; each passed NaN through a `>`-style comparison (NUM-17, NUM-34, QR-12).
- A supplied charge or solid-fraction grid carrying a NaN sample aborts at the conservation and
  range gates, naming the leg and the location, instead of passing them: every leg became NaN and
  every check was written `value > tolerance` (PHY-19, QR-03, VER-30, QR-12).
- VAL-04's `Δ_ref` is taken over the probe points the rungs' errors are: the margin band beside
  every interface is left out of it too. It kept the band, where a COMSOL export has values and the
  two refinements disagree most, so the verdict read "reference-limited" too readily. `nanopnp
  validate report` takes the band from a rung's own grid, and `compare.golden_grid`, whose masks
  were all true, is removed (VAL-04, §7.4 NOTE).
- A golden's `case_hash` carries the contents of a supplied charge or `ε_r` field, as stage 7 keys
  them. Two cases differing only in their charge table shared one identity, so a golden of one was
  accepted for the other. A case supplying no field, every frozen case among them, keeps its hash
  (VAL-03).
- The stage-7 key carries the element order its conservation integrals are taken at and, with a
  dielectric field, the solid materials its per-material means are classified by. A second order
  was served the first order's artefact, and its manifest recorded that order's conservation. A
  case supplying a field re-solves once (FR-25, §5.3.2).

### Changed

- The Tier-2 2WCD walk registers the structure by its C-alpha centroid, the VAL-05 registration,
  rather than by its *trans* tip plus 1.85 nm.
- The Tier-3 ensemble store is session-scoped, so a nightly session deposits the 50 frames once.
- The gate sample points of a mesh are built and located once per mesh and material set rather than
  twice per continuation rung and three more times per solve, about 36 s a rung at 145k elements.
- Stage 2 evaluates each atom's stencil only over the z planes of the slab being deposited, so the
  map is unchanged to the bit and a 0.025 nm grid deposits about 1.4 times faster; at 0.05 nm the
  time is unchanged (FR-04).
- Stage 1 holds one float64 copy of the ensemble rather than three: the frames are read into one
  array and moved into the model frame in place (FR-01).
- Stage 12 reads a supplied field table once, for its restore and for the exported fixed charge,
  rather than twice.

## [0.3.0-alpha.5] - 2026-09-26

WP21: CAD assembly and meshing from a profile, pipeline stages 5 and 6.

### Added

- Stage 5, `region`. It moves stage 4's profile, or a supplied `inputs.profile`, into the model
  frame by `geometry.membrane.centre_z_nm`, and fits the bilayer to it. The membrane's inner edge
  is the chord between the two planes' lumen-adjacent body intervals with the widest margin to the
  profile, found on a 63 × 63 grid. The pore, the bilayer and the electrolyte are assembled with
  OCC and glued, and every edge is named by the faces it separates (FR-09). The stage writes a
  declarative `nanopnp/region/v1` record from which the region is rebuilt.
- Stage 5's gate (QR-12): each plane crosses the profile at least twice, the chord clears the
  profile by 0.01 nm, each domain is one face, the profile lies inside the reservoir, and the
  membrane meets the body at the lumen-adjacent interval's outer end. A plane cut more than twice
  always splits a domain, and is refused by the one-face criterion. Each failure names the
  criterion, the value, the threshold and the (r, z).
- Stage 6 generates a mesh from stage 5's region (FR-10). `wall_h_nm: auto` resolves to
  `size_scale × min(0.05 nm, λ_D/5)` with λ_D at the reference permittivity; the rest of §5.2.2's
  size table scales with `size_scale`. The mesh is written as MSH 4.1 and read back through the
  ingestion gates, so a generated mesh passes every gate a supplied one does, including the
  solid-permittivity check. A wall-size gate then refuses a `wall` whose mean segment exceeds
  1.15 × its target or whose longest exceeds 2.0 ×, naming the segment.
- A generated mesh is keyed on its recipe and records its content hash. Every consumer reads the
  stage-6 file rather than regenerating it, and a reproduction whose mesh hashes differently is
  refused naming both hashes (QR-08).
- The manifest records the region (frame shift, chord, clearance, junction, face areas) and the
  sizing (the resolved wall size and its source, λ_D, `size_scale`, the wall-size statistics and
  the NUM-30 ratio) (FR-25).
- On the ClyA fixture the derived region meshes to the drawn reference's 44,316 triangles. The
  prepared 2WCD meshes at the default sizes, with 44,688 triangles and minimum SICN 0.7111, and
  walks to stage 12.
- VER-52, VER-53.

### Changed

- A `structure:` case, and a case supplying `inputs.profile`, walk the whole pipeline, and a sweep
  over either plans. A case with neither a mesh nor a profile nor a structure is refused.
- `structure`, `geometry` and `inputs.profile` are warm-start barriers in a sweep, and so is a salt
  or temperature axis whose values resolve to more than one wall size.
- Beside `inputs.mesh`, any `numerics.mesh` key away from its default is refused naming it.
  `numerics.mesh.backend: gmsh` is refused naming WP23, `boundary_layer: true` naming FR-11 and an
  analyte on a generated mesh naming FR-21.
- The reference geometry builds its region through stage 5's assembly, keeping its drawn corners;
  its mesh hash is unchanged. `ReferenceGeometryError` is replaced by stage 5's `RegionGateError`.
- RSK-05 is retired.

## [0.3.0-alpha.4] - 2026-09-26

WP20: contour extraction, conditioning and its gate, pipeline stage 4.

### Added

- Stage 4, `contour`. It finds the isolevel contour of stage 3's mean by sub-pixel marching
  squares, placing each point by the grid's own axes, so bin j sits at its centre. The closed
  loops are assembled into the region above the level, and a contour left open at the grid's
  edge is refused (FR-07). The region is closed and then opened by a disc of radius 2h, which
  removes gaps and fins under 4h (0.2 nm at the default grid), fills the holes left and records
  them, and admits exactly one component. The loop is resampled at h/2, smoothed by ten Taubin
  passes, simplified by Douglas–Peucker at `simplify_tol_nm`, and thinned until no edge is
  shorter than h.
- The gate (FR-08, QR-12): a valid, simple loop clear of the axis, every edge at least h, a local
  feature size above 2h, and the lumen radius within `[−h, +1.5 nm]` of a frame-mean probe
  radius computed on the aligned structure. Each failure names the criterion, the value, the
  threshold and the (r, z). The gate's size target is the density grid spacing, not the mesh's
  wall size, so the geometry does not depend on the electrolyte.
- The stage emits `nanopnp/profile/v1` with `provenance.source: pipeline`, the same document
  `inputs.profile` reads, written by a new `write_profile`. Its summary and the manifest record
  the conditioning and the gate. On 2WCD the stage takes under a second and passes with a
  feature size of 0.157 nm and a band of +0.062 to +0.908 nm.
- VER-51.

### Changed

- A `structure:` case walks to stage 4. A full walk and a sweep are refused naming stage 5, CAD
  assembly.
- `geometry.contour.isolevel` outside (0, 1) and `geometry.contour.simplify_tol_nm` outside
  (0, h) are refused naming the value.
- The author's contour script was read, and its index-to-radius erratum is recorded (OPN-02,
  closed; RSK-06, retired).

## [0.3.0-alpha.3] - 2026-09-25

WP19: the density map and the reduction to (r, z), pipeline stages 2 and 3.

### Added

- Stage 2, `density`. Each frame is deposited as the probabilistic union `1 − Π(1 − g_i)` of
  Gaussians of width `σ R_i`, with each term kept where `g_i ≥ 10⁻⁶`, and the ensemble map is the
  mean of the per-frame maps (FR-04). The grid's nodes are multiples of the spacing, so the axis
  is a node column. The stage emits a content-hashed `nanopnp/density/v1` artefact, an `.npz` map
  exportable as OpenDX or CCP4/MRC (IF-05, FR-27). A NaN or a value outside [0, 1] aborts the run,
  naming the voxel (QR-12). 2WCD at 0.05 nm deposits in about 17 s with a peak RSS under 0.5 GB.
- The radius set: CHARMM Rmin/2 by residue and atom, transcribed from PDB2PQR 3.7.1's
  `CHARMM.DAT` into `data/radii/pdb2pqr_charmm.yaml` (BSD-3-Clause; its notice is in
  `LICENSES-BUNDLE.md`), with the histidine, atom-alias and terminal-patch rules as data. An atom
  the set does not name is refused, naming its chain, residue number, residue and atom. There is
  no fallback by element.
- Stage 3, `symmetry`. The map is binned in (r, z) by the exact areas of overlap between grid
  cells and annuli. The Cₙ average is taken in the angular harmonic basis, with neither rotated
  copies nor interpolation (FR-05). The stage reports the Cₙ azimuthal variance after detrending,
  the raw variance, and each bin's harmonic count, with the radius below which nothing is resolved
  (FR-06, CON-04). It emits `nanopnp/reduced/v1`, exportable as three radial grids.
- The manifest records the density and reduction parameters, the radius set's digest, the
  element counts and the variance maxima (FR-25).
- VER-49 and VER-50. A shared `tests/conftest.py` holds the prepared 2WCD and a synthetic C12
  assembly.

### Changed

- A `structure:` case walks to stage 3. A full walk and a sweep are refused naming stage 4,
  contour extraction. The `geometry:` block is read, and it is refused beside `inputs.mesh`.
- `geometry.density.grid_spacing_nm` outside [0.025, 0.05] nm and a non-positive
  `geometry.density.sharpness` are refused naming the value.

## [0.3.0-alpha.2] - 2026-09-25

WP18: structure ingestion, alignment and the Cₙ axis, pipeline stage 1.

### Added

- Stage 1, `structure`. `nanopnp stage structure case.yaml` reads a PDB or mmCIF file, optionally
  gzipped, and an optional DCD, XTC, TRR or NetCDF trajectory (IF-04). It selects frames by
  `last_ns` and `count` and superposes each on the earliest selected frame's C-alpha (FR-01). It
  finds the Cₙ axis by chain-permutation superposition and puts it on z at r = 0, keeping the file's
  axial coordinate (FR-02). It emits a content-hashed `nanopnp/structure/v1` artefact: an `.npz`
  ensemble with its atom table, insertion codes included, and gate record, exportable as a PDB and
  a DCD (FR-27). mmCIF is read
  by gemmi, now in the `structure` extra (MPL-2.0).
- The oligomeric state is checked (FR-03). A blank element, an alternate location, a chain count
  other than the point group's n, a missing listed chain, a chain under half the most complete one's
  C-alpha, and a residue-name disagreement between chains are each refused, naming the atom or the
  chain (QR-12). So are a selection MDAnalysis cannot parse, a trajectory that does not hold the
  structure's atoms, and an mmCIF model whose atoms are not model 1's in order. The element and
  alternate-location refusals apply to the chains `source.chains` lists.
- Symmetry gates on the axis: the chains' spacing, the cyclic rotation angle, and a 10° limit
  between the axis and the file's z, whose +z must point to *cis*. `symmetry.axis: z` is admitted
  only within 0.01 nm of the detected axis (§5.3.1 NOTE on `structure:`).
- The manifest records the structure and trajectory digests, and stage 1's axis, gates, frames
  and drift (FR-25).
- A stage whose optional extra is missing is refused when it is created, naming the extra.
- VER-48, and `tests/data/structures/`: the wwPDB entry 2WCD, byte for byte.

### Changed

- A case carrying `structure:` resolves without `inputs.mesh`, and a walk past stage 1 is refused,
  naming stage 2; a sweep over such a case is refused when its plan is built. `structure:` beside
  `inputs.mesh` is refused.
- `structure.source.chains` is `all` or a comma-separated list, such as `A,B,C`.

## [0.3.0-alpha.1] - 2026-09-24

WP17: case schema v2 and the Python 3.11 floor ([#38](https://github.com/willemsk/nanopnp/pull/38)).
The first work package of Phase 2 and its one breaking change.

### Changed

- The case schema is `nanopnp/case/v2`. It adds `inputs.profile`, `inputs.pqr`,
  `structure.source.selection`, `geometry.membrane.centre_z_nm`, `charge.exclusion_offset_nm`,
  `charge.dielectric_transition_nm` and `numerics.mesh.size_scale`. It renames
  `structure.source.pdb` to `path`, and removes `charge.eps_protein` and `geometry.membrane.eps_r`:
  `physics.solid_permittivities` is the one place a solid's permittivity is set (IF-03, VER-47).
- A `nanopnp/case/v1` file is still read, as its v2 upgrade. The upgrade renames and moves only what
  the file wrote, and refuses a v1 file carrying a v2 key or a permittivity that disagrees with the
  map (FR-26).
- The schema string no longer keys a solve. The v1 key carried it, so every solve stored before
  this release re-solves once; the materials key is unchanged. The COMSOL export contract's
  `case_hash` for `clya-0.5M-plus50mV` is now `e266057d…` (§5.3.2 NOTE).
- Python 3.11–3.14. The `structure` extra requires MDAnalysis 2.10, GridDataFormats 1.2 and
  pdb2pqr 3.7, and CCP4 grids are written on every supported interpreter (QR-09, IF-05, VER-29).

### Added

- `charge.exclusion_offset_nm` and `charge.dielectric_transition_nm` are switches: a non-zero value
  is listed as a deviation in the manifest (FR-25).
- A supplied artefact beside one downstream of it on the same chain, and `size_scale` other than 1
  beside `inputs.mesh`, are refused naming both. `inputs.profile` and `inputs.pqr` are refused,
  naming the stage that will read them (FR-27).

### Fixed

- A Windows checkout keeps the bytes of `data/`. With `core.autocrlf` it rewrote the correction
  file's line endings, so the file hashed to another version and the materials key differed from
  every other platform's (FR-25, VER-47).

## [0.2.0] - 2026-09-24

**Phase 1, the solver core.** The verified Phase 0 physics becomes a product that others can run
and reproduce: a case file goes in, and a manifest, fields and a dataset come out. It runs on an
externally supplied mesh and charge field. It has full quantity-of-interest extraction, a frozen
`nanopnp/case/v1` schema, a sweep runner, a Tier-3 COMSOL comparison harness, a desktop shell and a
documentation site. Tiers 1 and 2 pass, and Tier 3 is enabled and verified. Under
`SPECIFICATION.md` §8.2.3, the attribution of differences against COMSOL is outstanding until the
author's reference exports exist. The end-of-phase report is in
[docs/plans/phase-1/phase-1-solver-core.md](records/plans/phase-1/phase-1-solver-core.md).

The release gathers ten work packages, each tagged, each with its own entry in this file:

- WP7, the case-file schema, content-addressed artefacts and the provenance manifest
  (`v0.2.0-alpha.1`);
- WP8, mesh ingestion, quality gates and the reference geometry (`v0.2.0-alpha.2`);
- WP9, external charge and dielectric fields (`v0.2.0-alpha.3`);
- WP10, case-driven runs, the command line and field output (`v0.2.0-alpha.4`);
- WP11, the sweep runner (`v0.2.0-alpha.5`);
- WP12, the reference-matching stabilised mode (`v0.2.0-alpha.6`);
- WP13, the Tier-3 harness and the COMSOL comparison (`v0.2.0-alpha.7`);
- WP14, the packaging probe and the desktop shell (`v0.2.0-alpha.8`);
- WP15, live convergence monitoring and the field viewer (`v0.2.0-alpha.9`);
- WP16, user documentation and worked examples (`v0.2.0-alpha.10`).

### Added

- The Phase 1 end-of-phase report, and the §8.2.3 amendment that closes the phase.
- The Phase 2 delivery plan, `docs/plans/phase-2/phase-2-geometry-pipeline.md`
  ([#36](https://github.com/willemsk/nanopnp/pull/36)), with the author's rulings recorded as
  `SPECIFICATION.md` §8.2.2. QR-09 is amended to Python 3.11–3.14, taking effect in the code with
  WP17.
- Versions come from git tags through hatch-vcs, and every earlier work package and milestone is
  tagged retroactively. CI and Read the Docs fetch the full history so the version resolves.
- `.github/workflows/release.yml` builds every version tag and publishes a GitHub Release, with this
  file's section as its notes, for each milestone.
- This changelog, which the documentation site also shows under *Project → Release notes*.

### Changed

- The README is reorganised around badges, highlights, status and roadmap, installation, and
  citation, and carries the same facts as before.
- `pyproject.toml` declares the supported Python versions and platforms and the project's links.

## [0.2.0-alpha.10] - 2026-09-23

WP16: user documentation and worked examples ([#34](https://github.com/willemsk/nanopnp/pull/34)).

### Added

- A documentation site (MkDocs and Material), built strictly on every push (VER-45). The case-file,
  command-line, exit-code and API references are generated from their sources, and the model pages
  render `SPECIFICATION.md` and `knowledge/` verbatim.
- Five worked examples, among them a SLURM job-array run of the ClyA reference. A test executes
  each README's commands verbatim against a model property (VER-46).
- `nanopnp mesh cylinder|reference` writes a gated MSH 4.1 mesh (VER-32).
- `nanopnp.__all__` is a lazily resolved public API of twenty names (IF-01).

### Fixed

- Every checked-in reference case mapped a `default` group that the reference mesh does not carry.

## [0.2.0-alpha.9] - 2026-09-22

WP15: live convergence monitoring and the webgui field viewer
([#32](https://github.com/willemsk/nanopnp/pull/32)).

### Added

- A structural solve hook (`SolveHook`) that reports each rung and each accepted Newton step,
  including the undamped relative update. Watched and unwatched runs share one artefact key.
- The desktop shell's live convergence plot, and a webgui field viewer that renders a restored
  solution in a spawned child process.
- The webgui renderer ships with the package, byte-identical to the vendored npm tarball.

Completes IF-09 and discharges QR-11 and VER-44.

## [0.2.0-alpha.8] - 2026-09-21

WP14: the packaging probe and the desktop shell ([#31](https://github.com/willemsk/nanopnp/pull/31)).

### Added

- `nanopnp-probe`, together with a gated `windows-latest` job that builds it as a PyInstaller
  bundle and self-tests it on every push. This is the RSK-13 detector of amendment A4.
- The PySide6 desktop shell (`nanopnp-gui`): case editing and run control over the stage objects,
  and no physics of its own.
- `case_fields()`, `options_at()` and `registry_options()`. These walk `nanopnp/case/v1` once, so
  the editor's options come from the schema and the live registries.

Discharges the case-editing and run-control halves of IF-09, VER-43, and CON-09. §8.2 criterion 4
stays open until the author double-clicks a built bundle.

## [0.2.0-alpha.7] - 2026-09-20

WP13: the Tier-3 harness and the COMSOL comparison
([#30](https://github.com/willemsk/nanopnp/pull/30)).

### Added

- The comparison surface `nanopnp/probe/v1` and the golden archive `nanopnp/golden/v1`. A golden
  that leaves its unit, its evaluation boundary or its sign reference unstated is refused.
- Field norms: the r-weighted and unweighted relative L², and the located maximum. Also a four-rung
  attribution ladder, with a *reference-limited* verdict.
- `nanopnp validate`, and the nightly Tier-3 job, which is recorded and not gated.
- The COMSOL export contract, `docs/validation/comsol-export-contract.md`.

Discharges VAL-01 to VAL-04, retires RSK-14 and bounds RSK-09.

## [0.2.0-alpha.6] - 2026-09-18

WP12: the reference-matching stabilised mode ([#28](https://github.com/willemsk/nanopnp/pull/28)).

### Added

- Stabilisation as a registry of named models: `none`; `supg`, the streamline term on transport;
  and `reference`, the streamline and crosswind terms plus the flow GLS and grad-div pair.
  Switching the mode is a configuration, not a code branch.

Discharges NUM-03, NUM-12, NUM-14 and NUM-15, completes NUM-11, and adds VER-41 and VER-42.

## [0.2.0-alpha.5] - 2026-09-13

WP11: the sweep runner ([#26](https://github.com/willemsk/nanopnp/pull/26)).

### Added

- The `nanopnp/sweep/v1` document: a base case plus axes of dotted-path assignments, taken as a
  Cartesian product. Every point is re-validated against the frozen case schema.
- A warm-start forest, so each point runs as an independent job while starting from a converged
  neighbour. `nanopnp sweep plan`, `sweep run` and `sweep collect` implement it, and
  `sweep run --index` runs one member, so that one member is one job-array task.
- The wall-distance clamp and its NUM-34 gate.

Discharges FR-24, measures QR-06, and adds VER-36 to VER-40.

## [0.2.0-alpha.4] - 2026-09-07

WP10: case-driven runs, the command line and field output
([#24](https://github.com/willemsk/nanopnp/pull/24)).

### Added

- The run driver (`io/run.py`), which walks the stage graph and writes the manifest, the run record
  and the artefacts. Stage 11 extracts the quantities of interest and stage 12 writes the report.
- The `nanopnp` command line, whose exit codes are enumerated (IF-02). `nanopnp reproduce` re-solves
  a run and compares every recorded number (QR-08).
- IF-07 field export as XDMF with HDF5, on the P2 node set. Also `nanopnp/solution/v2`, the persisted
  converged state and operator used for warm starts.

Discharges IF-01, IF-02, IF-07, FR-27 and QR-08, and adds VER-32 to VER-35.

## [0.2.0-alpha.3] - 2026-09-07

WP9: external charge and dielectric fields ([#21](https://github.com/willemsk/nanopnp/pull/21)).

### Added

- `RadialGrid` and the `nanopnp/field/v1` document for gridded (r, z) fields: `.npz` natively,
  OpenDX and MRC through the `structure` extra, and the reference model's `%Grid` table read-only.
- Fixed-charge assembly with PHY-18's axis guard, and a charge-conservation report whose producer and
  consumer legs are kept separate. Also the §4.4 dielectric blend on a supplied solid fraction, and
  the `exclusion` material.
- Stage 7 (`FieldStage`), wired into the case, the continuation ladder and the manifest.

Discharges the consumer halves of FR-14, FR-15, QR-03, PHY-18 and PHY-19, and the read side of
IF-05. Adds VER-29 to VER-31 and VAL-15.

## [0.2.0-alpha.2] - 2026-09-05

WP8: mesh ingestion, quality gates and the reference geometry
([#19](https://github.com/willemsk/nanopnp/pull/19)).

### Added

- `MeshData`, the mesher-adapter seam, with a content hash over a canonical form. MSH 4.1 read and
  write, and MSH 2.2 as the archival format.
- The mapping from physical groups to the vocabulary, with diagnostics that name both sides of a
  mismatch.
- SICN and gamma element-quality gates at 0.3. A failure reports the worst element and its location.
- The ClyA reference geometry, assembled from the delivered 185-vertex pore profile, which also ships
  as the §5.2.1 regression fixture.

Discharges IF-06, VER-10 and QR-12, and adds VER-27 and VER-28.

## [0.2.0-alpha.1] - 2026-09-04

WP7: the case-file schema, content-addressed artefacts and the provenance manifest
([#17](https://github.com/willemsk/nanopnp/pull/17)).

### Added

- The frozen `nanopnp/case/v1` schema. An unknown key is rejected, naming the key and its block, and
  a v0.3 or v0.4 section is refused rather than ignored.
- Content-addressed artefacts, and a result store that uses the content hash as the cache key.
- The eight-group provenance manifest of §5.3.3. Its Deviations group is computed by diffing against
  the validated-default case.
- The `Stage` protocol of FR-27, covering the registry, progress reporting and cooperative
  cancellation.

Discharges IF-03, IF-08, FR-25, FR-26, FR-27 and VER-09, and adds VER-23 to VER-26.

## [0.1.0] - 2026-09-02

**Phase 0, the spike.** The coupled, steady, axisymmetric ePNP-NS system solves on an analytic pore
and is verified against analytic benchmarks. Phase 0 is met on §8.2 criteria 1 to 3. Criterion 4,
the desktop bundle, is deferred by amendment A2 and discharged in Phase 1 under A4. The COMSOL
comparison moved to Phase 1 under A3.

The release gathers six work packages, each of which is tagged and has its own entry in this file:

- WP1, the correction registry and the materials layer (`v0.1.0-alpha.1`);
- WP2, the axisymmetric forms, benchmark geometries and wall-distance field (`v0.1.0-alpha.2`);
- WP3, the scaling, damped Newton, solver gates and factorisation benchmark (`v0.1.0-alpha.3`);
- WP4, the coupled ePNP-NS model and the MMS machinery (`v0.1.0-alpha.4`);
- WP5, the continuation ladder, QoI extraction and envelope (`v0.1.0-alpha.5`);
- WP6, the analyte bodies and force benchmarks (`v0.1.0-alpha.6`).

### Added

- Consolidation ([#13](https://github.com/willemsk/nanopnp/pull/13)). PHY-13 clamp logging now runs
  on the QoI extraction path. The stabilisation mode is recorded in every provenance record (FR-25),
  and correction files are validated through a typed schema at load (FR-16).

## [0.1.0-alpha.6] - 2026-09-02

WP6: analyte bodies and force benchmarks ([#8](https://github.com/willemsk/nanopnp/pull/8)).

### Added

- A rigid analyte body of revolution on the axis, treated as a hard dielectric (part of FR-21,
  brought forward by amendment A1).
- The axial force by three routes: the domain form of NUM-28, the surface form, and the variational
  reaction force. The last is the oracle on the electric–hydrodynamic split (RSK-04).
- VER-19 to VER-22 (Stokes drag, Maxwell stress, Henry's mobility limits, route agreement) and a
  NUM-29 convergence study.

## [0.1.0-alpha.5] - 2026-09-02

WP5: the continuation ladder, QoI extraction and the envelope
([#7](https://github.com/willemsk/nanopnp/pull/7), [#9](https://github.com/willemsk/nanopnp/pull/9)).

### Added

- The nine-stage continuation ladder of NUM-18, warm-started from rung to rung, with the corrections
  enabled last.
- The ionic current by the ψ-domain indicator and by the variational reaction flux, with their
  agreement checked before any number is returned (NUM-24 to NUM-27). The transport number,
  rectification, conductance and EOF are derived from the same integrals.
- VER-11 and VER-17, and the §8.2 criterion 2 envelope as a measured, non-gating run.

### Fixed

- An electrolyte's correction switches were a record, not its behaviour: the classical rungs
  evaluated the full correction set.
- NUM-24's printed sign was wrong for its own electrode convention, and the specification is
  amended.

Discharges FR-17, FR-23 and QR-04, and retires RSK-03.

## [0.1.0-alpha.4] - 2026-08-31

WP4: the coupled ePNP-NS system on the analytic pore ([#6](https://github.com/willemsk/nanopnp/pull/6)).

### Added

- Nernst–Planck with the PHY-05 steric term. Taylor–Hood P2/P1 flow with the hoop-strain term,
  variable density and the ionic body force. The dielectric-gradient forces are opt-in (PHY-23).
- The `PhysicsModel` registry: `epnp-ns`, `pnp-ns`, `pnp`, `pb`, `pb-linear` and `poisson`.
  `pnp-ns` is `epnp-ns` with every correction set to `none`.
- Method-of-manufactured-solutions machinery on the full coupled axisymmetric system.

Discharges VER-14, VER-15, VER-16 and VER-18, and implements FR-20, NUM-02, NUM-03 and NUM-05.

## [0.1.0-alpha.3] - 2026-08-30

WP3: scaling, damped Newton, solver gates and the factorisation benchmark
([#4](https://github.com/willemsk/nanopnp/pull/4)).

### Added

- NUM-09 nondimensionalisation and NUM-10 field-wise row scaling.
- Damped Newton with the reference settings as defaults (NUM-16).
- The positivity, packing and potential gates, each of which aborts naming the field and the
  location (NUM-17, PHY-06).
- UMFPACK with a SuperLU fallback (NUM-21), and the factorisation benchmark of §8.2 criterion 3.

Discharges VER-08 and §8.2 criterion 3.

## [0.1.0-alpha.2] - 2026-08-30

WP2: axisymmetric forms, benchmark geometries and the wall-distance field
([#3](https://github.com/willemsk/nanopnp/pull/3)).

### Added

- The axisymmetric measure, which enforces integration order ≥ 3 on every form carrying `1/r`
  (VER-07).
- Analytic geometries, graded towards the wall (NUM-30), and the mollified wall-distance field
  (PHY-02, NUM-31).
- The `poisson`, `pb` and `pb-linear` models; `pb` is a distinct model (PHY-24). Also the
  variational reaction flux (NUM-25).

Discharges VER-06, VER-07, VER-12 and VER-13.

## [0.1.0-alpha.1] - 2026-08-28

WP1: the correction registry and the materials layer
([#2](https://github.com/willemsk/nanopnp/pull/2)).

### Added

- The five functional forms of PHY-11, each written once and dispatchable over NumPy or NGSolve.
- The `CorrectionModel` registry, with `none` registered rather than branched on, which makes
  PNP-NS a configuration (PHY-21, PHY-22).
- `⟨c⟩` as the arithmetic mean with logged per-species clamping (PHY-01, PHY-13), and `μ_i` derived
  from `D_i⁰` (PHY-14).

Discharges VER-03, VER-04 and VER-05.

[Unreleased]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.10...HEAD
[0.2.0-alpha.10]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.9...v0.2.0-alpha.10
[0.2.0-alpha.9]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.8...v0.2.0-alpha.9
[0.2.0-alpha.8]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.7...v0.2.0-alpha.8
[0.2.0-alpha.7]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.6...v0.2.0-alpha.7
[0.2.0-alpha.6]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.5...v0.2.0-alpha.6
[0.2.0-alpha.5]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.4...v0.2.0-alpha.5
[0.2.0-alpha.4]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.3...v0.2.0-alpha.4
[0.2.0-alpha.3]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.2...v0.2.0-alpha.3
[0.2.0-alpha.2]: https://github.com/willemsk/nanopnp/compare/v0.2.0-alpha.1...v0.2.0-alpha.2
[0.2.0-alpha.1]: https://github.com/willemsk/nanopnp/compare/v0.1.0...v0.2.0-alpha.1
[0.1.0]: https://github.com/willemsk/nanopnp/compare/v0.1.0-alpha.6...v0.1.0
[0.1.0-alpha.6]: https://github.com/willemsk/nanopnp/compare/v0.1.0-alpha.5...v0.1.0-alpha.6
[0.1.0-alpha.5]: https://github.com/willemsk/nanopnp/compare/v0.1.0-alpha.4...v0.1.0-alpha.5
[0.1.0-alpha.4]: https://github.com/willemsk/nanopnp/compare/v0.1.0-alpha.3...v0.1.0-alpha.4
[0.1.0-alpha.3]: https://github.com/willemsk/nanopnp/compare/v0.1.0-alpha.2...v0.1.0-alpha.3
[0.1.0-alpha.2]: https://github.com/willemsk/nanopnp/compare/v0.1.0-alpha.1...v0.1.0-alpha.2
[0.1.0-alpha.1]: https://github.com/willemsk/nanopnp/releases/tag/v0.1.0-alpha.1
