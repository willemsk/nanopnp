---
type: Library Behaviour
title: The workbench's front end built into the wheel (WP8.03)
description: How the rebuilt workbench's TypeScript is built by Vite into a folder git ignores and hatchling carries into the sdist and the wheel, what the gate and the release check, what TypeScript 7 and Lumino's dock did that the plan did not say, and what a plugin built the same way costs.
tags:
- software
- library-behaviour
- gui
- packaging
sources:
- id: wp8.03-plan
  resource: records/plans/phase-8/wp8.03-the-ground.md
  title: WP8.03 plan, D1, D2, D8 and D9, and its Grounding
generated:
  by: claude-code/0.7.0-alpha.16
  at: '2026-12-06T00:00:00Z'
---

## The workbench's front end built into the wheel (WP8.03)

The rebuilt workbench's sources are TypeScript in `web/`, one npm package and its lock. `uv run just web`
builds them into `src/nanopnp/gui/workbench/static/`, the host's page, its assets, the project's own plugins,
the interface file and the licence texts, and then builds the example plugin and its wheel (ADR-004's
packaging NOTE; RUL-P8.3-3).

### Ignored by git, carried by the wheel

Hatchling leaves out of the sdist and the wheel a file that `.gitignore` names, and `uv build` builds the
wheel from the sdist. `[tool.hatch.build] artifacts` naming the static folder puts it back into both: it is the
build's option, not the wheel target's. The example's `pyproject.toml` does the same for its own
`static/` **[verified][^wp803]**. `release.yml` builds the front end on the tag's tree and refuses a wheel whose
listing lacks `nanopnp/gui/workbench/static/index.html`: a release built without Node would otherwise ship a
workbench with no page.

The output must be ignored by git: `gate.sh` hashes the tree as `git add -A` sees it before and after its
checks, and a file the build wrote that git tracked would move the hash and fail the gate that built it
**[verified][^wp803]**.

### What the build costs

`npm ci` runs only where the lock, or since WP8.19 a file of `web/patches/`, differs from the copy the last install
left in `node_modules/.lock`, by `cmp`. The script `postinstall` then applies the patches with `patch-package`, and
the script `build` checks them again; it needs `--error-on-fail`, because without it a patch that does not apply ends
with status 0. Vite keeps a patched package that the component tests load in `node_modules/.vite` until the lock or
`patches/` moves, so a package changed by hand is not what the next test run reads.
In this container, Node 22.23.5: `uv run just web` took 2.1 s with the host's `npm ci` and 0.7 s without; with
the example's build and wheel added, 2.6 s and 1.6 s. The host's `node_modules` held 30 packages, 76 MB, of which
13 `@lumino/*` packages are bundled, each BSD-3-Clause and none shipping its licence text, which `web/licences/`
keeps. The example's `npm ci` installed 17 packages, its `index.js` was 1.36 kB and its wheel 6 files
**[verified][^wp803]**.

### What the libraries did that the plan did not say

- TypeScript 7.0.2 refuses a CSS side-effect import (`import "./host.css"`) unless `tsconfig.json` has
  `"types": ["vite/client"]`, which declares the module **[verified][^wp803]**.
- `@lumino/widgets` 2.11.0's `DockLayout` gives each widget the role `tabpanel` and `aria-labelledby` its tab,
  whose text is the widget's `title.label`, and sets no description. The host adds `aria-describedby` a hidden
  element that holds the view kind's `keys` [tested: tests/gui/frame/test_gui_plugins.py::test_ver101_b_the_examples_panel_is_named_by_its_title_and_described_by_its_keys].
- A plugin's module is imported by its address at run time (`import(/* @vite-ignore */ url)`), so the host's
  build is the same whatever plugins are installed [tested: tests/gui/frame/test_gui_plugins.py::test_ver101_c_the_built_front_end_is_the_same_with_plugins_installed].
- An unpacked wheel on `PYTHONPATH` is a distribution `importlib.metadata` finds, as a hand-written
  `.dist-info` is ([An installed extension found by its entry point](an-installed-extension-found-by-entry-point.md)):
  the example's wheel, unpacked with `zipfile`, loads in the workbench with nothing installed
  [tested: tests/gui/frame/test_gui_plugins.py::test_ver101_a_the_example_loads_its_view_shows_its_read_and_its_command_is_listed].

### Running the browser tests here

This container's Playwright asks for `chromium_headless_shell-1255`, which is absent, so the browser tests skip
unless `NANOPNP_CHROMIUM` names the full Chromium under `/opt/pw-browsers/`; the push gate runs none of them
(RUL-p822-2), and CI's Tier 1 leg does. They run with it set, and Node on `PATH` from `/opt/node22/bin`. The nine tests of `test_gui_plugins.py` took
3.8 s **[verified][^wp803]**.

[^wp803]: Measured on 6 December 2026 while WP8.03 was built, in this container, at the commits of its items 1 to
    6; recorded in the plan's Grounding ([WP8.03](../../records/plans/phase-8/wp8.03-the-ground.md)) and its
    build's hand-off notes.
