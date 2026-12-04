# Phase 8: what the plan's round found, for WP8.01's plan

**Status: a hand-over, written on 4 December 2026 at `/np-plan phase 8`; it decides nothing.** `/np-plan wp 8.01`
reads it first, checks each line again in the code, takes what holds into its Grounding and deletes this file in
the plan's commit. The code was read at the tree of the plan's commit; the web pages on 4 December 2026; nothing here was run.

## The map's data

- Today's map sends no triangles: `gui/web/analysis.py` `field_map` rasters `post.fields.field_grid`'s uniform
  grid, and `/api/analysis/image` (`pages.py`) returns a PNG.
- Two layers do send a mesh as JSON lists, `vertices_nm`, `triangles` and `values`: `gui/web/plane.py`
  `_mesh_layer`, from `plot.data.mesh_elements`, and `deployed_layer`, from `post.deployed.ElementMeans.read`.
- No library function returns triangles with a solved field's values for an (r, z) map. `post.fields.field_at`
  reads one point by its cell's own basis, which C3 compares with.

## The measures that exist

- `.claude/scripts/gui/redraw.cjs` times a redraw from a pointer's release: `--picks 20`, `--gap-ms 1500`,
  `--warmup 3`, `--json`, `--trace <file>`, `--headed`. It splits the server's share, the fetch and the paint, and
  prints the GPU string. K7, C2 and P2 start from it.
- `.claude/scripts/gui/shoot.cjs` measures text contrast, non-text contrast and target size in the page (K2).
- The browser tests launch Chromium with `--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader`
  (`tests/tier1/test_gui_screens.py` `BROWSER_ARGS`); the state `solved` is `gui/web/states.py` `SOLVED`.

## The kit

- NiceGUI's `app.storage.tab` is per browser tab and survives a reload; `app.storage.client` is per connection
  and does not ([its guide for agents](https://github.com/zauberzeug/nicegui/blob/main/nicegui/llms.md)). K5 turns
  on the first.
- NiceGUI 4.1.0 bundles plotly.js 4.2.0 (`nicegui/elements/plotly/package-lock.json`; the `3.8.2` in its
  `dist/index.js` is d3's). The plan's line that plotly.js has no 2D trace for a filled triangle mesh was read
  from version 3's documentation: check it at 4.2.0.
- Seen on 4 December 2026 in an informal build outside the repository, on plotly.js 4.3.1 from npm, not
  checked at the bundled 4.2.0: `Plotly.react` on a heatmap with a contour trace throws "reading 'z'" when only
  a shape of the layout changed and the same arrays are passed again; a fresh outer array avoids it. And
  Dockview 8.11.1's `keyboardNavigation` needs modules of `dockview-enterprise`, which is commercially
  licensed: on a miss, WP8.02's plan counts hand-written keys for a Dockview workspace.
- The spike's traps still bind: `ui.run_javascript` times out after 1 s unless told otherwise, and a folder named
  `nicegui/` shadows the package ([the report](../../design/spike/report.md), *What the build taught*).

## The Colab route

- [Google's guide](https://developer.chrome.com/docs/web-platform/webgpu/colab-headless) installs
  `vulkan-tools libnvidia-gl-525` and `google-chrome-stable` on a T4 runtime, checks `nvidia-smi` and
  `vulkaninfo --summary`, and launches with `--no-sandbox --headless=new --use-angle=vulkan
  --enable-features=Vulkan --disable-vulkan-surface --enable-unsafe-webgpu`. It names WebGL only in passing, gives
  no string that proves the card is used, and no Chrome version. The trial reads WebGL's unmasked renderer itself.
- [The Colab tool](https://github.com/googlecolab/google-colab-cli) installs by `uv tool install google-colab-cli`,
  on Linux and macOS. `colab run --gpu T4 SCRIPT` runs a local script and releases the machine; `colab upload`
  sends a file; `colab usage` shows the rate and the balance.
- **It logs in by OAuth**, with a client file at `~/.colab-cli-oauth-config.json`, or by `--auth adc` through
  `gcloud`; its tokens are kept in `~/.config/colab-cli/sessions.json`. Its pages state no token in an environment
  variable, no login on a remote machine, no price per hour, no licence and no hostnames. So a secret that a proxy
  adds to a request may not log a cloud session in: WP8.01's plan settles how the login reaches a session, or
  has the author run the one command.
