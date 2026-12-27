WP8.19: the close of Phase 8 (FR-23, FR-25, FR-31, FR-32; QR-08, QR-13, QR-16; VER-45, VER-48, VER-78 and
VER-102 to VER-126 where the fixes reach them; RUL-8.19-1 to RUL-8.19-9). It fixes the open review items that no later
phase or package owns, measures every screen and every speed of the workbench again, and reports the phase. The
[plan](../docs/plans/phase-8/wp8.19-the-close.md) records the work, [the audit](../docs/design/audit/wp8.19.json) the
measures, and [the phase's plan](../docs/plans/phase-8/phase-8-the-workbench-rebuilt.md) the end-of-phase report.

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
  - A map's colour bar takes less of its width, and its key stands under the plot. Names in Analysis's tree of results
    wrap, and a long list of values in a sweep wraps in its box.
  - *Delete* in Analysis's tree of results asks nothing first, since undo takes it back.
  - The compact density and the tight spacing reach the guided route's card, the status line and a form's switches. A
    table's chevron follows *Reduced motion*. A column headed *Figure* reads *Value*.
  - `nanopnp gui <new folder>` makes no project where the front end is not built.
  - In the plugin interface, still version 0, what a plugin keeps through `state.get` is held by project. Use
    `state.shared` for a value that every project shares.
- **Fixed**
  - In a box that finds a choice as you type, such as *Residue* in *Charge edit*, text typed as the form was drawn could
    be added after the choice already held. It then matched nothing, and Enter kept the choice held in place of the one
    typed. A choice read again while you type no longer replaces your text either.
  - A model whose prepared file holds only some of a structure's chains keeps those chains when every chain is ticked, and
    a run whose study names another project's model is no longer always out of date.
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
