# Physics

The **Physics** suite configures the governing equations, electrolyte properties and corrections,
boundary conditions, custom field names, and exposed study parameters through five tools:
**Equations**, **Electrolyte**, **Conditions**, **Variable names**, and **Exposed values**. Views
render live KaTeX equations, bulk and wall correction curves with companion data tables, and an
interactive `(r, z)` boundary map (select boundaries by clicking or with `[`, `]`, and `Enter`,
and toggle *Show mesh*). Incompatible fields are flagged in place, and clicking an item in
**Problems** or **Changed values** focuses the corresponding control directly.

![The Electrolyte tool of the Physics suite: the electrolyte's parameter set, ions, concentration and temperature beside plots of each correction factor against average concentration and against wall distance](../img/workbench-physics.png)

## Equations

**Equations** displays one card per governing equation, with interactive chips beneath each card
representing its terms and switches:

- **Checked chip:** active in the solve; click to disable the switch or omit the term.
- **Locked chip:** required by the selected model; hover or focus with the keyboard to see why
  (for example, *Poisson* is mandatory in every coupled model).
- **Migration chip:** switches the drift of the ions in the electric field, under the ion equation.
  Switching it off is for teaching, and studies that use the continuation ladder are blocked until
  you switch it on again or set *Continuation* to `none`.
- **Arrow chip:** controlled by another switch; click to jump there (for example, when *Flow* is
  off, *Inertia* links to *Flow*).

Hovering a chip highlights the matching term inside the rendered equation. Press `Tab` to enter an
equation's chip bar and use arrow keys to move between chips. Equations omitted by the active model
keep a muted card explaining why.

### Composing a model {#composing-a-model}

You can omit *Advection* (convective ion transport) or *Body force* (electro-osmotic forcing on the
fluid), and add individual terms registered by
[installed extension packages](../extensions.md#a-single-term). The *Terms you can add* column
lists every available term with its equation, target equation, package name, and verification
status; click *Add* to include it (or *Remove* if the model file lists an incompatible term).

- **Tracking changes:** A summary box lists all terms that differ from the base model; click *Use
  every term of …* to restore defaults (undoable with `Ctrl+Z`). Switching to a different
  registered model clears your custom term list (also undoable).
- **Shared models & study overrides:** Edits affect every study sharing the model—click *Copy for
  this study* first to isolate changes. If the active study overrides `physics.terms` itself, a
  banner notes that **Equations** displays the model's terms rather than the study's.
- **Continuation:** Composed models solve in a single step, so studies using the continuation
  ladder are blocked until you set *Continuation* to `none` (click *Go to Continuation* to jump
  directly). Strongly charged pores may not converge without continuation.
- **Forces from extensions:** A summary line beneath the momentum equation lists every active body
  force, including forces added by extensions.

For the YAML equivalent (`physics.terms`), see
[Composing a model from its terms](../case-files.md#composing-a-model).

### Unverified terms

An *Unverified* badge beside an equation or chip marks a term that no analytic test case verifies
(active terms without a dedicated equation appear under *Terms not verified*). No reference
verifies a composed model as a whole, even when every individual term is verified.

## Electrolyte

In **Electrolyte**, *Parameter set* lists both built-in parameter files and custom files stored in
the project's `inputs/` folder:

- Upload a custom file with *From this computer…*, or click *Duplicate* to copy the active set into
  the project (active corrections automatically switch to the new set).
- Project-owned parameter files are editable in the *Text* box (including comments); leaving the
  box saves changes as an undoable step. A text that the parameter file reader refuses is not
  saved, and its message says why.
- Open the collapsed *Parameter set* summary table to inspect ions, solvent, temperature, fitted
  concentration range, and solid permittivities.
- Use *All corrections* or *No corrections* to toggle every correction together. New physics models
  start with the published ePNP-NS corrections enabled; disabling a correction flags it as a
  changed value, and its *Reset* button restores the published default.

The correction plots always display the parameter set's curves: disabled corrections are drawn
faded and labelled *"not applied"*, and the lower panel always shows wall-distance factors
regardless of whether a concentration is entered. *Bulk* and *Wall* switches beside `none` stay off
and disabled.

## Conditions, variable names, and exposed values

- **Conditions:** Click any region or boundary on the map to focus its setting—`cis`/`trans` for
  bias, the grounded electrode for ground, the pore wall for wall charge or ion flux, membrane
  faces for wall slip, and solid domains for relative permittivity.
- **Variable names:** Lists each field's unit and vector components (such as `u_r, u_z`), staying
  visible even when the active study is blocked (with a note explaining why).
- **Exposed values:** You may specify only a minimum or only a maximum bound; the other end remains
  unbounded.
- **Per-tab view state:** Each browser tab maintains its own selection, active study, and *Show
  mesh* toggle. A duplicated tab starts from defaults without affecting the original tab.

## Disabled sections and invalid hand-edited values

Sections ignored by the chosen physics model open collapsed with a one-sentence explanation;
expanding them shows their controls in a disabled state.

If a hand-edited model file contains an invalid value (such as `wide` for a numeric radius), the
field displays that raw text and names the file. Entering a valid number (with or without a unit)
overwrites the invalid value and can be undone normally.
