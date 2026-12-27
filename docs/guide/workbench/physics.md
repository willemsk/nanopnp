# Physics

Under each physics model, five tools configure **Equations**, **Electrolyte**, **Conditions**,
**Variable names**, and **Exposed values**. Views render KaTeX equations, bulk and wall correction
curves with data tables, and interactive `(r, z)` boundary maps (select boundaries by clicking or
with `[`, `]`, and `Enter`, and toggle *Show mesh*). Incompatible fields are marked in place, and
clicking an item in Problems or Changed values jumps straight to the corresponding field.

![The Electrolyte tool of the Physics suite: the electrolyte's parameter set, ions, concentration and temperature beside plots of each correction factor against average concentration and against wall distance](../img/workbench-physics.png)

## Equations

**Equations** shows the model that you solve, one card for each equation. The chips under an equation
are its terms and its switches:

- **A chip with a tick** is in force. Press it to leave the term out, or to turn the switch off.
- **A chip with a lock** cannot change. Rest the pointer on it, or reach it with the keyboard, to read
  why. *Poisson*, for example, is the main part of its equation, which cannot be solved without it.
- **A chip with an arrow** depends on another control, and pressing it takes you there. With *Flow* off,
  *Inertia* leads to *Flow*.

Pointing at a chip colours the part of the equation that its term writes. The chips of one equation are
a single stop of the Tab key; move between them with the arrow keys. An equation that the model does
not solve keeps its card, which says why.

### Composing a model {#composing-a-model}

You can leave out *Advection* (the flow carrying the ions) and *Body force* (the ions driving the
flow), and add single terms from [installed packages](../extensions.md#a-single-term). The column
*Terms you can add* holds every term that is not in the model, with its equation, the equation it goes
to, its package, and whether an analytic test case verifies it. Press *Add* to bring one in. *Remove*
stands there instead where the model's file names a term that the model can never solve.

- **What changed:** a box in the form names the terms that differ from the registered model.
  *Use every term of …* puts them all back, and each press is one step that you can undo.
- **Studies that share the model** all solve the composed one. Press *Fork for this study* first to
  change it for one study alone.
- **A study's own terms:** where the study that you see sets its own terms, a note in the form says so,
  because the equations show the model's terms and not the study's.
- **Continuation:** a composed model is solved in one stage, so a study that uses the continuation
  ladder is blocked until you set *Continuation* to `none`. *Go to Continuation* takes you there. A
  strongly charged pore may then not converge; `nanopnp` stops and says so.
- **Another model:** choosing another registered model drops your list of terms and says so, with
  *Undo*.
- **Forces from a package:** a sentence under the momentum equation names every force that the solve
  applies there.

The same choice in a case file is `physics.terms`; see
[Composing a model from its terms](../case-files.md#composing-a-model).

### Unverified terms

*Unverified* beside an equation, or on a chip, marks a term that no analytic test case verifies. A term
in force with no equation of its own is listed under *Terms not verified*. No reference verifies a
composed model as a whole, even where each of its terms has a test.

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
- Each browser tab keeps its own pick, shown study, and *Show mesh* setting. A duplicated tab starts
  from the defaults, and what you choose there leaves the original tab as it was.

## Values a form cannot use

A section of a form whose values the chosen model does not read opens folded, with one sentence
saying so; click its title to see its controls, which stay disabled.

If you edited a model's file by hand and it now holds something a field cannot take, such as the
word `wide` for a radius, the field shows that text and names the file. Type a number, with or
without its unit, and it replaces the text in the file; you can undo this like any other edit.
