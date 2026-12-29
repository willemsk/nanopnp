# WP8.01 — The kit's trial

**Status: delivered, 5 December 2026.**
The trial built the hardest screen once, on the kit the author ruled (RUL-P8.2-10), and measured the seventeen marks
([the report](../../design/trial/report.md)): fifteen pass, K8 on the author's verdict
([the record](../../design/reviews/2026-12-05-trial.md)); C2 misses (the zoom's frame, plotly.js's redraw;
RUL-P8.2-12: WP8.02 and WB-57), and K4 misses on `mesh3d` alone, as the author ruled
([REV-8.01-2](../../project/review/REV-8.01-2.md), its fix with WP8.02). REV-284 and REV-287 are fixed, and Appendix
A's QR-16 row names the audit (RUL-P8.1-6). The measures stay under `.claude/scripts/gui/`, the T4 route ran for 0.03
compute units ([knowledge](../../../knowledge/07-software-stack/a-browser-on-a-colab-t4.md)), the versions measured
are in the design document's renderer table and [knowledge](../../../knowledge/07-software-stack/05-gui-and-packaging.md),
and [the plugin interface](../../design/trial/plugin-interface.md) is written as built. `spikes/wp8.01/` left the
tree at item 12; the last commit that holds it is `2da6e04d`. The page to try and the digest are published privately
(item 11's Outcome); the published page is a transformed copy, [REV-8.01-1](../../project/review/REV-8.01-1.md).
Live: WP8.02 draws the map another way on C2's miss and settles K4's route with it (RUL-P8.2-12); the verdict's change
note is [REV-273](../../project/review/REV-273.md)'s points 5 and 6, for the tree of results' design round; a frozen
page for the author is named within the host's limits (REV-8.01-1); the next `/np-plan amend 8` reads the report
first.

**Measured cost, at the review (`usage.py --label carry`, taken whole): 1 session, 13 sub-agents, 5.1 agent hours,
8 touches; claude-opus-5-5 0.71 M out and 96 M cached, claude-sonnet-5-5 0.00 M out. The estimate was 7 to 11
agent hours and 7 to 9 touches; the Colab run cost 0.03 compute units, against under one.** The review
([report](../../code_reviews/wp8.01.md)) fixed 22 of 23 findings and left K4 to the author (REV-8.01-2). The ship:
1 session, 6 sub-agents, 0.8 agent hours, 0 touches;
claude-opus-5-5 0.11 M out and 24 M cached, claude-sonnet-5-5 0.02 M out and 1 M cached.
Planned 5 December 2026, drafted by Fable 5.2 at high effort, finished by Opus 5.5 at high.
It inherits the Phase 8 plan's entry and marks, [the kit's report](../../design/spike/kit-report.md) and the
second spike's thin build, `spikes/kit-spike-2/thin/` at `c672c997` of `claude/kit-spike-1796411154`.

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers. The marks' numbers are that plan's: this one fixes how each is measured.

## In brief

**What changes.** Nothing a user runs. This package builds the hardest screen of the rebuilt workbench once, on
the foundation you chose, and measures it against the seventeen pass marks: a tree of results, a properties
pane and views that split and hold tabs, with a field map of about 110,000 triangles from a real solve of the
ClyA pore, a line along a cut, the molecule viewer, an outline whose points are dragged, a table and a 3D view,
each loaded as a plugin. You get a report of seventeen lines with pictures, a private page where you try the
screen, the measuring scripts and the written plugin interface. The screen is deleted after your verdict.

**Cost.** One carried session, 7 to 11 agent hours, where the phase plan said 5 to 10, and 7 to 9 times you act.
About 65 minutes of machine time for the solve, once, measured, and under one Colab compute unit a run.

**What could go wrong.** A mark misses: a second package measures that part's alternative before you choose.
The graphics-card run fails at the login, the drivers or the network: the software number decides alone, and
the report says why. No person with a screen reader tries the screen.

**Your call.** Approve the plan by merging it? *Recommendation:* yes; it changes nothing a user runs. Before the
graphics-card run, store the Google login file you chose as a secret. At the trial's pull request: does the kit
limit the design? *Recommendation:* judge on the pictures and the page you try.

## Execution brief

**Scope.** The Phase 8 plan's WP8.01 entry, items 2 to 6, in `spikes/wp8.01/`, `.claude/scripts/gui/` and
`docs/design/trial/`. It changes nothing under `src/`, `tests/`, `data/` or `examples/` (RUL-P8.1-2), and adds
no test and no requirement identifier (§8.2.13 N1).

**Dependencies.** Nothing unmerged: Phase 7's reads (WP7.03 to WP7.06, WP7.18) are on `main`.

**Pointers.** QR-16, QR-13, CON-07, CON-09, VER-78, ADR-004's NOTE on the front end rebuilt, RSK-20; REV-284,
REV-287, REV-258; RUL-P8.1-3 to RUL-P8.1-6, RUL-P8.2-9 to RUL-P8.2-14; [RUL-8.01-1 and RUL-8.01-2](../../../specification/history/wp8.01-the-kits-trial.md).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The fixture** | Example 07's 2WCD case, twice: `trial`, at `size_scale` 0.6 with its validated model unchanged, and `coarse`, the example's own. Both are solved once into `<git common dir>/wp8.01/fixture/`, never committed; if a gate stops `trial`'s solve, `physics.model: pnp` replaces its model, and the report says so | 109,694 triangles, measured; K5 needs two runs; every helper shares the git folder. Decided by the plan |
| **D2 The pins** | The second spike's releases, each npm's current on 5 December 2026 (*Grounding*); Mol* 5.13.1, the bytes today's shell ships; axe-core 4.14.1; `google-colab-cli` 0.8.1, by its wheel's sha256; the container's Playwright 1.63.0 and Chromium 158. Each npm tree passes `npm audit signatures` under npm 12.2.3 | §2.6's NOTE; the survey. Decided by the plan |
| **D3 The trial's environment** | A `.venv` of its own under `spikes/wp8.01/`, from `uv export --frozen`, the repository editable; the plugin wheels are installed there | `uv run` syncs the project's `.venv` and removes a wheel the lock lacks; K9 measures an install. Decided by the plan |
| **D4 The map's routes** | The map shows `potential`, one triangle a cell. Three routes draw it, each with surface, contours, outline and mesh: `mesh3d` seen from above, a `heatmap` raster of 250,000 cells, a filled `contour`. Each is measured on C1 and C2, which are read on the route that passes both with the lowest frame interval; K3, K7 and C3 run on it. None passing is a miss | plotly.js 4.3.1 has no 2D trace of triangles; the phase plan's prediction for C2. Decided by the plan |
| **D5 A value shown** | Every physical value the page shows is the server's, a float64 from `field_at`; the arrays a route draws may be float32 | QR-13; C3; K8. Decided by the plan |
| **D6 The protocols** | *Implementation details*' table. K7, C2 and P2 bind the median and the nearest-rank 95th percentile, as `redraw.cjs` does for WB-23; C1 binds each of five fresh pages; C3's 10⁻¹² is relative to the quantity's largest magnitude | RUL-P8.1-8: a protocol changes no number. Decided by the plan |
| **D7 The measures kept** | `kit.cjs`, `kit.sh`, `frames.cjs`, `exact.py`, `colab_t4.py` and `colab.sh` in `.claude/scripts/gui/`, with a `package.json` and its lock for axe-core alone. They read a page's `window.__trial` alone | RUL-P8.1-4: they measure WP8.02 and the rebuilt views. Decided by the plan |
| **D8 The Colab login** | The author signs in once, `gcloud auth application-default login --scopes=openid,https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/userinfo.email,https://www.googleapis.com/auth/colaboratory`, and stores the file's text as the sessions' secret `NANOPNP_COLAB_ADC`. `colab.sh` writes it to a file of mode 600 that `GOOGLE_APPLICATION_CREDENTIALS` names, runs a T4 session by `colab --auth adc` (`new`, `upload`, `exec`, `download`, `stop`; item 9's Outcome), and deletes it. Without the secret, or where the login is refused, the software mark gates alone (REV-258) | RUL-P8.1-5. Ruled by the author (RUL-8.01-1) |
| **D9 A page to try** | The static build is published as a private page by the Artifact route of `/np-gui publish`, beside the renders' digest, which alone records the verdict. A build the page cannot hold leaves the pictures alone, and the report says so | Ruled by the author (RUL-8.01-2) |
| **D10 The criteria's walk** | `np-reviewer`, a worker of the build, walks WCAG 2.2's 55 A and AA criteria over the view and the results: one line each, pass, fail or not applicable, with its evidence | RUL-P8.1-6: "walked by the review agent". Decided by the plan |
| **D11 After the verdict** | The entry's item 6 is the last work item, run at the ship after `/np-gui collect` records the verdict | The verdict is given on this pull request; WP7.01's item 10. Decided by the plan |
| **D12 Lanes** | Serial | Serial 435 min; lanes A (the map, `frames.cjs`) and B (the probes, their checks) 381 min: 54 min saved, an eighth, under RUL-p722-2's quarter. Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Verified on `ab7fc30`, in the sessions' container: 4 cores, 15 GB, Node 22.23.5, npm 10.9.9.

**D1**

- `examples/07-pdb-to-charged-run/2wcd.case.yaml`: `numerics.mesh.size_scale: 4.0` meshes to 6,059 triangles.
  At 0.6 the mesh has 109,694 triangles and 55,358 vertices, minimum SICN 0.694 and gamma 0.604; at 0.5,
  157,721; at 0.4, 233,789; at 1, 51,599 (`knowledge/04-clya-geometry-and-charge/02-model-geometry-and-conventions.md`).
  Stages 1 to 6 took 158 s cold; the mesh alone 22 s.
- `examples/06-pdb-to-mesh/prepare.py tests/data/structures/2wcd.pdb.gz <out>` writes the prepared structure
  the case reads beside itself as `2wcd-prepared.pdb`.
- `nanopnp run <case> --store <dir> --run-dir <dir> --threads 2` walks the case; a second walk of the same
  case reads every stage from the store.
- The draft's own solve of `trial`, in `<git common dir>/wp8.01/fixture/` (`trial.case.yaml`, `store/`,
  `solve.log`), ran rungs 1 to 10 of 19 in 17 minutes, the charge ramp's four 143 to 180 s each and the bias
  rungs about 117 s, until the session's machine restarted; the whole solve is not measured. Stages 1 to 9
  are in its store.
- `api/results.py:RunData.open(<run>).fields(write=True)` returns `post.fields.SolutionFields` and writes
  `fields.npz` from the store the record names. `whole` holds `phi_V`; `fluid` holds the species and the flow
  (`knowledge/06-numerics-fem/06-linear-solvers.md`, §6.1).
- `io/runs.py:RunRecord.artefacts` names `contour`, `mesh` and `structure` by schema and hash;
  `io/store.py:Store.get(schema, hash)` returns the artefact, and `plot/data.py:contour_polygon_m` its
  outline in m: 161 vertices, r 1.61 to 5.73 nm, z −1.79 to 12.37 nm.

**D2**

- npm's current releases equal the spike's: react and react-dom 19.3.1 (MIT), react-aria-components 1.23.0
  (Apache-2.0), `@lumino/widgets` 2.11.0, `@lumino/commands` 2.3.4, `@lumino/messaging` and
  `@lumino/virtualdom` 2.0.5 (BSD-3), plotly.js-dist-min 4.3.1 (MIT), `@kitware/vtk.js` 38.2.2 (BSD-3), vite
  8.4.1 (MIT), typescript 7.0.2 (Apache-2.0), `@types/react` 19.3.3, `@types/react-dom` 19.3.0, axe-core 4.14.1
  (MPL-2.0, unmodified, never shipped).
- `src/nanopnp/gui/web/assets/molstar/NOTICE.md`: `molstar.js` and `molstar.css` are molstar 5.13.1's
  `build/viewer/` files, byte for byte, npm's current release; `assets/bridge.js:init` starts the viewer with
  `molstar.Viewer.create`.
- `@lumino/widgets` 2.11.0's types hold `TabBar.Renderer.createTabARIA`, `renderCloseIcon` and `createTabKey`,
  `DockPanel.Renderer.createHandle` and `DockLayout.moveHandle`: the repairs of the spike's
  `thin/src/platform/dock-a11y.ts` stand.
- plotly.js-dist-min 4.3.1 registers `mesh3d` as its only trace of triangles, and `heatmap`, `contour` and
  `scattergl`. Its contour redraw throws when `Plotly.react` gets the same arrays; the spike's `plots.ts`
  passes a fresh outer array.
- `npm audit signatures` stops under npm 10.9.9 and passed under 12.2.3:
  `npx --yes npm@12.2.3 audit signatures`.
- `google-colab-cli` 0.8.1 (Apache-2.0; PyPI, released 5 December 2026; wheel sha256 `ea7cb8a6…d0b29e`):
  `colab_cli/auth.py:_get_adc_credentials` calls `google.auth.default`, which reads the file
  `GOOGLE_APPLICATION_CREDENTIALS` names. Its scopes include `cloud-platform`. `client.py` names
  `colab.research.google.com`, `colab.pa.googleapis.com` and `colaboratory.googleapis.com`; these,
  `oauth2.googleapis.com` and `dl.google.com` answer through the session's proxy today. It states no price:
  `colab usage` prints the account's rate.
- Google's guide, read again on 5 December: `apt-get install -y vulkan-tools libnvidia-gl-525`,
  `google-chrome-stable`, Node by `npm install -g n`, and the flags `--no-sandbox --headless=new
  --use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface`.
- Playwright 1.63.0 is global, found through `NODE_PATH`, and launches Chromium 158.0.8127.88; with
  `tests/tier1/test_gui_screens.py:BROWSER_ARGS` WebGL's unmasked renderer reads `ANGLE (Google, Vulkan 1.3.0
  (SwiftShader Device (Subzero) …), SwiftShader driver)`.

**D3**

- `uv export --frozen --extra gui --no-dev --no-hashes --no-emit-project` writes 220 pins, fastapi 0.165.0,
  opentelemetry-api 1.45.2 and uvicorn 0.55.0 among them; `uv venv`, `uv pip install -r` and
  `uv pip install --no-deps -e .` give an environment that imports `nanopnp.api.results`, in 3 s from uv's
  cache.
- The spike's `shared/server.py:plugins` finds a plugin by the entry-point group `kitspike.plugins`; its
  function returns `{name, version, path, manifest}`, and `path` is served at `/plugins/<name>/`.
- `.gitignore` ignores `dist/`, `wheels/`, `lib/`, `build/` and `*.log` at any depth, and not
  `node_modules/`: the spike's own `.gitignore` comes with it, and no source folder is named `lib`.
- `pyproject.toml`'s ruff covers `spikes/**/*.py`; mypy reads `src/` alone. A commit that touches `spikes/`
  is not prose (`.github/scripts/prose-only.sh`): the hook runs Tier 1, about 4 minutes.
- `mkdocs.yml:exclude_docs` lists `design/spike/`; `design/trial/` joins it, or the strict build warns of
  pages outside the navigation.

**D4 and D5**

- `post/fields.py:field_values(fields, quantity)` returns `(points_m, cells, values)` of the quantity's own
  domain. A cell has six nodes, its corners in columns 0 to 2. `potential` is the whole domain's.
- `field_grid(fields, quantity, cells=250_000)` returns `(r_nm, z_nm, values[iz, ir])`, NaN outside the
  domain; its default is 1,000,000 cells.
- `field_at(fields, quantity, r_nm, z_nm)` reads each point by its cell's basis. `field_split` keeps the last
  four splits by the arrays' identity: the server holds each run's `SolutionFields` for its life.
- `plot/data.py:fluid_outline_nm(fields)` returns the map's outline as rows `(r0, z0, r1, z1)` in nm.
- The spike's `shared/web/workbench-api.ts`, version 1: `data.{tree, map, cut, field3d}`,
  `views.{register, open, active}`, `commands.{register, execute, list}`, `state.{cut, setCut, theme,
  selection, on}` and `drawn(viewId)`; a view's handle is `{resize?, probe?, dispose}`.

**D6 and D7**

- The spike's `measure/run2.cjs` reads `window.__spike = {ready, state, execute}` (`SPIKE2.md`, *The
  contract*) and plays `keyboard.json`'s actions; it holds `audit` (axe-core by the tags `wcag2a`, `wcag2aa`,
  `wcag21a`, `wcag21aa`, `wcag22aa`), `dockAria`, `separatorKeys`, `regions`, `volume` and the two-tab check.
  `measure/spike2.sh` hashes `dist/` before and after two more wheels; `thin/failcheck/` holds the three bad
  plugins and `check.cjs`, but not the modules of `broken` and `future`: the spike's `.gitignore` drops every
  `static/`. The trial writes them again, a module that throws and one that says `api: 2`.
- `.claude/scripts/gui/redraw.cjs` holds `percentile` (nearest rank), `summary`, `gpuOf` and
  `NANOPNP_CHROMIUM`; `shoot.cjs:checkPage` runs in a page and returns `{contrast, nontext, targets,
  unmeasured}`. Neither exports a function.
- `docs/design/tokens.css` equals the spike's copy; `data-theme` and `data-density="compact"` on the root
  switch the theme and the density.
- The spike's thin build took its builder 31 minutes and 114 tool calls, with no commit hook
  (`RESULTS2.md`).

### Implementation details

**Layout.** `spikes/wp8.01/`: `host/` (the spike's `thin/src`, `index.html`, its build), `plugins/<name>/`
for `fields`, `table`, `volume`, `molecule` and `outline`, `failcheck/`, `server/server.py`, `shared/web/`,
`fixture/` (`trial.case.yaml`, `fixture.sh`), `env.sh`, `keyboard.json`, `.gitignore`. The entry-point group is
`nanopnp_trial.plugins`.

**Item 1.** `trial.case.yaml` is example 07's `2wcd.case.yaml` with `name: 2wcd-trial` and `size_scale: 0.6`.
`fixture.sh` prepares the structure, walks `trial` into `run/` and example 07's case into `coarse/`, both on
`store/` under `$(git rev-parse --path-format=absolute --git-common-dir)/wp8.01/fixture`, then calls
`RunData.open(...).fields(write=True)` on each and prints `trial`'s triangle count.

**Item 3.** `env.sh` builds `spikes/wp8.01/.venv` as *Grounding* D3 says. The server takes `--fixture`,
`--dist`, `--port` and `--freeze <dir>`, which writes every response the page asks for as files, for the
static build. Its routes: `/api/tree` (both runs, each quantity with `quantity_name` and `field_unit`);
`/api/mesh` (binary: vertices in nm, corner triangles, values); `/api/raster` (`field_grid`); `/api/outline`
(`fluid_outline_nm`); `/api/cut` (`field_at` at 400 values of r, at z); `/api/probe` (`field_at` at one point);
`/api/contour` (`contour_polygon_m`, nm); `/api/structure` (the prepared PDB); the spike's `/api/field3d`,
`/api/plugins`, `/api/events` and `/api/dev/*`, with `coarse` shown as running until `/api/dev/finish`.
`workbench-api.ts` stays version 1 and gains `data.{mesh, raster, outline, probe, contour, structure}`.
`window.__trial = {ready, state, execute}` is the spike's contract renamed; `state()` gains `route` and
`density`, and the host the command `app:toggle-density`.

**Items 4 and 5.** Each view's handle gives `probe()`: the map `{route, layers, triangles, range, probes}`;
the molecule `{builds, canvasCreated, contextLost, draws}`; the outline `{vertices, selected, pixels}`; the
volume the spike's. Commands, each with a key: `fields:pan-{left,right,up,down}`, `fields:zoom-{in,out}`,
`fields:probe` (a crosshair moved by the arrows, placed by Enter), `fields:route` (`{route}`),
`outline:select-{next,previous}`, `outline:move-{left,right,up,down}` (0.05 nm; ten times with Shift), and the
properties pane's fields *r (nm)* and *z (nm)* for the selected vertex.

**The protocols** (D6). Viewport 1440 × 900; `BROWSER_ARGS`. K7, C2 and P2 drop their first three samples as
warm-up.

| Mark | Script | Protocol | Passes when |
|---|---|---|---|
| K1 | `kit.cjs` | axe-core, the spike's five tags, in seven states: empty; map and cut in two groups; a probe and the table; molecule and outline with a vertex selected; volume; the palette open; a refused plugin listed. Both themes | No violation in any of 14 runs |
| K2 | `kit.cjs` | `shoot.cjs:checkPage` in the same states, both themes, both densities | Its three lists are empty in each of 28 |
| K3 | `kit.cjs` | `keyboard.json`, no pointer, one page: open the map; pan; zoom; place a probe; type the cut; open the cut; split right; move a tab; resize by a separator; open the outline, select and move a vertex; type its r; open the molecule; open and close the table; toggle the theme. After each: its check on `state()`, the focused element has a ring and is the topmost element at its centre. Then Tab and Shift+Tab, 200 presses | Every action in both themes; the six regions reached both ways |
| K4 | D10 | The walk | No line reads fail |
| K5 | `kit.cjs` | Two pages of one context: one selects and shows `trial`'s potential, the other `coarse`'s cation; both reload. Then requests counted for 10 s; then `/api/dev/finish` | Each keeps its own; no request; both trees turn solved |
| K6 | `kit.cjs` | Split right and down, a tab moved to the other group, a separator moved 64 px, a reload | Group boxes within 2 px of before |
| K7 | `frames.cjs` | 23 typed cuts on `trial`, from the committing key to the cut view's `drawn` and the next frame | Median and p95 ≤ 200 ms |
| K8 | review; item 11 | Built at `tokens.css`; patches counted; the diff read for a number computed in the page; the author's verdict | The mark's text |
| K9 | `kit.sh` | `dist/` hashed; `fields` alone, then the other four wheels installed into the trial's `.venv`; the server started with a `PATH` that holds no Node; each request's host logged | Hash equal; views and commands added; one origin; `table`'s bundle holds no framework, `fields`' its own React |
| K10 | `kit.sh` | The three `failcheck` plugins installed beside the five | Each refused and named; a map still opens; no page error |
| K11 | `kit.cjs` | `dockAria` and `separatorKeys`, two groups | The mark's text, each count whole |
| C1 | `frames.cjs` | Five fresh pages a route: from `fields:open-map` to the first `drawn` with four layers and the next frame | Each ≤ 5 s on the route chosen |
| C2 | `frames.cjs` | A drag of 240 px in 60 moves and 40 zoom steps, one a frame; each must change the range; the interval between frames | Median and p95 ≤ 100 ms; ≤ 33 ms on the T4 where the renderer string holds `NVIDIA` and no `SwiftShader` |
| C3 | `kit.cjs`, `exact.py` | 20 probes placed by command at points of `numpy.random.default_rng(801)` in r 0 to 10, z −10 to 15 nm; `exact.py` reads the same points by `field_at` in its own process | Each difference at most 10⁻¹² of the largest nodal magnitude of `potential` |
| P1 | `kit.cjs` | The molecule drawn, split right, moved to the next group, hidden, shown | `mounts` 1, `builds` 1, one canvas, context kept, `draws` risen |
| P2 | `frames.cjs` | A vertex pressed and moved 30 steps of 4 px, one a frame: the time until `pixels` is within 1 px of the pointer. K3 holds its keys and typed values | Median and p95 ≤ 100 ms |
| P3 | `kit.cjs` | The spike's `volume`, with the map and the molecule open; the page's WebGL contexts counted | Built once, one canvas, context kept; the count reported |

Each script prints one JSON object with `--json`: the numbers, Chromium's version, the renderer string and the
viewport. `kit.sh <trial dir> <port>` runs all of them and writes `docs/design/trial/results/<machine>.json`.

**Item 9.** `colab_t4.py` runs on the T4: the guide's packages, `npm install playwright@1.63.0 axe-core@4.14.1`,
the uploaded static build served by `python3 -m http.server`, then `frames.cjs --json` for C1, C2 and P2 with
`NANOPNP_CHROMIUM=google-chrome-stable` and the guide's flags. Its caller, `colab.sh`, installs the tool by
`uv tool install google-colab-cli==0.8.1`, checks the wheel's sha256, and prints `colab usage` before and
after.

### Work items

- [x] 1. The fixture: `spikes/wp8.01/fixture/trial.case.yaml` and `fixture.sh` (D1); done when `fixture.sh`
  prints at least 100,000 triangles and both runs hold `fields.npz`. A solve the store lacks is a `RUN` of
  `fixture.sh`. **Executor:** main

  > **Outcome — both runs solved, no gate stopped `trial`.** `fixture.sh` at 4 threads, one run, exit 0:
  > `trial` meshes to 109,694 triangles and 220,409 nodes and solves its 19 rungs in 3,856 s (64 min), the
  > charge ramp's four rungs 132 to 153 s each, the bias rungs 80 to 86 s, flow 268 s, the last five 378 to
  > 486 s; its validated model stands. `coarse`, 6,059 triangles and 12,304 nodes, solves in 103 s with the
  > cell Péclet diagnostic's warning (Pe_K 1.86 for Cl⁻, 49 of 59,458 fluid samples; NUM-12). The two
  > currents at +50 mV, 4.79853 × 10⁻¹¹ A and 4.79915 × 10⁻¹¹ A, differ by 1.3 × 10⁻⁴ relative. Both
  > `fields.npz` are under `<git common dir>/wp8.01/fixture/`; the walk took 66 min.
- [x] 2. The spike's thin build, three plugins, `failcheck/`, server and shared files, copied from `c672c997`
  into the layout and renamed (D2); done when the host and the wheels build and each tree's signatures verify.
  **Executor:** main

  > **Outcome — copied, renamed, built and verified.** The packages are `nanopnp-trial-*`, the group
  > `nanopnp_trial.plugins`; `shared/web/` is the one source, copied over each tree's `src/shared/` by
  > `host/scripts/shared.mjs` before a build. The host bundle is 694 kB (204 kB gzip); the wheels: `fields`
  > 1.48 MB, `volume` 233 kB, `table` 2.9 kB. `npx npm@12.2.3 audit signatures` verifies host 51, fields 26,
  > table 19 and volume 79 packages, where the spike's notes counted 51, 24, 17 and 77.
- [x] 3. The seam: `env.sh`, `server/server.py` over the fixture, `shared/web/api.ts`, `workbench-api.ts`,
  `window.__trial` and the static build (D3, D5); done when the server answers each route and the host loads
  the plugins from the trial's `.venv`. **Executor:** main

  > **Outcome — every route answers; the page loads three plugins from the `.venv` and draws `trial`.**
  > `env.sh` builds the `.venv` in 2 s from uv's cache. A binary route packs a JSON head and its arrays, so
  > that `--freeze` keeps one file a response; `/api/field3d` turns the solved field about the axis in
  > place of the spike's analytic one; `/api/tree` gains the views' window, r 0 to 10 and z −10 to 15 nm.
  > `/api/mesh` of `trial`: 55,358 vertices, 109,694 triangles, 1.98 MB, 33 ms. `/api/probe` at (1.3, 2.1) nm
  > returns −0.0022840377307879267 V, `field_at`'s own float64. `field_grid` of `trial`'s potential at
  > 250,000 cells over the window took 32 to 53 s cold (`coarse` 0.3 s) and the volume's 64³ grid 17.5 s,
  > `field_at` locating each point in the pore's small cells: the server holds both and computes each run's
  > potential in a thread at start, 58 s. A fresh page is ready and the map drawn in 1.8 s, served or
  > static; the static build, three frozen answers and three plugins, is 7.2 MB.
- [x] 4. `plugins/fields`: the three routes, their layers, the pan, zoom and probe commands, the cut's line;
  `plugins/table` on the real cut (D4, D5); done when each route draws `trial` and a probe shows the server's
  value. **Executor:** main

  > **Outcome — each route draws `trial`'s potential with its four layers; a probe shows the server's value.**
  > From `fields:route` to the next `drawn`, in the container's SwiftShader: `heatmap` 1.4 s, `contour` 1.2 to
  > 1.5 s, `mesh3d` 2.9 to 3.3 s. A probe at (1.3, 2.1) nm, by command, shows −0.0022840377307879267 V, the
  > server's float64. The commands carry no global chord: Lumino binds on `body`, where an arrow or Shift with
  > an arrow would take the keys of the cut's field; in the focused map the arrows pan, + and − zoom, P shows
  > the crosshair and Enter places a probe, and the labels name those keys. The 2D routes keep one nm as long
  > on both axes by shrinking the plot area, so the range is the one asked for.
- [x] 5. `plugins/molecule`, with today's Mol* files, and `plugins/outline`, the editor in Plotly; done when
  both open, move between groups and answer `probe()`. **Executor:** main

  > **Outcome — both open, move between groups and answer `probe()`; the interface gains a properties seam.**
  > `molecule` copies `molstar.js` and `molstar.css` beside its 15 kB module after its build, each checked
  > against `NOTICE.md`'s sha256, and loads the script once; its wheel is 1.53 MB, `outline`'s 1.41 MB, and
  > `npx npm@12.2.3 audit signatures` verifies both trees. In the container's SwiftShader the molecule draws
  > the prepared 2WCD in 3.5 to 5.3 s from `molecule:open`. With the map, split right, the outline and the
  > molecule each moved to the next group: `mounts` 1 each, `builds` 1, one canvas, context kept, `draws` 15
  > to 38, no page error. The outline holds 161 vertices; a vertex dragged by the pointer is drawn at the
  > pointer's pixel, and its r typed in the pane moves it. The pane's *r (nm)* and *z (nm)* need what version
  > 1 lacked: `workbench-api.ts` gains `ViewHandle.properties()`, numbers the host's own field shows and
  > sets, and `views.changed(viewId)`, both optional, so the version stays 1. The keys in the focused editor:
  > `]` and `[` select, the arrows move, Shift ten times. Vite takes `new URL(…, import.meta.url)` for an
  > asset of the build and inlines it: a plugin names its base by `import.meta.url` held in a variable.
- [x] 6. Compaction checkpoint. **Executor:** main
- [x] 7. The measures (D6, D7): `.claude/scripts/gui/package.json`, `kit.cjs`, `kit.sh`, `frames.cjs` and
  `exact.py`, `shoot.cjs` and `redraw.cjs` exporting what they share, and `spikes/wp8.01/keyboard.json`; done
  when `kit.sh` runs to its end and writes the results file. **Executor:** main

  > **Outcome — the measures run; `NANOPNP_KIT_SMOKE=1` checks the harness in 7 minutes.** `kit.sh` with the
  > smoke flag ran to its end and wrote its file; its failcheck phase found the server stopping at a plugin
  > with no folder, now listed and served nothing, and that phase then passed alone: three refused and
  > named, no page error. C2 times a step from its input event to the first frame whose shown range
  > differs, the frame interval at one step a frame; the mesh3d range carries the scene's live camera and
  > aspect, which a drag and a wheel move before the layout does. `fields:open-map` takes `route` for C1.
  > `NANOPNP_KIT_OUT` sends the file elsewhere. The marks each script ran on its own, before item 8:
  > K3 15 of 17 in each theme, `select-vertex` and `set-r` failing (Tab from the outline's tab reaches the
  > separator); K1 6 of 12 runs with a violation, K2 24 of 24 with a small target; K5, K6, K10, K11, P1, P3
  > and P2 (45 ms median) pass; K7 2.0 s median on `heatmap`; C2 about 540 ms a drag step on the 2D routes,
  > 323 ms median on `mesh3d`.
- [x] 8. The measured run in the container: a fault of the trial's own code fixed and measured again, a
  library's gap closed as RUL-P8.2-9 says, a miss left as measured; done when `docs/design/trial/results/container.json` holds the marks' numbers. **Executor:** main

  > **Outcome — the first run, at `6942f53`, and its faults fixed.** `kit.sh` ran whole in 15 minutes, exit
  > 0, SwiftShader at 1440 × 900. K5, K6, K9, K10, K11, C1, C3, P1, P2 and P3 passed: C1 1.9 to 2.4 s on
  > `heatmap`, 1.9 to 2.2 s on `contour`, 2.7 to 4.2 s on `mesh3d`; C3's largest difference 0; P2 45 ms
  > median, 61 ms p95; P3 30 frames a second, four WebGL contexts. Missed: K1 in 6 of 14 runs, K2 in 28 of
  > 28, K3 14 of 17 in each theme, K7 1,920 ms median and 2,210 ms p95, C2 on no route (`heatmap` 636 and
  > 1,068 ms, `contour` 600 and 1,179 ms, `mesh3d` 327 and 761 ms). Each fault was the trial's own but
  > Mol*'s two, one of the measure's and Plotly's threshold below; each fix was checked by its mark alone:
  > - K3, 17 of 17 in each theme: Tab on a focused tab enters its panel, the dock's fourth repair in
  >   `dock-a11y.ts`, where Lumino's document order led to another group's separator; `keyboard.json`
  >   reaches the properties by Shift+F6, the pane before the workspace.
  > - K1, 0 of 12 failing: a layer's label is 24 px tall with its box 4 px clear; a palette item is named
  >   by all the text it shows, its parts spaced; the list scrolls in a region that takes focus.
  > - K2, 0 of 24 failing: the tree's chevrons 24 px; the current tab marked by an `--accent` top edge.
  >   The measure took React Aria's Dismiss button, inside a visually hidden box, for a 16 × 6 px
  >   target: `shoot.cjs` now skips a control in such a box, as its rule for a hidden one says.
  > - Mol* 5.13.1's two gaps (RUL-P8.2-9), closed by a rule of the plugin's own sheet, no file of Mol*
  >   changed, counted for the report: its empty viewport's link to molstar.org has no name and
  >   `Viewer.create` no option to drop it, so the view shows no logo; its task bar's cancel button,
  >   told apart by a fill 1.05:1, gets an edge 3.3:1.
  > - K7, 95 ms median and 127 ms p95: the map's cut line was a layout shape, whose relayout took about
  >   130 ms before the cut's request went out.
  > - C2 on `heatmap`, 28 ms median and 46 ms p95 (drag 27 and 31, wheel 45 and 46): the mesh's 165,000
  >   edges in `scattergl` were drawn again at each step, about 540 ms, and the `contour` trace of the
  >   contours traced 250,000 cells again at each relayout. Both, and the cut's line, are now drawn by
  >   the plugin on a canvas over the plot area, a bitmap moved at each step and drawn crisp once the
  >   gesture rests; the outline is an SVG line. C1 on `heatmap` fell to 0.66 s. One step of 100 still
  >   leaves the range unchanged: the drag's first 4 px move, under plotly.js 4.3.1's 8 px threshold
  >   between a click and a pan (`MINDRAG`), which no option sets. By the protocol that is a miss, left
  >   as measured for the author.

  > **Outcome — the second run, at `804dba0`: every mark measured but C2 passes; no route chosen.** `kit.sh`
  > whole, exit 0, SwiftShader at 1440 × 900, Chromium 158.0.8127.88; [the results](../../design/trial/results/container.json).
  > K1 0 of 14 runs failing; K2 0 of 28; K3 17 of 17 in each theme; K5, K6 (0 px), K9, K10, K11, C3 (largest
  > difference 0) and P1 pass; K7 on `heatmap` 100 ms median, 126.6 ms p95, 0 lost; P2 58.7 and 64.9 ms; P3
  > 25.7 frames a second, two WebGL contexts made; C1 0.66 to 1.04 s on `heatmap`, 0.72 to 0.96 s on
  > `contour`, 2.9 to 4.1 s on `mesh3d`. C2 misses on each route, `heatmap` 27.4 ms median and 172.3 ms
  > p95, one step unchanged (the drag's first, `MINDRAG`); `contour` 27.5 and 288.4 ms, one unchanged;
  > `mesh3d` 333.1 and 861.9 ms, none unchanged. The drags pass on the 2D routes, `heatmap` 26.5 and 30 ms,
  > `contour` 26.5 and 43.9 ms. The wheel does not: on `heatmap` 18 of its 37 timed steps take 44 ms and
  > 19 take 121 to 213 ms (median 121.4, p95 190.7), on `contour` 13 take 42 to 53 ms and 24 take 198 to
  > 328 ms. Measured alone before the run, its steps all took about 45 ms. The slow steps are plotly.js
  > 4.3.1's own redraw, which a wheel step starts 50 ms after it (`REDRAWDELAY`, a constant no option
  > sets). Where the next step comes after those 50 ms, the trace's redraw runs inside it. That is
  > Plotly's, not a fault of the trial's own: it stays as measured, and item 11's report puts it to the
  > author with the drag's threshold.
- [x] 9. The Colab run (D8): `colab_t4.py` and `colab.sh`; done when `results/t4.json` holds the renderer
  string and C2's frames, or the report says at which step the route failed. **Executor:** main

  > **Outcome — the T4 run: the card draws; C1 and P2 pass, C2 misses on each route; no route chosen.**
  > `colab.sh spikes/wp8.01/host/static`, exit 0, at `84cdc81`, failing at no step: a Tesla T4, driver
  > 580.82.07, 15,360 MiB; `libnvidia-gl-580` 580.196.11-1ubuntu1; Google Chrome 158.0.8127.107 with the
  > guide's flags; Node v22.23.4; 1440 × 900. The renderer, `ANGLE (NVIDIA, Vulkan 1.4.312 (NVIDIA Tesla T4
  > (0x00001EB8)), NVIDIA)`, is the card's, so C2's line is 33 ms; [the results](../../design/trial/results/t4.json).
  > `colab usage` read 600.00 units before and 599.97 after: 0.03 units, no assignment left. On the VM, the
  > driver's packages took 45 s, Chrome 21 s, `frames.cjs` 177 s.
  > - C1 passes on each route: `heatmap` 0.67 to 1.15 s, `contour` 0.85 to 1.46 s, `mesh3d` 2.56 to 4.71 s.
  > - C2 misses on each route, at 33 ms and at 100 ms alike: `heatmap` 28.9 ms median and 266 ms p95, one step
  >   unchanged (the drag's first, `MINDRAG`); `contour` 66.6 and 441.3 ms, one unchanged; `mesh3d` 31.8 and
  >   115.6 ms, none unchanged. The drag meets the T4's line on `heatmap` alone, 28.2 and 29.5 ms, 55 of its 56
  >   timed steps within 33 ms; `contour`'s drag 57 and 77.4 ms; `mesh3d`'s 24.1 and 121.1 ms, 6 of 57 steps
  >   over 100 ms. The wheel meets it on no route: `heatmap` 46.9 and 293.4 ms, its first 24 timed steps 45 to
  >   55 ms and its last 13 at 224 to 308 ms, Plotly's `REDRAWDELAY` redraw as in item 8's second run;
  >   `contour` 299.3 and 455.9 ms, each step over 260 ms; `mesh3d` 65 and 80.7 ms, within 100 ms, not 33.
  > - P2 on `heatmap` passes: 75 ms median, 89.1 ms p95, no step missed.
  > - Where the route left *Grounding* and D8, for the tool as it is: `colab run` takes one script and uploads
  >   no file, so `colab.sh` runs a session's commands, `colab --auth adc new --gpu T4`, `upload` of the build
  >   in 3 MB parts, `exec -f colab_t4.py --timeout 900`, `download t4.json`, and `stop` on any exit; `exec`
  >   gets no `--env`, whose prelude would precede `from __future__`, and the archive's `args.json` carries
  >   the arguments. The VM's driver is 580, not the guide's 525: `colab_t4.py` installs `libnvidia-gl-<major>`
  >   of the driver `nvidia-smi` reports, `-server` where that fails, and records `vulkaninfo --summary`
  >   without gating on it (here exit 0, the T4 a discrete GPU). `colab.sh` writes the secret's first JSON
  >   object alone, so a trailing character is dropped; it installs the tool into `<git common dir>/colab/`,
  >   the wheel checked by its full sha256 `ea7cb8a6a2ec33ac02394dc7be8acd11ca1f31444e1fa529813e8298a1d0b29e`.
  >   `NANOPNP_CHROMIUM` is the path `shutil.which` gives; Node 22 comes by `n` only where the VM's is older.
- [x] 10. The criteria's walk (D10), `docs/design/trial/criteria.md`; done when it holds 55 lines.
  **Executor:** `np-reviewer`, a worker

  > **Outcome — 55 lines: 28 pass, 10 fail, 17 not applicable; K4 misses.** [The walk](../../design/trial/criteria.md)
  > reads `container.json`'s marks and its own Playwright walk of the static build (1.63.0, Chromium 158 on
  > SwiftShader, 1440 × 900, stand-ins for `/api/cut` and `/api/probe`); the static build has no structure or 3D
  > field, so the molecule's and the volume's rows rest on the code and on K1's live run. No person with a screen
  > reader tried the view. The ten that fail, by where the fix lies:
  > - The trial's frame: 1.4.4 Resize Text and 1.4.10 Reflow, three fixed columns of 584 px and
  >   `body { overflow: hidden }`, leaving 136 px of workspace at 200 % and no scroll at 320 px; 1.4.12 Text
  >   Spacing, the results tree's labels cut with no tooltip.
  > - The trial's plugins and frame: 2.1.1 Keyboard, the molecule's camera and the volume's rotation with no
  >   key path; 2.5.7 Dragging Movements, those two and the separator's resize, which keys move, with no
  >   single-pointer path; 4.1.2 Name, Role, Value, the volume's focusable box of role `img`.
  > - The libraries: 1.4.5 Images of Text, Plotly's gl3d tick numbers in the canvas on `mesh3d` alone; 1.4.13
  >   Content on Hover or Focus, Plotly's cut hover label kept after Escape; 2.4.7 Focus Visible, Mol* 5.13.1's
  >   viewport buttons with no focus indicator; 2.5.2 Pointer Cancellation, Lumino 2.11.0 making a tab current
  >   on `pointerdown`.
- [x] 10b. K4's fails fixed, as the author chose ("Fix all the rule allows"): the frame's three (1.4.4, 1.4.10,
  1.4.12), the plugins' three (2.1.1, 2.5.7, 4.1.2), and through the project's own code Mol*'s ring (2.4.7),
  Plotly's hover (1.4.13) and Lumino's press (2.5.2); 1.4.5, on `mesh3d` alone, stays as measured. Done when
  `np-reviewer` walks the changed rows of `docs/design/trial/criteria.md` again and they read pass.
  **Executor:** main, the walk `np-reviewer`

  > **Outcome — the nine built, no file of a library changed; the walk waits.** In `spikes/wp8.01/`:
  > - The frame (1.4.4, 1.4.10, 1.4.12): the tree and properties columns narrow with the window, 248 and 260 px
  >   at 1440; under 960 px wide the frame stacks its six regions, the workspace 480 px tall or 85 % of the
  >   window, and the page scrolls down: at 720 × 450 and at 320 × 256 the document is as wide as the window.
  >   The tree's labels wrap. A map's head wraps its layers in a narrow group.
  > - The plugins (2.1.1, 2.5.7, 4.1.2): the molecule's viewport and the volume's box are named
  >   `application`s with their keys described, arrows turning, Shift with an arrow panning the molecule, +
  >   and − zooming; each move is a `view` command the properties pane offers as a button
  >   (`molecule:turn-*`, `pan-*`, `zoom-*`; `volume:turn-*`, `zoom-*`), Mol*'s camera moved by its snapshot
  >   and vtk.js's by `azimuth` and `elevation`. `workspace:grow` and `workspace:shrink` move the separators
  >   on the active view's edges 64 px, from the palette.
  > - The libraries: Mol*'s buttons get a 2 px ring in the plugin's sheet, `#5b3fd6`, 6.0:1 on Mol*'s
  >   `#f3f2ee` in either theme (2.4.7); the cut draws no Plotly hover label, and the point under the
  >   pointer, the server's value, is shown in a line above the plot that covers nothing (1.4.13);
  >   `dock-a11y.ts`'s fifth repair, a tab bar that holds a press's change of tab until the release over
  >   the pressed tab, and drops it on a release elsewhere or Escape (2.5.2).
  > - Checked on the served build in the container's SwiftShader, 1440 × 900: K1 0 of 12 runs failing, K2 0
  >   of 24, K3 17 of 17 in each theme, K11, P1 and P3 met, no page error. A press on a tab released
  >   off it leaves `aria-selected` false; a press and release on it, true. The cut's hover shows no
  >   `.hovertext`.
  >
  > **The walk again, at `9f94173`: 28 pass, 10 fail, 17 not applicable.** 1.4.4 and 2.5.2 passed; 1.4.5 stays.
  > The other nine fails fixed a second time:
  > - 2.4.3: the fourth repair of `dock-a11y.ts` sent Tab from a tab into its panel, and Lumino puts a later
  >   group's panel before its tab bar, so Tab looped in the right-hand group. Tab and Shift+Tab now follow the
  >   layout's tree, each group's tab then its panel, the separator between two groups, and leave the dock for
  >   the regions beside it; a stop that refuses the focus, as Mol*'s `visibility: hidden` buttons do, is passed.
  > - 1.4.11 and 2.4.7: the rings of the 3D views and of Mol*'s buttons are two bands, white and `#0d0f13`, 19:1
  >   apart (WCAG technique C40); on the `#7d7d7d` Mol*'s buttons show over the canvas each band holds 4.1:1 or
  >   more, and K2 reads the dark outline at 16:1 on Mol*'s `#eeece7`. The molecule's viewport draws its ring
  >   above `.msp-plugin`.
  > - 1.4.13: Mol*'s highlight toast hidden; its label shown in a line above the viewport.
  > - 1.4.10 and 1.4.12: the volume's head wraps; at 320 × 256 it shows both lines, the document 320 px wide.
  > - 2.1.1 and 2.5.7: the volume pans by Shift with an arrow and rolls by Q and E, vtk.js's Shift- and Ctrl-drag,
  >   each a `view` command (`volume:pan-*`, `volume:roll-*`).
  > - 4.1.2: "Open 3D volume" only for a quantity the run lists; a volume named from its mount; a field the
  >   server refuses shows the reason in an alert and takes the box out of the focus order.
  >
  > **The walk a third time, at `98df19d`: 37 pass, 1 fail (1.4.5, on `mesh3d` alone, left as the author chose),
  > 17 not applicable; K4 misses by its text (REV-8.01-2).**
- [x] 11. `docs/design/trial/report.md` and `plugin-interface.md`, `design/trial/` in `mkdocs.yml`'s
  `exclude_docs`, the renders of K1's states, and D9's page; done when the report holds seventeen lines, each
  with its number, machine and renderer, and `uv run just docs` passes. **Executor:** main

  > **Outcome — [the report](../../design/trial/report.md): fourteen marks pass, C2 misses, K4 misses by its text on `mesh3d` (REV-8.01-2), K8 waits for the verdict.** Its K1 to K3 are `f50b49d`'s, the rest `container.json`'s and `t4.json`'s.
  > `kit.cjs --shots <dir>` writes a PNG and an `index.json` row per state of K1 in each theme, the molecule's
  > after its structure loads; [the renders](../../design/trial/renders/), 14 shots of the build of `f50b49d`,
  > took 29 s with the server warm, K1 0 of 14 runs failing. The digest's eight picks cover them. The plugin
  > interface notes item 10b's view commands. `uv run just docs` passes.
  >
  > **The page and the digest published:** <https://claude.ai/artifact/Skdt2KF71C2oUAMCaAFiAG>, one private page
  > with the `verdicts` collection; the digest at its root, the page to try under `static/`. The page is a
  > transformed copy of the static build, which stays as built: each frozen answer is renamed to its decoded query
  > with every character outside `[A-Za-z0-9._-]` made `_`, the JSON ones ending `.json` and the mesh and raster
  > written as base64 text ending `.b64.txt`, and the fetch maps each path the same way, because the host refuses
  > `%` in a path and serves only listed extensions ([REV-8.01-1](../../project/review/REV-8.01-1.md)). Served in
  > the container before the publish, the copy drew the potential's raster route with its mesh, contours and
  > outline as the shots do, every frozen file answered and no page error; no browser here opened the published
  > page.
- [x] 12. At the ship, after the verdict (D11): `spikes/wp8.01/` removed, its last commit named in the report;
  K8's line; REV-284 and REV-287 `fixed`, or ruled on a miss; the versions measured in the design document's
  renderer table and `knowledge/07-software-stack/05-gui-and-packaging.md`; Appendix A's QR-16 row naming the
  audit; done when the code and review say so. **Executor:** main

  > **Outcome — the verdict collected, K8 passes, K4 ruled a miss, the spike removed.** The author's verdicts on the
  > digest, round 1 ([the record](../../design/reviews/2026-12-05-trial.md)): eight picks for 14 shots, seven `keep`
  > and one `change`, the map and the cut in light, whose note asks whether a view's settings belong in the
  > properties pane, which belong with the plot, and for icons of each node's type in the tree. The trial is thrown
  > away, so the note is not built: it is [REV-273](../../project/review/REV-273.md)'s points 5 and 6, with an answer
  > proposed, for the tree of results' design round. No verdict names a limit of the kit, and K8's line reads pass on
  > it. The author ruled "K4 misses": [REV-8.01-2](../../project/review/REV-8.01-2.md) is deferred to WP8.02, where the
  > map is drawn another way on C2's miss and the author chooses between that renderer and dropping `mesh3d`.
  > - REV-284 and REV-287 are `fixed`, each with what the trial found; Appendix A's QR-16 row names the audit and its
  >   result; the holds of RUL-P8.1-4, RUL-P8.1-6 and RUL-P8.2-11 name what stays.
  > - The versions measured, with their licences from the trial's locks, are in the design document's renderer table
  >   and a section of `05-gui-and-packaging.md`, with plotly.js's, Lumino's and Mol*'s gaps that no option closes.
  > - `spikes/wp8.01/` left the tree in its own commit; the report names its parent, `2da6e04d`, as the last commit
  >   that holds it, with the fixture's case and K3's `keyboard.json`. `kit.cjs` now takes K3's keys from `--keys`
  >   alone, which `kit.sh` passes from the trial's folder. `uv run just docs` passes.

### Verification

No test is in scope (§8.2.13 N1): each item is done when the code and review say so. The kept scripts measure
the seventeen marks by the *protocols* table, `.claude/scripts/gui/kit.sh spikes/wp8.01 8822`, and the land's
push gate passes unchanged.

### Out of scope

- The alternative on a miss: WP8.02. Every rebuild package and the interface's status at v0.9: the later
  `/np-plan amend 8`.
- The 200 ms line on a graphics card for today's screens: the performance package, by D8's route (REV-258).
- A person's pass with a screen reader: a later package may ask one (RUL-P8.2-14). REV-273's four points: the author, at the
  tree's design round.

### Open questions

None. K8's second half was the author's verdict at the ship (D11; item 12's Outcome), and K4 the author's ruling
(REV-8.01-2).
