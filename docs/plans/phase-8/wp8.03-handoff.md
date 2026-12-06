# WP8.03 hand-off

**Step.** Implement, at the first compaction checkpoint: items 1 to 4 done and ticked; item 5, the host
and `about`, is next.

**Done.**

- `d879fd8` feat: the workbench's front end built into the package (item 1); `2a98199` its tick
- `07f4576` feat: the plugin interface, version 0, and the workbench plugins' door (item 2); `77997c0` its tick
- `5c45356` feat: the rebuilt workbench's server, behind `nanopnp gui --next` (item 3); `97a5b47` its tick
- `5fceed6` docs: Item 4: the compaction checkpoint, ticked

**Measured.**

- The PR's Measured so far, verbatim: Measured (plan): 1 session, 1 sub-agent, 0.6 agent hours, 4
  touches; claude-fable-5-2 0.10 M out, 12 M cached, claude-opus-5-5 0.00 M out, 1 M cached. Measured
  (plan, second helper): 1 session, 1 sub-agent, 0.2 agent hours, 0 touches; claude-fable-5-2 0.07 M out,
  7 M cached.
- `uv run just web`: 2.1 s with `npm ci`, 0.7 s with the lock unchanged; `web/node_modules` 30 packages,
  76 MB; 13 bundled `@lumino/*` packages, all BSD-3-Clause.
- `uv build --wheel`: 0.9 s, the wheel holds `nanopnp/gui/workbench/static/` (5 files at item 1).
- `tests/tier1/test_gui_workbench.py`: 1.8 s. The commit hook's Tier 1: 133 s.

**Decided.**

- `core/plugins.py:WORKBENCH_PLUGINS` is a `Registry` without `door=`: `test_fr25_every_registry_with_a_door_…`
  requires each registry with a door to be read by the case check and the run's record, and no case
  selects a plugin. `workbench_plugins()` loads the extensions, then returns the registry's plugins. The
  door still records kind `workbench_plugin`, keyed by its handlers' code in name order (reads, then
  writes); a test of it is in `tests/tier1/test_extensions.py`.
- `web/licences/index.json` holds `allowed` (0BSD, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, MIT) and
  `texts`, a name or a `prefix/` to a text file; the build writes `static/licences/packages.json`.
- `index.html` links `./tokens.css` with Vite's `vite-ignore`; the host is built with `base: "./"`.
- The server: `gui/workbench/app.py` (`install`, `listing`, `register_own`, `require_built`, `STATIC`,
  `INTERFACE = 0`, `PACKAGE = "nanopnp"`, pydantic `Listing` and `PluginEntry`), `interface.py` (`Context`
  with `project`, `topics` and `changed(topic)`; `Arrays.encode()`, each array padded to 8 bytes, a bad
  dtype an `InvalidValueError`, so a 422), `events.py` (`Events`; `stream()` yields `()` once listening,
  which the route sends as the comment `: listening`). A read's query drops `token`. `Guard.stopping`
  holds `Events.close`, which `_Server.shutdown` calls; `--dev` with `--next` stops on uvicorn's
  `timeout_graceful_shutdown`. `serve` refuses without built files by `MissingFileError` (exit 3).
- `test_gui_workbench.py` imports `CLI`, `_start` and `_stop` from `test_gui_screens` (as `test_cli.py`
  imports from another test file). Its listing assertion names `fixture`, not yet `about`: item 5 adds
  `about` to it.
- This container's Playwright wants `chromium_headless_shell-1255`, which is absent; the browser tests
  skip in the hook. Run item 5's test with
  `NANOPNP_CHROMIUM=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome | head -1)`, as `gate.sh run`
  sets it.

**Open.** None.

**Next.** Item 5, the host and `about`: read the trial's host for reference,
`git show 2da6e04d3a11ed859cb99599c88e728d2b772d5f:spikes/wp8.01/host/src/platform/<loader|state|workbench|workspace|commands>.ts`
(fetch it with `git fetch origin 2da6e04d3a11ed859cb99599c88e728d2b772d5f --depth=1` where absent), then
write `web/src/platform/` and `web/src/main.ts`, `host.css` and `web/plugins/about/index.ts` as the plan's
*Implementation details* say, build with `uv run just web`, and write `tests/tier1/test_gui_plugins.py`
on fixture plugins; add `about` to `test_gui_workbench.py`'s listing assertion.
