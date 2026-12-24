**WP8.16, the audit and polish** ([plan](../docs/plans/phase-8/wp8.16-the-audit-and-polish.md)).

- **Added**
  - In *Analysis*, the line under a map of a solved field gives the value under the pointer with its unit, after r and
    z: on a map of one run or a sweep's point, on each half of a mirrored pair, and on a difference.
  - A plugin's form can put one action beside its main one in the footer that stays in view: `beside=True` on an
    `Action`.
- **Changed**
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
