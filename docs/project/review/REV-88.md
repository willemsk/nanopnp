---
id: REV-88
title: No check remains that the public API carries its docstrings
area: verification
severity: medium
status: fixed
ruling: '[WP44](../../plans/phase-4/wp44-simplify-the-loop.md)'
---

# REV-88 — No check remains that the public API carries its docstrings

*Area:* verification. *Severity:* medium. *Found:* WP44 review (`/code-review xhigh`).

D101 to D107 are off (§8.2.11 L4), so no automated check says a symbol of `nanopnp.PUBLIC` or a new package `__init__.py` has its docstring, which the rule requires. With them on, D101, D103 and D104 report nothing today and only D102 reports (51 protocol methods).

**Fixed.** The author's ruling, taken on the recommendation: a Tier 1 test. VER-72 (h) (`tests/tier1/test_public_docstrings.py`) requires a docstring on every module of `src/nanopnp` and on every function or class named in `nanopnp.PUBLIC`, and is shown to name a bare module and a bare public name. The ruff rules D101 to D107 stay off for WP45.
