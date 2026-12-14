WP8.20: the frame tightened and made robust (ADR-004's NOTE on the front end rebuilt and its *Plugins*; FR-31,
FR-32, FR-34, FR-35; QR-13, QR-16; VER-102 (q), (r); VER-110; WB-103, WB-104, WB-110; RUL-P8.2-9, RUL-P8.4-4 to
RUL-P8.4-6, RUL-P8.4-12, RUL-P8.4-15; RUL-8.20-1 to RUL-8.20-3; REV-8.07-2, REV-8.10-2). The
[plan](../docs/plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md) records the work, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: `ProjectModels.rename` and `ProjectModels.delete`. A rename follows the model's every name: a study's
  `models`, a variant's `variant_of`, the project file's `built_with`, `open` and `current`, and the saved dock's
  views. A deletion is refused while a study, a linked variant or a `built_with` value names the model, the refusal
  naming each; `check=True` refuses as the deletion would and writes nothing.
- **Added**: `nanopnp.io.variables.typed_number`, which reads a number typed with an optional unit, `1e-6` or
  `100 mM`, exactly in a case path's unit, or as a plain number with no path; an empty text is None.
- **Added**: in `nanopnp gui`, a 52 px suite bar of icons that carries the folded tree's counts and states; the
  properties pane folds (Ctrl+Alt+B) and *Focus* (Ctrl+Shift+F) folds both panes and the bottom panel; the views keep
  at least 420 px. The properties pane has one head and a footer, kept in view, holding the tool's main action and
  its checks' verdict. From 768 to 960 px the tree and the properties open in a drawer over the views.
- **Added**: the tree makes continuum and physics models, and clones, renames and deletes any model, asking before
  a deletion. The dock closes the active view (Ctrl+Alt+W), moves to the next area (Ctrl+Alt+G), and a tab bar's menu
  splits, maximises and closes the area's other views. The bottom panel shows a run's progress by its rungs, clears
  finished entries, cancels all and retries a failed one, and its log is searched and copied.
- **Added**: to the plugin interface, still version 0: a note's `ok` tone and `verdict`, which the footer draws;
  `Command.hidden`, which keeps a command out of the palette; and the server's answer to a served write, which
  names the topics the write changed.
- **Changed**: the plugin interface, version 0, in two ways a plugin may need to follow. A number field's `set`
  receives the text typed, such as `"1e-6"` or `"100 mM"`, and null where the box is emptied, in place of a number;
  a served write receives the same text, which `typed_number` reads. A served tool's `states`, called with no
  `item`, answers for every item at once, by item, and with `item` that item's alone as before. The example
  plugin's `states` and `set_value` show both.
- **Changed**: the frame's panes open at 188 and 230 px in place of 240 and 280 px, and grow with a window wider
  than 1440 px; the project file's frame gains `properties_folded` and `focus`; saved sizes stand until *Reset the
  layout*. A tree's levels are set in by 12 px in place of 20 px. A tab's label drops its model's name while the
  views shown name one model.
- **Changed**: the workbench's server keeps a queue per project, *Solves at once* counting over them all, under one
  lock over the queue and the builds' polls. A lost event stream is said by a notice and, once it reopens, each topic
  is read again. A write is followed by one read of its form, and the tree reads its states once a suite.
- **Fixed**: an optional number can be cleared, Enter then leaving a box writes once and Escape restores it, a
  field's label focuses its box, a dialog submits on Enter, an action shows that it runs and an upload its progress,
  and *Changed only* keeps a table's changed rows. The palette lists no internal command and finds a setting by a
  keyword. The settings say whether a change is the user's or the project's, and the frame honours reduced motion.
  A passed quality gate shows in the `ok` tone, and the pressed tab is repaired without reading Lumino's private
  members.
