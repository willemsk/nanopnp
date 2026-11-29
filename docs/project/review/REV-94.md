---
id: REV-94
title: 47 public functions and methods carry no docstring, and nothing checks them
area: documentation
severity: low
status: fixed
ruling: '[WP45](../../plans/phase-4/wp45-prose-strip.md)'
---

# REV-94 — 47 public functions and methods carry no docstring, and nothing checks them

*Area:* documentation. *Severity:* low. *Found:* WP45 review (`docs/code_reviews/CODE_REVIEW_006.md`, finding 4).

L4 as amended asks for a condensed docstring on every public function, class and method, but ruff's D101–D107 stay off (L4's consequence column) and VER-72 (h) checks only the `nanopnp.PUBLIC` names. Ruff D101, D102, D103 and D106 find 47 public names without one, among them `CancelFlag.cancelled`, the `NumpyOps` and `NGSolveOps` methods and 17 methods of `physics/stabilisation.py`. They were missing on `main` before WP45 too (51 there); the strip removed none.

**Fixed** in WP45 (§8.2.11 L10): the 47 docstrings are written, and D101 to D103 and D106 hold in `src/nanopnp`.
