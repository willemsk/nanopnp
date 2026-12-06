WP8.03: the ground of the rebuilt workbench (ADR-004; VER-101; §2.7, §5.5, §7.6; RUL-P8.3-3, RUL-P8.3-6;
RUL-8.03-1, RUL-8.03-2). The [plan](../docs/plans/phase-8/wp8.03-the-ground.md) records the work. No user's
default changes: the rebuilt workbench opens only by `nanopnp gui --next`, under construction until WP8.04.

- **Added**: the rebuilt workbench's front end, TypeScript in `web/` built by `uv run just web` into the
  package, which the sdist and the wheel carry; the release refuses a wheel without it, and the bundled scripts'
  licences are listed in `THIRD-PARTY-LICENSES.md`.
- **Added**: `nanopnp gui --next`, a window that loads plugins and lists them with the project's own plugin
  `about`; without built files it refuses, naming `uv run just web`. A tab keeps its own state.
- **Added**: the plugin interface, `WorkbenchApi` version 0, and the extension door
  `Registrar.workbench_plugin`, which registers a plugin's front end and its Python side's named reads and
  writes. A plugin that fails as the page loads it is refused by name, what it registered is removed, and the
  workbench and the other plugins carry on.
- **Added** (documentation): the guide's page [Plugins](../docs/guide/plugins.md), with a view's accessibility
  duty, and the example `examples/plugin/`, a TypeScript plugin that the project's checks build and load at
  every change.
- **Changed** (development): the push gate and CI's `tier1` shard need Node 22.12 or later and build the front
  end; the kit's scripts read the page through `window.__nanopnp`.
