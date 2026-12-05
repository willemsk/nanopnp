# WP8.01 hand-off

## Step

Implement, item 11, started. Item 10 is ticked with its Outcome. Item 11's report waits on the author's answer
on K4's ten fails (Open); the plugin interface and `exclude_docs` are done.

## Done

- `a58fc95 docs: tick WP8.01 item 10`
- `39b4c84 docs: a browser on a Colab T4, the knowledge of WP8.01's run`: the author's ask, answered by
  `knowledge/07-software-stack/a-browser-on-a-colab-t4.md` and its `log.d` note.
- `3a63e97 fix: the volume's isosurface level from the server (WP8.01 item 11)`: K8's diff read.
- `2e47139 docs: the trial's plugin interface as built (WP8.01 item 11)`: `plugin-interface.md`, `design/trial/`
  in `exclude_docs`.
- `docs: WP8.01 hand-off, implement item 11 ask`: this note.

## Measured

- The static build, rebuilt at `3a63e97` with five plugins: 19 MB (item 3's 7.2 MB held three).

## Decided

- **K8's first half, for the report:** built at `tokens.css` (`host/src/shared/tokens.css` equals
  `docs/design/tokens.css`; `main.tsx` imports it); patches 0, Mol*'s two gaps closed by the plugin's own sheet
  (item 8); one number computed in the page, the volume's isosurface level, fixed at `3a63e97` (the value shown
  unchanged, as the server's midpoint is the same float arithmetic). The other numbers shown are the server's,
  formatted: the probe's readout, the table's cut values, the outline's vertex. The verdict is the author's, at
  the ship (item 12).
- **K4's ten, classified by RUL-P8.2-12's *On a miss*:** the trial's frame, 1.4.4, 1.4.10, 1.4.12; the trial's
  plugins, 2.1.1, 2.5.7, 4.1.2; libraries closable by an option or the plugin's own sheet (RUL-P8.2-9), 2.4.7
  (Mol*'s focus ring) and 1.4.13 (Plotly's hover label); the dock's, 2.5.2 (Lumino's tab on `pointerdown`),
  which a fifth repair in `host/src/platform/dock-a11y.ts` could close; 1.4.5 on `mesh3d` alone, a route that
  misses C2.
- **The renders of K1's states:** `kit.cjs` takes no screenshot. Add `--shots <dir>` to it, a PNG and an
  `index.json` row per `see(label)` in each theme, run on the served build, read by `/np-gui render`'s *Read and
  report*; commit the PNGs under `docs/design/trial/renders/`.
- **D9's page:** this helper had no Artifact tool. If the next has none, it hands back `BLOCKED` for the main
  session to publish `spikes/wp8.01/host/static/` by `/np-gui publish` (`.claude/skills/np-gui/publish.md`, step
  6), and the report links the URL.

## Open

The `ASK` handed back: K4's ten fails, fixed in the trial or reported as measured.

## Next

Read the author's answer in the prompt. On *Fix all the rule allows*: add item 10b to
`docs/plans/phase-8/wp8.01-the-kits-trial.md`, before item 11, "K4's fails fixed: the frame's three, the
plugins' three, Mol*'s ring, Plotly's hover, Lumino's press; done when the walk's rows read pass", build them in
`spikes/wp8.01/`, rebuild (`npm run build` in `host/` and each changed plugin, `uv build --wheel --out-dir
../../wheels`, `bash env.sh`, `npm run static -- .git/wp8.01/freeze`), commit, and hand back a `WORKER` of
`np-reviewer` to walk the changed rows again in `docs/design/trial/criteria.md`. On *The libraries' and the dock's
alone*: the same with 2.4.7, 1.4.13 and 2.5.2. On *Report as measured*: write `docs/design/trial/report.md`
(item 11) with K4 missing on ten.
