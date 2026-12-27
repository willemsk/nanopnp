# The guided route

The guided route walks you from an empty project to your first pore conductance in eight steps. At
each step, the workbench highlights one control and displays a card explaining what to do. Every
other control stays interactive, so you can adjust parameters, inspect other suites, or exit the
route at any time.

![The first step of the guided route: the window is dimmed around the button Save prepared structure of Prepare structure, a card beside it says to press it, and the ClyA structure stands behind them](../img/workbench-route.png)

## Starting the route

- **From the start page (no project open):** under *Guided route*, click *From a structure to a
  conductance…*, choose a folder for the new project, and the route starts automatically.
- **With a project open:** choose *Help → Guided route* or run it from the command palette
  (`Ctrl+K`). The route follows the active study and resumes at the first incomplete step.

You can supply a PDB or mmCIF file from your computer, fetch an entry by PDB ID, or click *Use the
example pore* to start with the bundled Cytolysin A (ClyA) structure.

## Using the step card

- **Next** advances to the next step. While a requirement is missing, *Next* stays disabled and the
  card explains what is needed (including valid parameter ranges).
- **Back** returns to the previous step without undoing any changes.
- **Show it** refocuses the current step's control if you have navigated elsewhere.
- **Leave the route** (or `Escape`) closes the guide while keeping all your progress; restarting
  the route later resumes at the first incomplete step.

Reloading the browser tab automatically reopens the route at the first incomplete step.

## The eight steps

1. **Load a structure.** Drop a structure file onto the project, browse for one, fetch by PDB ID,
   or use the example pore. The workbench creates your first study with three linked models. If the
   pore is not yet aligned to the z-axis, click *Save prepared structure* (your original file is
   left untouched), then click *Build ensemble* if prompted ([Molecular](molecular.md#load-a-structure)).
2. **Assign atomic charges.** Click *Build molecular model* to protonate each residue at the
   selected pH (typically 1–2 minutes for a full protein pore).
3. **Build the mesh.** Click *Build mesh* to extract the pore outline, attach the membrane and
   reservoirs, and generate the finite-element triangulation ([Continuum](continuum.md)).
4. **Set the salt concentration.** Keep the default 0.15 M or enter another concentration within
   the fitted validity range shown on the card ([Physics](physics.md#electrolyte)).
5. **Set the applied bias.** Enter a nonzero voltage (at 0 V on symmetric reservoirs, no net
   current flows to compute conductance).
6. **Start the solve.** Click *Run study*. A full protein pore at default mesh resolution can take
   tens of minutes; the solve continues in the background even if you close the browser tab.
7. **Monitor progress.** Watch progress in the bottom queue while continuing to work in the
   project. If the run fails, the card displays the cause and links directly to any offending
   parameter.
8. **Read the conductance.** The card reports the computed conductance and applied bias alongside
   the *Quantities* tab. Click *Finish* to close the route.

Steps whose outputs already exist are marked complete automatically—for instance, a molecular model
created from a PQR file skips preparation and protonation.

## Where to go next

- Visualise electrostatic potential, ion concentrations, and electro-osmotic flow in
  [Analysis](analysis.md).
- Run a voltage [sweep](study.md#setting-up-a-sweep) to obtain a full current–voltage curve.
- Inspect or manually refine the extracted pore contour in [Meso](meso.md#outline).
- Create a second study with a different salt concentration or physics model and compare both runs
  in [Study](study.md) and [Analysis](analysis.md#compare-runs).
