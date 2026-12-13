WP8.04: the frame of the rebuilt workbench (ADR-004 and its NOTE on the background server; IF-09, FR-31, FR-34;
QR-16; §5.3.5; VER-78, VER-101, VER-102; WB-64 to WB-73; RUL-8.04-1 to RUL-8.04-5; REV-235 to REV-237, REV-273,
REV-275). The [plan](../docs/plans/phase-8/wp8.04-the-frame.md) records the work, [the round's
record](../docs/design/reviews/2026-12-07-wp8.04-frame.md) the author's rulings on the layout, and [the
audit](../docs/design/audit/wp8.04-criteria.md) the frame against WCAG 2.2.

- **Changed** (breaking): `nanopnp gui` opens the rebuilt workbench, which holds the frame and no suite yet; the
  suites move into it from WP8.05. `nanopnp gui --classic` opens today's workbench with its six suites, and
  `--next` is gone. Without built files the default refuses, naming `uv run just web` and `--classic`: an install
  from `git+https` builds no front end and opens its workbench with `--classic` alone.
- **Changed** (breaking): the project file is `nanopnp/project/v0.9`, with the frame's sizes, folds and each
  suite's views in its `workspace`. A `v0.6` file reads as its upgrade; a project saved by this version is
  refused by 0.8.
- **Changed** (breaking, the plugin interface, still version 0; [Plugins](../docs/guide/plugins.md)): `Form` and
  `Field` replace `ViewProperty`. A view's `properties()` returns a `Form`, sections of fields of four kinds,
  each with its unit, default, changed mark, reset and refusal, drawn by the host; a `set` that rejects with
  `{refusal}` shows it at the field. Change a list of `ViewProperty` into
  `{ sections: [{ fields: [...] }] }`, each field with `kind: "number"`. `frame`, `app` and `workspace` are
  reserved: no plugin takes those names, and the host's commands are owned by `app` and `workspace`.
- **Added** (the plugin interface): `tools.register(tool)`, a tool listed in a suite whose pane is a `Form`;
  `notify(text, link)`, a notice with a link that runs a command, which the log keeps; `term(id, text)`, a
  glossary marker for a view's own words.
- **Added**: the frame (WB-65 to WB-73): a title bar with its menus, the changed count and the palette; the
  suites' bar; the project tree, its selection driving the properties pane's one form; a view area of splits and
  tabs, laid out per suite and kept in the project; a bottom panel of the queue, the log, filtered by entry, the
  problems and the changed values; a settings window with a keys list that changes, unbinds or resets a chord;
  the command palette; the project dialogs; a help page with the glossary. Below 960 px wide the frame stacks
  its regions and the page scrolls (WCAG 2.2 1.4.10).
- **Added**: `nanopnp gui --detach` starts the server in the background and returns once it is ready;
  `nanopnp gui` finds a running one and opens it, `nanopnp gui --stop` ends it with its runs, and *Quit* in its
  page does the same. Another computer reaches it through the user's own `ssh -L` forward of its port
  ([the guide](../docs/guide/workbench.md)); no login, relay or wider listening is built.
- **Changed**: the glossary's meanings are written once, in `nanopnp.gui.web.glossary`, from which the
  documentation build renders the design document's *Glossary*; each term the frame uses is marked on screen.
- **Changed** (documentation): the install pages give the release's wheel first and the install from the
  source beneath it.
- **Changed** (development): the front end is React 19.3.1 and React Aria Components 1.23.0, and Biome 2.6.10
  checks `web/` and `examples/plugin/` inside `uv run just web`; `render_workbench.py` shoots the frame, and
  with `--kit` measures it against criterion 4.
