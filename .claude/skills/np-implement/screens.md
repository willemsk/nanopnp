# An item that changes a screen or a message

`wp.md` beside this file sends an item here, before it builds, where it changes a screen or writes a
string a user reads.

An item that changes a screen (`src/nanopnp/gui/`, the front end, `docs/design/`) runs `/np-gui render
<target>` and reads each changed screen before its commit; before it builds the screen it reads the
`impeccable:impeccable` craft floor, where the host has the plugin (`/np-gui`). A page error or a failed check stops the
item.

**A screen or a message.** Before the commit of an item that writes a string a user reads or a screen,
check it against the standing rules (`docs/design/workbench.md`):

- no requirement, ruling or finding identifier or section number in the string; the identifier goes
  to the error's `rule`, a comment at the line or the documentation (WB-80);
- plain words, no Python repr of a list or a mapping, a constraint as a short formula (WB-81);
- a form's row on one line with its unit and reset icon, its words across the panel (WB-82);
- a child row set in under its parent with a guide line (WB-83); a long name in a table on one line,
  whole in its tooltip (WB-84); a key on a plot of two series or more (WB-85); a title on its
  content's left edge (WB-86).
