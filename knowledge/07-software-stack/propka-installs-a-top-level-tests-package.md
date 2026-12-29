---
type: Library Behaviour
title: propka installs a top-level tests package
description: propka 3.5.1 puts its own tests package into site-packages, so the name tests is the repository's only where the repository leads sys.path, as pytest arranges once tests/ is a package.
tags:
- software
- library-behaviour
- testing
sources:
- id: wp830
  resource: records/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md
  title: WP8.30 plan, D13 and the Outcome of item 17
generated:
  by: claude-code
  at: '2026-12-17T00:00:00Z'
verified:
- by: process:import probes in the locked environment at 4fbf0cf
  at: '2026-12-17T00:00:00Z'
---

## propka installs a top-level tests package

propka 3.5.1, which PDB2PQR brings in, lists a top-level `tests/` package in its wheel's `RECORD`, so the locked
environment holds `site-packages/tests/__init__.py` beside propka's own test modules. Any import of `tests` resolves
to whichever folder comes first on `sys.path` **[verified][^wp830]**.

- **Outside pytest:** `python -c "import tests"` run from the repository's root finds the repository's `tests/`,
  since the current folder leads `sys.path`; `python -I -c "import tests"` finds propka's **[verified][^wp830]**.
- **Before `tests/` was a package:** test modules imported one another and the GUI helpers by bare name, and
  `tests/conftest.py` registered itself in `sys.modules` as `tests.conftest` so that the helpers which imported it
  under that name did not reach propka's package **[verified][^wp830]**.
- **With `__init__.py` in `tests/` and each folder beneath:** pytest 9.2's default `prepend` import mode puts the
  folder above the outermost package, the repository's root, at the front of `sys.path`. `tests` is then the
  repository's, imports between test modules are absolute (`from tests.gui.gui_server import …`), and two test
  modules of one name in different folders collect apart (`tests.gui.test_same`, `tests.tier1.mesh.test_same`)
  **[verified][^wp830]**.

A script that imports a test helper outside pytest must therefore run from the repository's root, or put it first
on `sys.path` itself.

[^wp830]: [WP8.30's plan](../../records/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md), D13's
    grounding, probed with pytest 9.2.0, and the Outcome of item 17; the two `python` probes run again in
    this container at `4fbf0cf`.
