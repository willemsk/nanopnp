WP0.1151: the code base tidied before the next phases (IF-03, IF-05, FR-32, QR-13, QR-14; VER-134, new; VER-29, VER-47,
VER-49, VER-93, VER-109, VER-112, VER-115 and VER-133 amended; RUL-0.1151-1 to RUL-0.1151-15). Files of earlier versions are
refused and no longer converted, the repository's own tools leave the installed package, and every long module of the library
and of the workbench's front end is split. The author then had seven open points settled (RUL-0.1151-8 to RUL-0.1151-14) and
two faults of the map fixed. No equation, stored result or computed number changes. The [plan](../records/plans/standalone/wp0.1151-tidy-codebase.md) records the work.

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
