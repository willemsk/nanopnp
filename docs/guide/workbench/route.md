# The guided route

The guided route leads you from an empty project to the conductance of a pore, in eight steps. At
each step it dims the window around one control, and a card beside that control says what to do. The
route only points: every control stays usable, so you can change a value, open another suite, or
leave the route whenever you like.

![The first step of the guided route: the window is dimmed around the button Save prepared structure of Prepare structure, a card beside it says to press it, and the ClyA structure stands behind them](../img/workbench-route.png)

## Start the route

- **With no project open:** under *Guided route* on the start page, press *From a structure to a
  conductance…*. Choose a folder for the new project, and the route starts in it.
- **With a project open:** choose *Guided route* in the *Help* menu, or run it from the command
  palette (`Ctrl+K`). The route follows the study you have open and starts at the first step that is
  not done.

You need a structure of your pore: a PDB or mmCIF file on your computer, or the PDB ID of an entry.
Without one, press *Use the example pore* to start from the ClyA structure that `nanopnp` ships.

## The card

- *Next* goes to the next step. While a step still needs something, *Next* is held and the card says
  what is missing. When a value is out of range, it gives the range.
- *Back* returns to the step before. It undoes nothing.
- *Show it* opens the step's control again and puts the focus on it, if you have looked elsewhere in
  the meantime.
- *Leave the route*, or `Escape` in the card, closes it. Your project keeps everything you have
  done, and you can start the route again later: it finds the first step that is not done.

The card moves on only when you press *Next*. If you reload the page, the route opens again at the
first step that is not done.

## The eight steps

1. **Load a structure.** Drop a structure file on the project, choose one, fetch one by its PDB ID,
   or use the example pore. The workbench makes a study and the three models it pairs. If the pore
   does not stand along the z axis yet, press *Save prepared structure*, which turns it and leaves
   your own file as it is; then press *Build ensemble* where the card asks for it. See
   [Molecular](molecular.md#load-a-structure).
2. **Give it its charges.** Press *Build molecular model*. Each residue gets its charge at the pH
   shown. A whole pore takes a minute or two.
3. **Build the mesh.** Press *Build mesh*. This traces the pore's outline, adds the membrane and the
   reservoirs, and divides them into triangles. See [Continuum](continuum.md).
4. **Set the salt.** The box already holds a concentration of 0.15 M. Keep it, or type another one
   within the range the card gives, over which the electrolyte's corrections were fitted. See
   [Physics](physics.md#electrolyte).
5. **Set the bias.** Type a voltage that is not 0: at 0 V there is no conductance to compute.
6. **Start the run.** Press *Run study*. A whole pore at the default mesh can take tens of minutes.
   The run goes on if you close the page.
7. **Follow the run.** The queue in the bottom panel shows how far the run is, and you can go on
   working in the project. If the run fails, the card gives the cause and, where one value is to
   blame, a button that leads to it.
8. **Read the conductance.** The card gives the conductance and the bias it was computed at, and the
   *Quantities* tab lists it with the current. Press *Finish* to close the route.

If your model already holds what a step would build, that step counts as done. For example, a model
made from a PQR file has nothing to prepare or protonate.

## Where to go next

- Plot the potential, the concentrations, and the flow of the run in [Analysis](analysis.md).
- Run the study at several voltages with a [sweep](study.md#setting-up-a-sweep) to get a
  current–voltage curve.
- Check the outline that the workbench traced, and correct it if you need to, in
  [Meso](meso.md#outline).
- Give a second study another salt or another physics model, and compare the two runs, as described
  in [Study](study.md) and [Analysis](analysis.md#compare-runs).
