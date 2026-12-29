WP0.1151: the code base tidied before the next phases (IF-03, FR-32, QR-13, QR-14; VER-134, new; VER-47, VER-93, VER-109,
VER-112, VER-115 and VER-133 amended; RUL-0.1151-1 to RUL-0.1151-6). Files of earlier versions are refused and no longer
converted, the repository's own tools leave the installed package, and every long module of the library is split. No equation,
stored result or number changes. The [plan](../docs/plans/standalone/wp0.1151-tidy-codebase.md) records the work.

- **Added**
  - The refusal of a file from an earlier version names the identifier that the file declares, the present one and the lines to
    edit, and leaves the file as it is. *Files from earlier versions*, a section of the guide, gives the steps for a case, a
    physics model, a project, your own library and a finished run.
  - `Staleness.unread`, the refusal of a run that this version cannot read. `Project.runs.stale` lists such a run as out of
    date, and the other runs of its study still compare.
  - Checks that stop a change to this repository: a warning that no filter names fails its test, unused code fails the front
    end's build, ruff and mypy report more kinds of fault, and a source file holds at most 1,000 lines, except the older files
    that a list names, which may not grow. `CONTRIBUTING.md` describes them.
- **Changed**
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
    Python reference is still imported from where it was.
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
