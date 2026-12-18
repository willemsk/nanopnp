WP8.25: Python beside the workbench (ADR-004's *Built in Phase 8* and desktop-wrapper NOTEs; §2.6; §5.3.5; FR-28,
FR-32; CON-07, CON-09; VER-115, new; WB-108, WB-121 to WB-123; the Phase 8 plan's criterion 20; RUL-8.25-1 to
RUL-8.25-3). The [plan](../docs/plans/phase-8/wp8.25-python-beside-the-workbench.md) records the work, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, *Copy Python* at the end of each Analysis plot group's *Export*, and the command
  *Copy Python of the plot in front*: a short script on the clipboard that opens the project by its folder, reads
  the plot's numbers by `project.results.data` and saves its figure by `export_figure`, naming the group by its id
  and a map over a sweep by the scrubber's point.
- **Added**: in `nanopnp gui`, *Open in Marimo* beside it, and *Open the plot in front in Marimo*: a marimo notebook
  of the same steps saved as `notebooks/<group>.py` in the project, never over a notebook there, and opened in a new
  browser tab. The workbench starts one `marimo edit` server per project, on the loopback with a token of its own
  kept off its command line, and stops it with itself. Without the `notebook` extra, the action is held and names
  it.
- **Added**: in `nanopnp gui`, the *Console* tab, last in the bottom panel in every suite, and *Show the Python
  console*: Python run in a process of its own per project, started by the first source sent, with the open project
  as `project` and the package as `nanopnp`; IPython's prompt where it is installed and a plain prompt otherwise,
  its status naming which; *Interrupt* (or `Escape`) and *Restart* (asked first), set in the box as icons; and the
  last 100 sources recalled by the arrow keys. Each source is coloured by Python's syntax, in the box as you type
  and above it once sent, and stands with its output as one block whose output folds by a chevron. A source is at most 64 kB and one runs at a time; the console keeps its last 5,000 lines, as text alone;
  *Restart* and the server's stop end the process and what it started within 5 s.
- **Added**: the workbench follows the open project's files: a change that another program, the console or a
  notebook makes to the project file, a model, study or sweep file, the results file, an input or a run is shown
  within about a second, forgetting what an undo forgets of it. A change from outside is no step of the history,
  and the undo of an edit of a file changed since is still refused.
- **Added**: `Project.results.data`, `figure`, `script` and `notebook`; `nanopnp.api.project.scripts`.
  `Project.export` copies the project's `notebooks/*.py`.
- **Added**: the `console` extra, `ipython>=9.19.1` (BSD-3-Clause, with fifteen packages each under a BSD, MIT, ISC
  or Apache-2.0 licence). `nanopnp gui --selftest` runs `1 + 1` in the console's IPython shell where it is
  installed.
- **Added**: to the plugin interface, still version 0, the host's hidden command `app:show-bottom` (`{tab}`), which
  opens the bottom panel on a tab the shown suite lists.
- **Added**: in `nanopnp gui`, *Copy Python* and *Open in Marimo* also stand as icons in each Analysis plot's own
  toolbar, after its saves, and *Export*'s two buttons show the same icons beside their words. To the plugin
  interface, still version 0, an action's `symbol`, an icon drawn before its label, and a scene's `commands`, which
  a view's toolbar draws as icons that run a workbench command.
- **Changed**: the frame's writes that make, clone, rename or delete an item, a new study and an import name the
  topics of each kind of item they write, so that a page reads those items again.
