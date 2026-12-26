WP8.17: the guided route and the full guide (FR-36, QR-10, FR-25, FR-32, FR-34, FR-35; VER-126, new; VER-48 and VER-102
(r); WB-139, WB-151 to WB-155; the Phase 8 plan's criteria 10 to 12; RUL-8.17-1 to RUL-8.17-9). An empty project starts
from a structure, and a route leads from there to a conductance. The
[plan](../docs/plans/phase-8/wp8.17-the-guided-route-and-the-full-guide.md) records the work, and
[the audit](../docs/design/audit/wp8.17.json) the measures.

- **Added**
  - In `nanopnp gui`, the *Guided route*, on the start page and in the *Help* menu: eight steps from a structure to a
    conductance. It lights one control at a time and says what to do, leaves every other control usable, and can be left
    at any step. It opens at the first step that the project has not done.
  - An empty project shows *Start from a structure*: a structure file dropped, chosen or fetched by its PDB ID makes a
    study and its three models at once, as one step of Undo. *Use the example pore* does so with ClyA, which the install
    now ships (`data/structures/clya-2wcd.pdb.gz`, chains A to L of PDB entry 2WCD, 0.55 MB).
  - `Project.first_study(structure)` makes that first study from Python.
  - Each table, plot, map and molecule that is empty holds one button that leads to what is missing.
  - A PQR file, dropped or chosen, starts a new molecular model. The model opens on *View*.
  - *Delete…* on a study. Its runs stay, and *Analysis* lists them under the deleted study, until *Remove the runs of
    deleted studies…* in *Settings › Runs and storage*. Undo brings the study back, but not runs that were removed.
  - `Project.studies.delete`, `Project.runs.kept_of`, `Project.runs.deleted`, `Project.storage.clear_deleted` and
    `Project.runs.standing`, which says whether a run stands as its study does now.
  - The guide has a page for the route and one for each suite, each with a current picture.
  - To the plugin interface: a tool's state takes `held=True`, by which an item opens on its first tool that can be
    used, and a scene or a form's table takes the button of its empty state, `leads_to` in the scenes' builders.
- **Changed**
  - A new physics model holds the published corrections. A correction that a model leaves unset counts as off, and is now
    marked as changed; *Reset* on a correction writes the published one. *Migration*: a physics model made empty in an
    earlier version solves as before and shows its unset corrections as changed. Press *Reset* on each to switch it on.
  - A full copy of a model that an import or the Library brings into another project forgets the model it was copied from.
  - The guide's page on the workbench is the overview. Its headings stay, and those of the suites link to their pages.
- **Fixed**
  - A model or a study made, renamed or deleted keeps nothing that the workbench held for an earlier one of its name:
    staged edits, drafts, picks and dismissed warnings.
  - A project made in a folder where the workbench had another open starts with nothing held for that one. A tab that
    still shows the earlier project reloads. One whose connection was lost can no longer write into the new project: its
    write is refused, and it says so. *New project* there first stops a solve of the earlier project, and where one does
    not end in 15 s it makes nothing and says so.
  - A damaged or empty structure file, or a trajectory that is no NetCDF file, is refused by name in plain words wherever
    it is read. It ended some reads with an internal error.
  - A box left while its value is read again no longer sends its old text over a newer value, in a form's boxes and in
    its boxes of several lines.
  - *Study* shows the project map after its shown study is deleted, where the view area was left blank.
