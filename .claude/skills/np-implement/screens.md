# An item that changes a screen or a message

`SKILL.md` beside this file directs an item here before building whenever the item changes a screen or writes a user-facing string.

If an item changes a screen (`src/nanopnp/gui/`, the front end, `docs/design/`, or `records/design/`), read the `impeccable:impeccable` craft floor before building where the host has that plugin (`/np-gui`), and run `/np-gui render <target>` to inspect each changed screen before committing. A page error or a failed check stops the item.

**A screen or a message.** Before committing an item that writes a user-facing string or changes a screen, verify it against the standing rules in `docs/design/workbench.md`:

- Keep requirement, ruling, and finding identifiers as well as section numbers out of user-facing strings; place the identifier in the error's `rule`, a line comment, or the documentation instead (WB-80).
- Use plain words rather than a Python `repr` of a list or mapping, and write any constraint as a short formula (WB-81).
- Keep each form row's box, unit and reset icon on one line, put what explains a field in its `help`, which stands behind an (i) symbol by its name, and put a value that must stay in sight, such as what an empty box stands for, in its `hint` (WB-82, WB-119).
- Indent a child row beneath its parent with a guide line (WB-83).
- Keep a long name in a table on a single line and show the full name in its tooltip (WB-84).
- Include a key on any plot with two or more series (WB-85).
- Align every title to the left edge of its content (WB-86).
