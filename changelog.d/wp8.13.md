WP8.13: today's workbench leaves, the rebuilt workbench alone (FR-34; ADR-004; §2.6; §5.3.5; QR-16; CON-09; VER-43,
VER-44, VER-78, VER-102 (w) to (y), VER-109; RUL-P8.3-1; RUL-8.11-1; RUL-8.13-1, RUL-8.13-2). The
[plan](../docs/plans/phase-8/wp8.13-todays-workbench-leaves.md) records the work.

- **Removed**: `nanopnp gui --classic` and the first workbench it opened, with its NiceGUI pages, its field viewer
  on NGSolve's `webgui` and its uPlot charts; `nanopnp gui --classic` is now refused as an unknown option.
  `nanopnp.post.scenes` and the field viewer's half of `nanopnp.gui.render` go with them.
- **Removed**: `Project.runs.new_comparison`, `comparison` and `set_comparison`: a project's comparisons are read
  into its results file (RUL-8.11-1). `ProjectWindow.layout`, `save_layout` and `nanopnp.io.project.SuiteLayout`:
  the project file's `layout`, which an earlier release wrote, is dropped as the file is read and never written.
