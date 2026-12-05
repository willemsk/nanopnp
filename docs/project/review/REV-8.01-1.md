---
id: REV-8.01-1
title: The trial's static build cannot be published as built
area: interface
severity: low
status: open
ruling: none; found at WP8.01's item 11, when D9's page was published; the trial is not rebuilt for it (the spike is removed at the ship)
---

# REV-8.01-1: The trial's static build cannot be published as built

Found at WP8.01's item 11. The static build of `spikes/wp8.01/host/` names each frozen answer by its URL-encoded
query (`frozen/api/mesh/quantity%3Dpotential%26run%3Dtrial`, `frozen/api/tree/_`): `frozenName` in
`shared/web/api.ts` and `frozen_name` in `server/server.py`, which writes them under `--freeze`. The artifact host
that `/np-gui publish` uses refuses `%` in a path and serves only listed extensions, `.json` and `.txt` among them,
not `.bin` and not a file without one. D9's page was therefore published as a transformed copy, built outside the
repository: each frozen file renamed to its decoded query with every character outside `[A-Za-z0-9._-]` made `_`,
the JSON answers ending `.json`, the mesh and raster written as base64 text ending `.b64.txt`, the fetch in the
built bundle mapped the same way, and `LICENSE.molstar` published as `LICENSE.molstar.txt`. The copy was checked
in the container (Playwright 1.63.0, 1440 × 900: every frozen file answered, no page error); the repository's
build is unchanged, so a rebuild of it would not publish without the same transform.

A later package that freezes a page of the rebuilt workbench for the author to try meets the same host.

*Recommendation:* the package that first builds such a page names each frozen file within `[A-Za-z0-9._-]`, with
an extension by content type (`.json`; binary as base64 text ending `.txt`), in the freezing server and the page's
fetch alike, and `np-gui/publish.md`'s `live` bullet states the host's two limits.
