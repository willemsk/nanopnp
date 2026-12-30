WP0.1201: the workbench's screens lose the small faults that earlier reviews left (FR-31, FR-32, IF-09, QR-13, QR-16; VER-142,
new; VER-102, VER-103, VER-106, VER-107, VER-112, VER-114, VER-116, VER-117, VER-121 and VER-125 amended; RUL-0.1201-1 to
RUL-0.1201-3). A layer list takes one line a layer, views stand one under another in a narrow window, Analysis opens on a plot,
and technical names explain themselves. No equation, stored result or computed number changes. The
[plan](../records/plans/standalone/wp0.1201-screen-items.md) records the work.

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
