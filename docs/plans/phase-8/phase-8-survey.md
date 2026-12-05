# Phase 8: what the plan's round found, for WP8.01's plan

**Status: a hand-over, written on 4 December 2026 at `/np-plan phase 8` and brought to the kit the author ruled at `/np-plan amend 8` on 5 December (RUL-P8.2-10); it decides nothing.** `/np-plan wp 8.01`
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

The trial's kit is the project's own thin platform (RUL-P8.2-10), and its build starts from
`spikes/kit-spike-2/thin/` on the branch `claude/kit-spike-1796411154`, at `c672c997` (RUL-P8.2-11).
[The kit's report](../../design/spike/kit-report.md) holds what the two spikes found; `SPIKE2.md` and `RESULTS2.md`
beside that build hold its plan, its interface (`shared/web/workbench-api.ts`) and its numbers. For the trial:

- **The spike's script already measures K9, K10, K11 and P3**: `measure/run2.cjs`, `size2.cjs` and `spike2.sh`,
  with the failed-plugin cases in `thin/failcheck/`. K1 to K7 start from it and from `redraw.cjs`.
- **Lumino's three dock gaps close through its own renderers**, in 73 lines there: `TabBar.Renderer.createTabARIA`
  for `aria-controls`, `renderCloseIcon` hidden with Delete on a tab, `DockPanel.Renderer.createHandle` for the
  separators, and `DockLayout.moveHandle` for the arrow keys. Check each at the release the plan pins.
- **The spike's versions**: React 19.3.1, React Aria Components 1.23.0, Lumino's widgets 2.11.0 and commands
  2.3.4, plotly.js 4.3.1, vtk.js 38.2.2, Vite 8.4.1 and TypeScript 7.0.2, from npm. The plan pins the releases current on its day and vets each (`npm audit signatures` stopped on one build-time
  package's missing registry key under npm 10.9.9 and passed under 12.2.3).
- **Plotly 4.3.1 throws on a heatmap with a contour trace** ("reading 'z'") when `Plotly.react` gets the same
  arrays again and only a shape of the layout changed; a fresh outer array avoids it. The plan's line that
  plotly.js has no 2D trace for a filled triangle mesh was read from version 3's documentation: check it at the
  release pinned.
- **The server's pins matter**: a fresh `fastapi 0.165.1` with `opentelemetry-api 1.46.0` fails every request;
  the repository's lock (`fastapi 0.165.0`, `opentelemetry-api 1.45.2`) works. The trial's server runs in the
  repository's own environment.
- **A browser caps WebGL contexts at 16** a page: a dock of many Mol* and vtk.js views needs a count, for P1 and
  P3.
- **Not built by either spike**: Mol* as a plugin, a dragged vertex, a map of 100,000 triangles, FlexLayout
  (WP8.02's dock on a miss; Dockview's keyboard docking needs its commercial package, so it is no fallback).
- **Fell away with NiceGUI**: its storage per tab, its bundled plotly.js 4.2.0 and the traps of AF4's spike.
  K5's state per tab was `sessionStorage` in the spike.

## WP8.01's entry, in full

The plan's entry for WP8.01 was cut to its word cap at the amendment of 5 December 2026. What the cut removed
that still holds is here, and binds WP8.01's plan as the entry does; the text as it stood is in
[the record](phase-8-record.md).

- **The protocol that the package's plan fixes**, for each mark: the script, the states, the counts and the list
  of keyboard actions (K3). It changes no number.
- **The fixture.** Example 07's 2WCD has about 52,000 triangles at its default mesh, so the run of at least
  100,000 is solved for the trial; which model, and its machine time, are registered in the package's plan.
- **The Colab tool** is vetted with its price in compute units.
- **The view's drawing routes**, each measured: a 3D mesh seen from above, a raster, contours.
- **The probes.** P1: Mol* moved between two groups of the dock. P2: a vertex of the outline dragged, stepped by
  the arrow keys and typed. P3: a vtk.js view of a made-up 3D field moved, hidden and shown.
- **The measures kept**: the audit, the keyboard run, the frames, the response, the two browser tabs, the plugin
  and dock checks of the second spike, and the same run on a Colab T4, which records the renderer string.
- **The report** also says what the build taught.
- **After the ruling**, the design document's renderer row and the knowledge base's note on the workbench's stack
  take the versions measured.
- **Phase 7's work the trial reads is on `main`**: the fields read by a cell's own basis (WP7.04), `RunData`
  (WP7.03 to WP7.06) and a model's field names (WP7.18).
- **K7's and C1's times are measured in the sessions' container**, as the marks' preamble says of every mark.
- **Two conventions still bind the trial**: a screen is ready when its viewer has built and drawn once, and Mol*
  alone takes about 800 ms a repaint in software, so no mark may depend on a graphics card.
- **The performance package**, provisional, measures the 200 ms line on a graphics card by the trial's Colab
  route if that route works (REV-258). **The polish pass** closes the keyboard gaps and the wording.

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
