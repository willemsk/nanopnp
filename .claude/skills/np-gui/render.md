# Render screens headless

`/np-gui render <mockups | shell | workbench>` writes PNGs and an `index.json` into `<r>`, then reads them.

## Targets

**`mockups`**, every `docs/design/{concepts,style,choices,mockups}/**/*.html`. Write `<r>/manifest.json`
with four entries per page:

- viewports `[1440, 900]` and `[1280, 800]`, schemes `light` and `dark`;
- `wait_ms: 300` and `expand: "[data-screen]"`;
- id `<path>-<w>-<scheme>`. `<path>` is the page's path under `docs/design/` without `.html`, with `/`
  written `-` (`mockups-a-01-molecular`);
- `url`, the page's `file://` URI.

A choice panel is a fragment, small enough to judge on a phone. It gets two entries, `[960, 640]`,
light and dark. Then run `node .claude/scripts/gui/shoot.cjs <r>/manifest.json <r>`.

**`shell`**, the browser workbench: `uv run python .claude/scripts/gui/render_shell.py [--only <group> ...] <r>`.
It writes `<r>/manifest.json`, runs `shoot.cjs` over it and stops its servers. Every shot is light and dark
(`[1280, 800]`), and each waits for the screen's `data-screen-ready`, as the workbench sets it once Mol* has
drawn. Nine groups, all by default:

- `states`: each screen of `nanopnp.gui.web.screens.SCREENS` in each state of `nanopnp.gui.web.states.STATES`
  (`shell-<state>-<screen>-<scheme>`).
- `2wcd`: each screen of a project holding example 07's 2WCD dodecamer, which `server --project` walks to its
  charge (`shell-2wcd-<screen>-<scheme>`). The script keeps it in `cache/2wcd-<12 hex of sha256(case,
  structure)>/` beside `<r>`: the prepared PDB, the case and the project, built in a temporary sibling and
  renamed. It prints on stderr whether it built or reused the cache. The first walk fills the project's store,
  so the second render reads the charge from it and the 2WCD part takes under half the time. Give every render
  one parent folder to share it.
- `extra`: the states of REV-210 on the charged fixture (`shell-extra-<name>-<scheme>`): the New, Open, Import
  and Export dialogs, the File, View and Help menus, a folded rail, the Queue and Log tabs, the settings'
  Colours section, the 3D background setting, a key being captured, a typed palette query, the Glossary and
  About. A manifest entry's `click` lists selectors that `shoot.cjs` clicks in order once the page is ready; a
  step may instead type into a field, `{fill, value}`, or click a vertex of the plane's edited outline,
  `{plane_vertex}`, which has no element of its own.
- `compact`: molecular, settings and changes under a second config folder (`NANOPNP_CONFIG`, `<r>/config`) that
  holds `workbench.yaml` with compact density and tight spacing, and a theme of the user's own
  (`shell-compact-<screen>-<scheme>`). The theme is dark, so its light shots are dark too.
- `molecular`: the Molecular tools on a project holding only the cached 2WCD molecular model, its store empty
  (`shell-molecular-<name>-<scheme>`): `refused`, Prepare after a build of a structure moved off z under
  `axis: z`, and `building`, Protonation shot while its build runs. The built tools are the `2wcd` group's
  `m-<tool>` shots and the empty ones the `states` group's. The `2wcd` group also opens the windows over a
  tool (`PROJECT_EXTRAS`): *Open structure…*, the titratable groups, the warnings and the settings, the mesh
  coloured by SICN with its last bar picked, the mesh's protein part picked, Region's
  membrane picked, and last an unsaved edit of Meso's Outline (`m-outline-edit`), which the server then holds.
- `meso`: the Meso tools on a copy of the cached 2WCD project (`shell-meso-<name>-<scheme>`), its continuum model's
  charge case walked with a run record and its deployed charge drawn: Density, Outline and Charge map; the residues
  nearest a point of Density's plane (a click on its centre); a residue picked on Charge map; the deployed charge;
  one subunit; and each overlay, the charge in 3D and its mean about the axis, drawn as isosurfaces (the first
  waits 20 s for the volumes); and last an Outline edit, held by the server, its narrowest vertex moved 0.5 nm into
  the protein, with the residues it puts into the water (`outline-moved`).
- `continuum`: the continuum models of a project holding the cached 2WCD molecular and continuum models, its store
  empty (`shell-continuum-<name>-<scheme>`), in Meso's Outline, where stage 4 builds: `refused`, blocked by stage 4
  at an isolevel of 0.9, and `building`, shot while its build runs. The built Continuum tools (Region, Mesh,
  Exposed values) are the `2wcd` group's `c-<tool>` shots.
- `physics`: the Physics tools on projects of example 01's case with the charged tube imported beside it, the
  tube's study setting a bias of its own (`shell-physics-<name>-<scheme>`): each tool; a role picked; the curves
  against the wall distance; the model shown in the tube's study; another model chosen, with its note; a new
  model with its ions and no salt; and the shown study refusing a model set to pnp.
- `study`: the Study tools on a copy of the cached 2WCD project (`shell-study-<name>-<scheme>`), its study walked
  to its charge with a run record and a sweep over the bias: each tool, Overview's whole case and *New study*.
  Then the charged tube is run once from Study setup on a fixture server and its queue entry, the second, unfolded.

Needs Playwright through `NODE_PATH` and the `gui` extra. All nine groups, about 330 shots, take about seven minutes
on four cores once the 2WCD cache exists (seventeen when each shot ran alone, each in a browser context of its
own); the first render also builds that cache and walks its study to its charge, before the groups start, since the `meso`, `continuum` and `study` groups copy its stages. The servers start together. `shoot.cjs` runs the shots of one server in order, since a server's
state carries from shot to shot, and the servers side by side on `NANOPNP_SHOOT_JOBS` workers (default: the
CPUs less one, at most 3). Each worker keeps one page, navigated again for each shot, so Chromium compiles
Mol* and Quasar once. More workers than that starve the software-GL pages: a menu then opens after the shot's
wait, and the shot differs. A shot waits for its `wait_ms`, then for any animation or change still going, at
most two seconds more. The longest chain, `extra`, takes about a minute alone.

**`workbench`**, the rebuilt workbench's frame: `uv run python .claude/scripts/gui/render_workbench.py [--only
<group> ...] [--try <dir>] <r>`. It installs `boards/`, a plugin of plain JavaScript listing Analysis's two
tools and opening two stand-in views, each a picture of the trial's map renders with a form, as a fixture
distribution; starts the rebuilt server in each state `frame.states.json` names, whose states are the boards; and shoots each shot light
and dark at `[1440, 900]`, once the body's `data-ready` is `true`. Two groups: `layouts`, the frame in its
layout, `a` (WB-65), with the boards' views split (`workbench-layout-a-<scheme>`), and
`boards`, the settings, the palette, the changed values, the bottom panel's tabs, each dialog, the help page, the
start with no project and a suite not yet moved (`workbench-<board>-<scheme>`). A step `{execute, args}` runs a
command through `window.__nanopnp`, and `{press}` presses a key. With `--try <dir>` it also writes the page to try:
the built page with every read of a walk frozen beside it, named within the host's limits, and `boards/try.js`,
which answers the reads from them and each write with nothing (REV-8.01-1). It takes about a minute.

`render_workbench.py --kit <r> [--json] [--only k1,k2,k3,k11] [--state-ids <ids>] [--shots <r>/shots]` measures the
frame against criterion 4 (WP8.04's D10): `kit.cjs --phase frame` runs K1 and K2 in each state of
`frame.states.json`, K3 its `keys` by keys alone and K11 its `dock`, and writes `<r>/states.json` with the addresses.
Each state's steps play once: its light shot, then its dark one once the page's scheme is switched, then K1 and K2 in
each theme. A server's states run in order and the servers' side by side, on `NANOPNP_SHOOT_JOBS` workers as
`shoot.cjs`'s; a state's `{wait}` ends once the page is still, never later than it names. A page cannot see the
server's work after a write, so a write that reloads a view names it, `{write, values, reloads: <view id>}`, and waits
for the view to load again. A package that changes the frame runs it and keeps the result in
`docs/design/audit/wp<n>.json`; K1 and K2 over WP8.08's 13 molecular states take about four and a half minutes on four
cores, so a helper of `/np-carry` runs one mark or a few states at a time.

`shoot.cjs` finds Playwright through `NODE_PATH`; `node .claude/scripts/gui/shoot.cjs --self-check
<s>/selfcheck` checks the browser renders a WebGL page.

Each shot's entry in `index.json` carries `boxes`, where its named parts are, `[x, y, w, h]` in the
PNG's pixels: each visible `data-region` by its value, the open `dialog`, `menu` or `listbox`, and a
manifest entry's own `boxes`, a name to a CSS selector each, the first visible match. A digest card
crops a part by that name (`publish.md`). `render_workbench.py` names the frame's parts in `BOXES`:
`menus`, `changed`, `commands`, `tree`, `folded`, `status`, `palette`, `start`, `banner` and
`settings`; a part a card needs that has no name is added there, or the card gives its pixels.

`redraw.cjs <address> [--continuum <name>]` times Meso's Charge map redraw after a pick on the (r, z) map (D11, the
200 ms line; WB-23): median and p95 of the markers' paint and of the whole repaint over 20 picks. The author runs it on a
machine with a GPU (`--headed`); headless here it measures software GL, where Mol* alone takes about 800 ms.

`kit.sh <trial dir> <port>` measures a build of the rebuilt workbench against WP8.01's marks, reading the page
through `window.__nanopnp` alone: `kit.cjs` the audits, the keyboard, the tabs, the dock, the probes and the 3D
views, `frames.cjs` the frame times, `exact.py` a probe's value apart. It writes
`docs/design/trial/results/<machine>.json`; `npm ci` in `.claude/scripts/gui/` installs axe-core, its one package.
`NANOPNP_KIT_ROUTES` is passed to C1 and C2 as `--routes`, and set and empty skips them; `NANOPNP_KIT_ROUTE` is
the route K7, P2 and the `kit.cjs` phases run on, in place of the one C1 and C2 chose.

## Read and report

1. Read the PNGs the change touched (`Read` shows an image), and each one named in a finding.
2. From `index.json`, report per shot:
   - `page_errors` and `console`;
   - a `viewer` whose `ready` is false. That is a host document whose scene did not draw. Give its
     `error`;
   - each `contrast` entry: selector, and ratio against 4.5 or 3;
   - each `nontext` entry (WCAG 2.2 1.4.11): the kind (a control's `edge` or `fill`, a `focus ring`, a
     `selected edge` or `selected fill`, whichever reads better, a `selected, no marker` item, a `colour
     bar` end), selector, and ratio against 3. A control with neither edge nor fill is identified by
     its text and is not measured; a selected item (`aria-selected`, `aria-pressed`, `aria-current`) with
     neither is a finding;
   - each `targets` entry: selector, and size against 24 × 24 CSS px. An `inline` link is excepted by
     WCAG 2.2 2.5.8: note it, do not fail it;
   - the `unmeasured` text (SVG labels, faded text), as not checked.
3. A page error, a scene that did not draw, or a page that did not load (exit 2) stops the caller. The
   item does not commit. A failed contrast, non-text or target check stops it too, unless the item records why
   the check is wrong.
