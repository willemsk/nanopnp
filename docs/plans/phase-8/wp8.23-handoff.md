# WP8.23 hand-off, implement

- **Step:** implement, items 1 to 7 done (item 7 the compaction checkpoint); item 8, tabs, menus, the bus and titles,
  is next. No PR for the package is open yet.
- **Done:**
  - `67cdf18` feat: the page's suites and kinds from the listing (WP8.23 item 4)
  - `05eb48d` docs: tick WP8.23 item 4
  - `71f46d2` feat: a plugin's jobs in the queue and its stream to the page (WP8.23 item 5)
  - `6646711` docs: tick WP8.23 item 5
  - `70c9afd` feat: files of any size sent as parts of a write (WP8.23 item 6)
  - `116ea1b` docs: tick WP8.23 item 6
  - `c7abc54` docs: tick WP8.23 item 7
- **Measured:** `tests/tier1/test_gui_plugin_side.py` 13 tests in 3.7 s (VER-113 (i)'s 70 MB part among them);
  `test_gui_frame.py` with `test_gui_plugins.py` 90 browser tests in 85.6 s (`-n 4 --dist load`);
  `test_gui_molecular.py` 14 browser tests in 77.8 s; the three fast static files 38 tests in 24 s.
- **Decided:**
  - A refused plugin's suites and kinds stay in the bar, as VER-102 (w) asks its banner to say the plugin did not
    load; the plan's item 4 carries the Outcome. `platform/suites.ts:suitebox` holds `set`, `all`, `get`, `kindOf`,
    `kinds`, `kind`, `homeOf`, `on` and `version`; `frame/commands.ts:useSuites()` redraws a component on it, and
    `syncSuiteCommands` makes `app:suite-<id>` with Ctrl+Alt+`place` (the listing's place, 1 to 9).
  - A kind's + runs its `add` with `{kind}`: the own `app:new-model`, a plugin's default `app:new-item`, both hidden
    commands opening the `new-model` dialog worded by the kind's `one`. The bar's count leaves out an own kind's
    leading id (`countWords`). `icons.tsx:SUITE_ICONS` is `OWN_ICONS`; an icon ending `.svg` is the address
    `plugins/<plugin>/<icon>`, read once and inlined with its scripts and `on*` handlers removed.
  - `Host(opened, plugin, events)`; `Context.queue(label, work, *, item, tool)` returns the entry's number and
    pumps the queue; `Job` has `cancelled`, `say`, `steps`, `changed`, `send`, `progress` and `last`; a channel is
    `<plugin>:<name>`, the name `[a-z0-9][a-z0-9-]*`. `Events.stream` yields `Message(topics, channel, data)`, the
    empty one first; `Events.bind(loop)` runs in `server.py`'s `lifespan`.
  - A multipart write's file parts join the values under their part's names as `Upload(name, size)` with
    `closed`, `open()` and `save(path)`; at most 16 files and the one `values` field. `nanopnp gui` also requires
    `python_multipart`. `test_gui_frame.py`'s fixture keeps a sent file's bytes as base64, its assertions unchanged.
  - `changelog.d/wp8.23.md` is started with items 4 to 6 and the upload's break; item 13 completes it.
  - The upload's sending line (*Sending <name>, n %* and *Cancel*) is the only screen that moved; no
    `/np-gui render` was run, and item 12's `RUN` and item 14's digest cover it.
  - In this container a browser test needs `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
- **Open:** none.
- **Next:** start item 8 of `docs/plans/phase-8/wp8.23-the-plugin-interface-opened.md`: run `uv run just web`, then
  add `web/src/platform/bottom.ts` and `web/src/platform/bus.ts` (registries as `platform/tools.ts` is), kept by
  `platform/workbench.ts`, and move `BottomPanel.tsx:SUITE_TABS` onto `bottom.register` from
  `web/plugins/analysis/index.ts`; done when `NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/tier1/test_gui_frame.py
  tests/tier1/test_gui_analysis.py -n 4 --dist load` passes.
