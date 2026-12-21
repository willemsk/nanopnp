---
type: Software
title: An installed extension loads the library
description: Any distribution with a nanopnp.extensions entry point, once installed, makes every process that loads the extensions import the registrar and with it most of the library, so a stage listing imports stage modules and VER-25 and VER-32 fail. A development plugin such as Comment Mode therefore runs beside the environment, never installed into it.
tags:
- extensions
- packaging
- import-cost
sources:
- id: extensions
  resource: src/nanopnp/core/extensions.py
  title: ExtensionState.load, which imports the registrar only when an entry point is installed
- id: adr-004
  resource: specification/05-software-design/06-architecture-decisions.md
  title: SPECIFICATION.md ADR-004's NOTE on the front end rebuilt, Comment Mode
generated:
  by: claude-code/0.8.0-alpha.16
  at: '2026-12-21T00:00:00Z'
verified:
- by: process:tests/tier1/cli/test_cli.py::test_ver32_stage_list_imports_no_stage_module
  at: '2026-12-21T00:00:00Z'
---

## An installed extension loads the library

`nanopnp.core.extensions` reads the `nanopnp.extensions` entry points once a process, and imports
`nanopnp.pipeline.registrar` only when at least one is installed. The registrar imports the
library's builders to check what an extension registers: the charge, geometry, I/O, materials,
mesh, numerics, physics and post-processing subpackages, some 90 modules of `nanopnp`.

### One installed entry point makes a stage listing import stage modules **[tested: tests/tier1/cli/test_cli.py::test_ver32_stage_list_imports_no_stage_module]** {#one-installed-entry-point-makes-a-stage-listing-import-stage-modules}

With Comment Mode installed into the development environment as an editable path source of the
`dev` group, on 21 December 2026, the push gate's VER-32 and VER-25 tests failed: listing the
stages imported `nanopnp.geometry.region`, a stage module. Its own package imports nothing beyond
`nanopnp.core.errors`; the registrar's import, which any installed entry point triggers, did it.

So a development plugin runs beside the environment instead. `uv run just comment-mode` starts
the workbench with `uv run --with-editable ./tools/comment-mode`, an overlay that exists for that
command alone; the browser test unpacks the plugin's wheel onto its own server's `PYTHONPATH`, as
VER-101 does with the example plugin; and the side tests read the package from its folder, which
installs no entry point.
