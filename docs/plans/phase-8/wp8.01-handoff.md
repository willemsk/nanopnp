# WP8.01 hand-off

## Step

Implement, item 10b built and committed; its done-criterion, `np-reviewer`'s walk of the changed rows, is the
`WORKER` handed back. Item 11 follows.

## Done

- `a944c1e fix: K4's fails closed in the trial (WP8.01 item 10b)`: the nine, and 10b's Outcome in the plan.
- `docs: WP8.01 hand-off, implement item 10b worker`: this note.

## Measured

- The static build, rebuilt after `a944c1e`'s sources with five plugins: 19 MB.
- `kit.cjs --phase full --only k1,k2,k3,k11,p1,p3` on the served build: K1 0 of 12 failing, K2 0 of 24, K3 17
  of 17 each theme, K11, P1, P3 met, no page error. K5 to K7, K9, K10, C1 to C3 and P2 not run again.

## Decided

- **The author's answer** to "Accessibility fails": "Fix all the rule allows (Recommended)": the six faults of
  the trial's own code and the three library gaps through our own code; the review agent rechecks those rows,
  and the report shows K4 as remeasured. 1.4.5, on `mesh3d` alone, stays as measured (a route that misses C2).
- **K8's first half, for the report:** built at `tokens.css` (`host/src/shared/tokens.css` equals
  `docs/design/tokens.css`); patches 0; Mol*'s three gaps (two of item 8, the focus ring of 10b) and Plotly's
  hover label and Lumino's press closed by the project's own code; one number computed in the page, the volume's
  isosurface level, fixed at `3a63e97`. The other numbers shown are the server's, formatted: the probe's readout,
  the cut's pointer line (new at 10b), the table's values, the outline's vertex. The verdict is the author's, at
  the ship (item 12).
- **The renders of K1's states:** add `--shots <dir>` to `kit.cjs`, a PNG and an `index.json` row per
  `see(label)` in each theme, run on the served build, read by `/np-gui render`'s *Read and report*; commit the
  PNGs under `docs/design/trial/renders/`.
- **D9's page:** where the helper has no Artifact tool, hand back `BLOCKED` for the main session to publish
  `spikes/wp8.01/host/static/` by `/np-gui publish` (`.claude/skills/np-gui/publish.md`, step 6); the report
  links the URL.
- **The tabs' labels** still end in an ellipsis where a title is long, with spacing or without; each tab's
  `title` gives the whole, and the view's head restates quantity and run. Left to the walk.

## Open

The `WORKER` handed back: `np-reviewer` walks again the nine rows and the rows whose evidence 10b moved.

## Next

Read the reviewer's reply in the prompt. Where the nine rows read pass: tick 10b `[x]` in
`docs/plans/phase-8/wp8.01-the-kits-trial.md`, add to its Outcome one line, "the walk again: <pass, fail, not
applicable counts>; K4 met" with the reviewer's commit, commit `docs: tick WP8.01 item 10b`, then start item 11
(`docs/design/trial/report.md`, K4 shown as remeasured after the fixes). Where a row still fails: fix it in
`spikes/wp8.01/`, rebuild as below, commit, and hand back the same `WORKER` for that row alone. Rebuild: `npm
run build` in `host/` and each changed plugin, `uv build --wheel --out-dir ../../wheels` in it, `bash env.sh`,
then in `host/` `npm run static -- "$(git rev-parse --path-format=absolute --git-common-dir)/wp8.01/freeze"`.
