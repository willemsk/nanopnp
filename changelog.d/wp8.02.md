WP8.02: the alternative measured (QR-16; RUL-P8.2-12; RUL-8.02-1, RUL-8.02-2; REV-8.01-1, REV-8.01-2). The
[plan](../docs/plans/phase-8/wp8.02-the-alternative-measured.md) records the work, and
[the report](../docs/design/trial/map-report.md) the map drawn by vtk.js and by a canvas of the project's own beside
Plotly's three routes.

- **Changed** (development): the kit's measures take the two new routes. `frames.cjs` times `canvas` and `vtk`;
  `kit.sh` reads `NANOPNP_KIT_ROUTES` and `NANOPNP_KIT_ROUTE`; a frozen page names its files within the artifact
  host's limits (`np-gui/publish.md`). Nothing a user runs changes.
- **Added** (documentation): the map's report, its criteria's walk on each new route, the results of the container
  and T4 runs and the renders of the map on three routes in both themes, under `docs/design/trial/`.
