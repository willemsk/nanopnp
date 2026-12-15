WP8.22: undo and redo (ADR-004's *Plugins*; FR-31, FR-32, FR-34; QR-16; VER-102 (t), (u); VER-107 (k); VER-108
(g); VER-111; WB-107, WB-110; RUL-P8.4-3, RUL-8.20-1; RUL-8.22-1 to RUL-8.22-5). The
[plan](../docs/plans/phase-8/wp8.22-undo-and-redo.md) records the work, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: in `nanopnp gui`, undo and redo. Ctrl+Z takes back the project's last edit and Ctrl+Shift+Z puts it
  back, from the keyboard, a new *Edit* menu after *File* that names the step, and the command palette's *Edit*
  area; both keys can be rebound in the settings. Every edit is covered but a setting: a value set or reset, a model
  or study made, renamed or deleted, a sweep's axes, an outline's vertices, and the values a tool holds before
  saving, such as Prepare structure's orientation, the staged charge edits, a range typed at one end and the model
  chosen in Physics. After an undo or a redo, a notice says what changed, with *Show*, which opens its item and its
  field; nothing moves by itself, and the log keeps a line. The history holds the last 1,000 edits of each project
  until the workbench stops, and the project's browser tabs share it. Meso's *Undo* and *Redo* buttons run the same
  history.
- **Added**: `Project.reload`, which reads the project file again after it was written outside the object, and
  `ProjectWindow.close_item`, which takes an item from the open items, the current one and the saved views.
- **Added**: to the plugin interface, still version 0: `Command.outsideText`, which leaves a command's keys to a
  box that takes typed text once text is typed there, as *Undo* and *Redo* leave Ctrl+Z and Ctrl+Shift+Z to the box's
  own text; the frame's read `history` (`{undo, redo}`, each the next step's label or null), its writes `undo` and
  `redo` (each answering `{label, item, path}`), and the topic `frame:history`; and the command `app:show-item`
  (`{item}`), which shows an item in its suite.
- **Changed**: every served write but the frame's `export` and `quit`, a plugin's too, is recorded as one step of
  the history of the project open when it arrives; a write that changes nothing records nothing, and no write names
  its inverse. A project's writes now run one at a time, so a long one, such as a large import, holds the next back.
- **Changed**: a value's *Reset*, *Reset* in the changed values, *Stop exposing*, *Remove variable*, *Remove axis*
  and *Discard edit* act at once and ask nothing, Ctrl+Z bringing the value back; *Discard edit* loses its
  ellipsis. Deleting a model, *Cancel all*, *Reset the layout*, *Quit* and a plugin's own `confirm` still ask.
- **Changed**: an undo never overwrites a file changed outside the workbench: a tracked file or project-file key
  changed since the edit refuses the undo, says why and empties the history. An undo that would remove an item
  while it builds is refused, the history kept. No build, run or stored result is undone, and a structure file
  copied into the project stays after its import is undone.
