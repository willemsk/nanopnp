# Physics

Under each physics model, five tools configure **Equations**, **Electrolyte**, **Conditions**,
**Variable names**, and **Exposed values**. Views render KaTeX equations, bulk and wall correction
curves with data tables, and interactive `(r, z)` boundary maps (select boundaries by clicking or
with `[`, `]`, and `Enter`, and toggle *Show mesh*). Incompatible fields are marked in place, and
clicking an item in Problems or Changed values jumps straight to the corresponding field.

![The Electrolyte tool of the Physics suite: the electrolyte's parameter set, ions, concentration and temperature beside plots of each correction factor against average concentration and against wall distance](../img/workbench-physics.png)

## Equations

**Equations** marks *Unverified* beside an equation holding a term that no analytic test case
verifies, and lists a term in force with no equation of its own under *Terms not verified*.

## Electrolyte

In **Electrolyte**, *Parameter set* lists the shipped parameter sets and those in the project's
`inputs/` folder. Add your own with *From this computer…*, or press *Clone* to copy the chosen set
into the project; the corrections that used the old set move to the new one. A set of the project's
own shows its whole text in the *Text* box, comments included: edit it there, and leaving the box
saves it. A text the parameter file reader refuses is not saved, and its message says why. Each save
is one step you can undo. The folded *Parameter set* table summarises the set's ions, solvent,
temperature, fitted range, and solid permittivities. *All corrections* switches on every correction
the model reads, and *No corrections* switches them off. A new physics model starts with the
published corrections switched on. A correction that is off counts as a changed value, and its
*Reset* switches the published one on again.

The plot always shows the set's curves: a correction that is not applied is drawn faded and named
"not applied", and the lower graph shows each wall factor alone, whether or not you have typed a
concentration. A correction's *Bulk* and *Wall* switches beside `none` are off and disabled.

## Conditions, variable names, and exposed values

- Clicking a part of the **Conditions** map opens the value it sets: cis and trans the bias, the
  grounded side the ground, the pore wall its wall charge or ion flux, the membrane's faces the
  walls' slip, and a solid domain its permittivity.
- **Variable names** lists each field's unit and a vector's components (such as `u_r, u_z`), and
  still lists the model's fields when the shown study is blocked, with a note saying why.
- In **Exposed values**, you can type one end of a range alone; the other end stays open.
- Each browser tab keeps its own pick, shown study, and *Show mesh* setting.

## Values a form cannot use

A section of a form whose values the chosen model does not read opens folded, with one sentence
saying so; click its title to see its controls, which stay disabled.

If you edited a model's file by hand and it now holds something a field cannot take, such as the
word `wide` for a radius, the field shows that text and names the file. Type a number, with or
without its unit, and it replaces the text in the file; you can undo this like any other edit.
