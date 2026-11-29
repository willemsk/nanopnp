---
id: REV-05
title: The shells read the nanopnp facade
area: coupling
severity: low
status: fixed
ruling: '[WP39](../../plans/phase-4/wp39-backend-registries.md)'
---

# REV-05 — The shells read the nanopnp facade

*Area:* coupling. *Severity:* low. *Found:* WP37's shipping review (PR #80).

**Measured.** `cli → nanopnp` (`from nanopnp import __version__` and `PUBLIC`) is the one `top`
edge pointing up the order outside `io`, and `gui → nanopnp` (`gui/probe.py`, inside a function)
the one deferred one. Neither closes a cycle. Its `upward:` row carried no finding, against the
layering file's own header.

**Resolved.** WP39 D9: a new `core/public.py` holds `__version__` and `PUBLIC`. The facade imports both, and `cli/__init__.py`, `cli/reference.py` and `gui/probe.py` import from `nanopnp.core.public`. The `upward:` and `deferred_upward:` lists in `modularity-layering.yaml` are now empty.
