# WP8.01 hand-off

## Step

Implement, after item 4: items 1 to 4 are committed and ticked; item 5 is next. This helper stopped here to
leave items 5 and 6 to a fresh context.

## Done

- `a596df9 docs: tick WP8.01 item 1, the fixture solved`
- `23a3a5d feat: the spike's thin build in the trial's layout, renamed (WP8.01 item 2)`, `f95f835` its tick
- `82b4731 feat: the trial's seam, the server over the solved fixture (WP8.01 item 3)`, `54aeff4` its tick
- `7d4d477 feat: the map's three routes, its commands and the real cut's table (WP8.01 item 4)`, and its tick
  with this note.

## Measured

- In the plan's Outcomes of items 1 to 4. Besides: the server's warm-up, `trial`'s potential raster and 64³
  volume, 55 to 58 s after start; `coarse`'s 0.5 to 0.7 s.

## Decided

- The build's commands, from `spikes/wp8.01/host`: `npm ci` once a tree (`host`, each `../plugins/*`);
  `npm run build` (host, `dist/`); `npm run plugins` (each plugin, then its wheel into `../wheels/`); then
  `bash ../env.sh`, which makes `.venv` once and installs the wheels again. `host/scripts/shared.mjs` copies
  `shared/web/*` over each tree's `src/shared/` copy before a build: edit `shared/web/` alone.
- The server: `spikes/wp8.01/.venv/bin/python spikes/wp8.01/server/server.py --fixture <git common
  dir>/wp8.01/fixture --dist spikes/wp8.01/host/dist --port 8822 [--freeze <dir>]`. Wait for its log line
  `coarse's potential held` before measuring. The static page: `npm run static -- <freeze dir>` writes
  `host/static/`.
- Playwright: `NODE_PATH=$(npm root -g) node <script>`; the checks used `--use-angle=swiftshader
  --enable-unsafe-swiftshader`. A view's `probe()` is read as `window.__trial.state().probes[<view id>]`, a
  view id `map:trial:potential`.
- A new plugin copies `plugins/table/`'s shape: `nanopnp_trial_<name>/__init__.py` with the entry point in
  `nanopnp_trial.plugins`, `vite.config.ts` writing `nanopnp_trial_<name>/static/index.js`, and its own
  `src/shared/` holding the `shared/web` files it imports.

## Open

None.

## Next

Item 5 in `docs/plans/phase-8/wp8.01-the-kits-trial.md`: create `spikes/wp8.01/plugins/molecule/` (Mol* 5.13.1
from `src/nanopnp/gui/web/assets/molstar/`, started as `assets/bridge.js:init` starts it, reading
`wb.data.structure(run)`) and `spikes/wp8.01/plugins/outline/` (Plotly, `wb.data.contour(run)`, the plan's
outline commands and the properties' r and z fields), then `cd spikes/wp8.01/host && npm run plugins && bash
../env.sh`.
