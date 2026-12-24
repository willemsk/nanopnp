WP8.16: the audit and polish (FR-31, FR-35's NOTE; QR-13, QR-16; VER-125, new, and VER-88 (e); WB-52, WB-78, WB-112,
WB-148 to WB-150; the Phase 8 plan's criteria 4, 11 and 14; RUL-8.16-1 to RUL-8.16-16). Every text of the workbench is
read against one set of rules, a *Units* setting shows every number and box in natural units or SI, and every screen is
measured for accessibility. The [plan](../docs/plans/phase-8/wp8.16-the-audit-and-polish.md) records the work, and
[the audit](../docs/design/audit/wp8.16.json) the measures. No `pdflatex` was at hand, so no copied table was compiled.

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
