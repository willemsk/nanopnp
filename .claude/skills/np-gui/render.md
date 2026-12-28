# Render screens headless

Command: `/np-gui render <mockups | workbench>` writes PNG screenshots and an `index.json` manifest into `<r>`, then inspects and reports the results.

## Targets

### `mockups`

Render every page matching `docs/design/{concepts,style,choices,mockups}/**/*.html`:

- Write `<r>/manifest.json` with four entries per page covering viewports `[1440, 900]` and `[1280, 800]` in both `light` and `dark` schemes.
- For each entry, set `wait_ms: 300`, `expand: "[data-screen]"`, `id` to `<path>-<w>-<scheme>` (where `<path>` is the path under `docs/design/` without `.html` and with `/` replaced by `-`, such as `mockups-a-01-molecular`), and `url` to the page's `file://` URI.
- If a page is a choice panel (a compact fragment sized for phone review), emit only two entries at viewport `[960, 640]` in `light` and `dark`.
- Run `node .claude/scripts/gui/shoot.cjs <r>/manifest.json <r>`.

### `workbench`

Render the rebuilt workbench frame by running `uv run python .claude/scripts/gui/render_workbench.py [--only <group> ...] [--try <dir>] <r>`. The script installs `boards/` (a plain-JavaScript fixture plugin listing Analysis's two tools and opening two stand-in views, each pairing a trial map image with a form), starts the rebuilt server in each state listed in `frame.states.json`, and captures light and dark shots at `[1440, 900]` once the body's `data-ready` attribute is `true`. It covers two groups:

- `layouts`: Captures the frame in layout `a` (WB-65) with the boards' views split (`workbench-layout-a-<scheme>`).
- `boards`: Captures the settings, command palette, changed values, bottom panel tabs, each dialog, help page, start screen with no project, and an unmigrated suite (`workbench-<board>-<scheme>`). Within state steps, `{execute, args}` invokes a command through `window.__nanopnp` and `{press}` sends a key press.

Passing `--try <dir>` also writes an interactive try page containing the built page, frozen walk reads stored beside it under host-compliant filenames, and `boards/try.js`, which serves those reads and treats every write as a no-op (REV-8.01-1). This takes about one minute.

Run `render_workbench.py --kit <r> [--json] [--only k1,k2,cut,k3,k11] [--state-ids <ids>] [--shots <r>/shots]` to measure the frame against criterion 4 (WP8.04's D10). The `cut` mark lists, in each state, theme and density, every box whose value is wider than the box or whose box a table's or a pane's edge hides in part (WB-120), and every name that is cut short or breaks inside a word, and fails a state that did not run; with `--shots`, each shot's entry in `index.json` carries its medium density's list. Run `--only cut` over every states file whenever a change touches a box's width. In this mode, `kit.cjs --phase frame` executes K1 and K2 in each state of `frame.states.json`, K3 over its `keys` via keyboard alone, and K11 over its `dock`, writing server addresses to `<r>/states.json`. Each state replays its steps once, captures its light shot, switches schemes to capture its dark shot, and then runs K1 and K2 in each theme. States on the same server run sequentially while servers run concurrently across `NANOPNP_SHOOT_JOBS` workers as in `shoot.cjs`; a `{wait}` step ends as soon as the page settles and never later than its timeout. Pass `--states <file>` after `<r>` to measure another states file (as `analysis.states.json`); a state's `query` sets parameters of its page's address (such as `layout` and `grouping`), and `"boards": false` leaves out the boards' stand-in tools where a suite's own tools would meet them. A state that names `theme` (`light` or `dark`) chooses that theme in its steps, which the browser's scheme does not move, so `kit.cjs` and the boards shoot and measure it in that theme alone. Because the page does not observe server work after a write, any write that reloads a view must declare `{write, values, reloads: <view id>}` so the runner waits for that view to reload. A `{write}` step sends the page's browser tab id, read from its session storage, as `X-Nanopnp-Tab`, as the page's own writes do, because the server holds what each tab shows (such as Physics' pick, mesh and study). A `{select, value}` step chooses the option of that value in the select its selector names, such as a map's *Zoom to* place by its id (`worst-1`, `whole`). Every package that changes the frame must run this check and store the result in `docs/design/audit/wp<n>.json`. Because K1 and K2 over WP8.08's 13 molecular states take roughly four and a half minutes on four cores, a `/np-carry` helper runs one mark or a few states at a time.

### Shared helpers and measurements

- `shoot.cjs` resolves Playwright through `NODE_PATH`. Run `node .claude/scripts/gui/shoot.cjs --self-check <s>/selfcheck` to verify that the browser renders a WebGL page and that a page in the wrong theme is refused.
- A page that states its theme, as the documentation and the workbench do, is photographed only once it paints the scheme that the manifest asks for. Otherwise the shot fails with `the page shows its light theme, and the shot asks for the dark one`, and the run exits with code 2. Each shot's `theme` in `index.json` is the one that its background shows.
- To show a behaviour on a `try` card, give its manifest entry a `clip`: `{"steps": [...], "of": "<selector>"}`. After the shot, `shoot.cjs` plays the steps, which have the form of `click`'s, and writes `<id>-clip.png`, an animated PNG of the box `of` names, or of the whole page. Keep it under about 10 s, and name a box where the behaviour fills only part of the screen, because each frame is a whole picture.
- Every shot entry in `index.json` records `boxes`, mapping named parts to `[x, y, w, h]` pixel coordinates: each visible `data-region` by its value, any open `dialog`, `menu`, or `listbox`, and any manifest entry's `boxes` mapping names to CSS selectors (taking the first visible match). Digest cards crop parts using these names (`publish.md`). `render_workbench.py` defines the frame parts in `BOXES` (`menus`, `changed`, `commands`, `tree`, `folded`, `status`, `palette`, `start`, `banner`, and `settings`); if a card needs an unnamed part, either add it to `BOXES` or give pixel coordinates in the card.
- `render_workbench.py --frames <r> --states <file> [--measures <name>] --marks <marks> --json` runs `frames.cjs` over a states file's `measures`, or over the entry of that name in its `named_measures`, which has a server of its own: `fine` in `continuum.states.json` (Mesh on 108,052 triangles, `fine.py`) and `big` in `study.states.json` (50 studies, a sweep of 1,000 solved points and a planned sample of 5,000, `big.py`). The head of `frames.cjs` gives each mark's protocol:
  - `c1`, `c2`, `k7`, and `p2` time a map's first draw, its drag and zoom, its cut, and its vertex or grip.
  - `bytes` lists what each step of the measures' `bytes` reads, and misses where a read sends an array again that the page holds (criterion 16 of the Phase 8 plan).
  - `redraw` clicks Charge map's probe 23 times and times the map's next draw against 200 ms (WB-23).
  - `cold` times each view's first draw on a freshly started server, `control` times C2's steps on an empty page, and `big` times the big project's screens. These three are reported and gate nothing (RUL-8.15-1); `big` says which of RUL-8.15-4's targets it meets.
  - Run these marks on an otherwise idle machine. `big` runs on the one build of its project, takes about 5 minutes, and is therefore a `/np-carry` helper's `RUN`. The first run on `pore` or `big` also builds the project, in about 12 and 17 minutes.
- `kit.sh <trial dir> <port>` measures a build of the rebuilt workbench against WP8.01's marks using `window.__nanopnp` exclusively: `kit.cjs` runs accessibility audits, keyboard, tab, dock, probe, and 3D-view checks; `frames.cjs` measures frame times; and `exact.py` checks probe values independently. It writes `docs/design/trial/results/<machine>.json`. Run `npm ci` in `.claude/scripts/gui/` to install `axe-core`, its sole package. `NANOPNP_KIT_ROUTES` is passed to C1 and C2 as `--routes` (setting it empty skips them), and `NANOPNP_KIT_ROUTE` overrides the route used by K7, P2, and the `kit.cjs` phases instead of the route chosen by C1 and C2.

## Read and report

1. Inspect every PNG touched by the change (using `Read` to view images) as well as every PNG cited in a finding.
2. From `index.json`, report these items for each shot:
   - Any `page_errors` and `console` entries.
   - Any `viewer` entry with `ready` set to `false` (indicating a host document whose scene did not draw), along with its `error`.
   - Each `contrast` entry, giving its selector and ratio against 4.5 or 3.
   - Each `nontext` entry (WCAG 2.2 1.4.11), giving its kind (`edge` or `fill` of a control, `focus ring`, `selected edge` or `selected fill` using whichever reads better, `selected, no marker` item, or `colour bar` end), selector, and ratio against 3. A control with neither edge nor fill is identified by its text and is not measured; a selected item (`aria-selected`, `aria-pressed`, `aria-current`) with neither edge nor fill is a finding.
   - Each `targets` entry, giving its selector and size against 24 × 24 CSS px. Note any `inline` link (which is excepted by WCAG 2.2 2.5.8) without failing it.
   - Any `unmeasured` text (such as SVG labels and faded text), reported as unchecked.
3. Any page error, undrawn scene, or failed page load (exit code 2) stops the caller and blocks committing the item. Any failed `contrast`, `nontext`, or `targets` check also blocks the commit unless the item documents why the check is wrong.
