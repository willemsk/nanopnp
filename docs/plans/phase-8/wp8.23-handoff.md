# WP8.23 hand-off, implement

- **Step:** implement, items 1 to 3 done (item 3 the compaction checkpoint); item 4, the page's registry, is next.
  No PR for the package is open yet: the branch restarted from `origin/main` after the plan's PR #891 merged at
  `aa27dbc`, so this hand-back's land takes `--lease 0221f1d25fe65ba7b350cd7c8f6a6259f58455d5`.
- **Done:**
  - `3929656` feat: a plugin's kind of item, files of the project (WP8.23 item 1)
  - `af8b979` docs: tick WP8.23 item 1
  - `aa335a4` feat: the listing's suites and kinds, a plugin's settings and terms (WP8.23 item 2)
  - `3dc4ccd` docs: tick WP8.23 item 2
  - `e630125` docs: tick WP8.23 item 3
- **Measured:** `tests/tier1/test_plugin_items.py` 12 tests in 0.5 s; `tests/tier1/test_gui_plugin_side.py` 6 tests in
  2.4 s (one server on `charged-tube`).
- **Decided:**
  - `io/project.py` keeps `split_reference` for the library's kinds alone and adds `split_item`, which also takes
    `<plugin>:<noun>/<name>`; `is_own_kind` (a `TypeGuard`), `is_plugin_kind`, `item_folder` and `PLUGIN_KIND` join it.
    `Library.plugins` is not written while no kind holds an item, so a project with none keeps its file byte for byte.
  - `PluginKind.model` is a callable that returns the body or raises (`NoteFile.model_validate` serves), because
    `core` imports no pydantic; `PluginTerm.name` is in words and its id `<plugin>:<slug>`; `PluginSetting.applies`
    takes Settings' values (`at once`, `next run`, `next start`) and `scope="project"` declares a setting of scope
    `both`.
  - A user's value `<a>.<b>` that no declared setting names is kept unchecked and saved back, whether or not plugin
    `<a>` is installed.
  - The listing's JSON: `plugins[].title`; `suites[]` of `{id, plugin, title, group: "build" | "use", icon, kind}` and
    `kinds[]` of `{kind, plugin, title, one, more, icon, suite, add, managed}`, both in the bar's order (the own from
    `suites/__init__.py:OWN`, then the installed by package and name). The own kinds' `one` is `molecular model`,
    `continuum model`, `physics model`, `study`; today's bar counts say `model`/`models`, so item 4 keeps the bar's
    words (strip the kind from `one`, or keep a small own map) so that nothing seen moves. Each own icon is its id.
  - The frame's `project` read lists `molecular`, `continuum`, `physics`, `study` and each registered plugin kind;
    `comparison` left it (the page never read it).
  - `wire.d.ts`, `workbench-api.d.ts` and the example's copy are not yet changed: item 4 does them with the page.
- **Open:** none.
- **Next:** start item 4 of `docs/plans/phase-8/wp8.23-the-plugin-interface-opened.md`: run `uv run just web` (the
  worktree's `static/` is not committed), then add `web/src/platform/suites.ts` reading `server.listing()`'s
  `suites` and `kinds`, and move `web/src/frame/commands.ts:SUITES` and `SUITE_KINDS`, `ActivityBar.tsx:BRANCHES`,
  `Rail.tsx:KINDS`, `MODEL_WORDS` and `ADDS`, `BottomPanel.tsx:KIND_NAMES` and `icons.tsx:SUITE_ICONS` onto it;
  done when `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_frame.py tests/tier1/test_gui_plugins.py
  -n 4 --dist load` passes.
