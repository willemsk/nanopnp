WP8.13: today's workbench leaves, the rebuilt workbench alone (FR-34; ADR-004; §2.6; §5.3.5; QR-16; CON-09; VER-43,
VER-44, VER-78, VER-102 (w) to (y), VER-109; RUL-P8.3-1; RUL-8.11-1; RUL-8.13-1, RUL-8.13-2). The
[plan](../docs/plans/phase-8/wp8.13-todays-workbench-leaves.md) records the work.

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
