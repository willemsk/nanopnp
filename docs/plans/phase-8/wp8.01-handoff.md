# WP8.01 hand-off

## Step

Implement, after item 6: items 1 to 6 are committed and ticked; item 7 is next. This helper stopped at the
compaction checkpoint, item 6, to leave items 7 on to a fresh context.

## Done

- `34f4ace feat: the molecule and the outline as plugins (WP8.01 item 5)`
- The ticks of items 5 and 6, with item 5's Outcome, and this note: `docs: WP8.01 hand-off, implement items 5
  and 6`.

## Measured

- In the plan's Outcomes of items 1 to 5. Besides: the molecule from `molecule:open` to its first `drawn`,
  3.5 to 5.3 s in SwiftShader; the server's warm-up 52.5 s for `trial`'s potential.

## Decided

- The build, the server and Playwright as the last note said: from `spikes/wp8.01/host`, `npm ci` once a tree,
  `npm run build`, `npm run plugins`, then `bash ../env.sh`; the server
  `spikes/wp8.01/.venv/bin/python spikes/wp8.01/server/server.py --fixture <git common dir>/wp8.01/fixture
  --dist spikes/wp8.01/host/dist --port 8822`, measured after its log line `coarse's potential held`;
  Playwright by `NODE_PATH=$(npm root -g) node <script>` with `--use-angle=swiftshader
  --enable-unsafe-swiftshader`. Edit `shared/web/` alone: `host/scripts/shared.mjs` copies it into each tree.
- The view ids the measures read: `map:trial:potential`, `cut:trial:potential`, `table:trial:potential`,
  `molecule:<run>:structure`, `outline:<run>:contour`, `volume:<run>:<quantity>`. The runs are `trial` and
  `coarse`.
- The probes: the molecule `{builds, canvasCreated, canvases, contextLost, draws}`, `canvasCreated` a
  timestamp that stays the same while the canvas does; the outline `{vertices, selected, at, pixels}`, `at`
  the vertex in nm and `pixels` the centre of its drawn marker in client pixels, read from the SVG.
- The outline's commands: `outline:open {run}`, `outline:select-{next,previous}`, `outline:move-{left,right,
  up,down}` with `{shift: true}` for 0.5 nm; in the focused editor `]`, `[`, the arrows, Shift. A press within
  12 px of a vertex selects it and drags it. The pane's fields are `[data-property="outline-r"] input` and
  `[data-property="outline-z"] input`, committed by Enter. `molecule:open {run}` opens the molecule.
- The host's commands that K3, K6 and P1 use: `workspace:split-right`, `workspace:split-down`,
  `workspace:move-next`, `workspace:activate {view}`, `workspace:close`, `app:toggle-theme`,
  `app:toggle-density`, `app:palette`, `app:edit-cut`, `app:next-region` (F6).
- A plugin names its base by `const here = import.meta.url`, never `new URL(…, import.meta.url)`, which vite
  inlines as an asset.

## Open

None.

## Next

Item 7 in `docs/plans/phase-8/wp8.01-the-kits-trial.md`: write `.claude/scripts/gui/package.json` (axe-core
4.14.1 alone) and its lock, then `kit.cjs`, `kit.sh`, `frames.cjs` and `exact.py` by the plan's protocols
table, make `shoot.cjs` and `redraw.cjs` export what they share, and write `spikes/wp8.01/keyboard.json`; done
when `.claude/scripts/gui/kit.sh spikes/wp8.01 8822` runs to its end and writes the results file. Rebuild
first: `cd spikes/wp8.01/host && npm run build && npm run plugins && bash ../env.sh`.
