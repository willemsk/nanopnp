The follow-ups of the interactive pages: a press in the workbench is no longer lost when a field is saved under it, the
documentation's figures share one axis style, and its site shows the keyboard's focus (VER-102 (aa), WB-161; RUL-p1142-1
to RUL-p1142-3). The [figure style](../docs/design/figures.md#axes) records the rules for the axes.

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
