---
id: REV-77
title: Pinning every artefact schema at v0.5 removes the cache-bust a payload change needs
area: process
severity: medium
status: fixed
ruling: '[WP42](../../plans/phase-4/wp42-verification-checks.md)'
---

# REV-77 — Pinning every artefact schema at v0.5 removes the cache-bust a payload change needs

*Area:* process. *Severity:* medium. *Found:* PR #91 (WP42 review pass).

**Measured.** §5.3.2 relied on the schema version to bust a cache when a payload contract changed. With every identifier at `v0.5` until v1.0, a later payload change is a cache hit on an old store the loader cannot open; the docstrings in `io/artefact.py` still explain `v2` that way (D9, D14b).

**Fixed.** The author ruled the docstrings and the specification follow G6 (WP42, "Docs + spec to match G6"): the three `io/artefact.py` docstrings no longer promise a version bump and SPECIFICATION §5.3.2 names the route that replaces it (stage 10's `algorithm_revision`, REV-71). A payload-version counter for the other stages is not built; a change to one of their payloads is the author's ruling on a store invalidation until then.
