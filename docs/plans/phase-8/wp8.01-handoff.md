# WP8.01 hand-off

## Step

Implement, item 10b fixed a second time after `np-reviewer`'s walk at `9f94173`; its done-criterion, the walk of
the rows still failing, is the `WORKER` handed back. Item 11 follows.

## Done

- `9f94173 docs: the criteria's walk again after the fixes (WP8.01 item 10b)`: the reviewer's walk, 28 pass,
  10 fail, 17 not applicable.
- `f50b49d fix: K4's fails closed again in the trial (WP8.01 item 10b)`: the nine rows still failing, and 10b's Outcome
  in the plan.
- `docs: WP8.01 hand-off, implement item 10b worker`: this note.

## Measured

- `kit.cjs --phase full --only k1,k2,k3` on the served build after `f50b49d`: K1 0 of 12 runs failing, K2 0 of 24,
  K3 17 of 17 each theme, no page error. A first ring, white outside, failed K2 4 of 24: K2 reads the outline on
  Mol*'s `#eeece7`, 1.18:1; the dark band outside reads 16:1.
- Playwright on the served build, 1440 × 900: Tab from the properties pane runs map tab, map's controls,
  separator, molecule tab, viewport, Mol*'s six shown buttons, bottom bar, with the molecule in the right-hand
  group; the same with the map right of the volume, and Shift+Tab the reverse; no loop.
- The volume: Shift with each arrow, Q, E and the four pan and two roll buttons each change the canvas; at
  320 × 256 its head is 306 × 46 px, two lines, no overflow, the document 320 px wide.
- The volume with `/api/field3d` answering 404: the head an `alert` naming the reason, the box hidden, no role,
  `tabIndex` −1.

## Decided

- **The author's answer** to "Accessibility fails" stands: "Fix all the rule allows (Recommended)"; 1.4.5 on
  `mesh3d` alone stays as measured.
- **K8's first half, for the report:** built at `tokens.css`; patches 0; Mol*'s gaps (the logo link, the task
  button's edge, the focus ring, and now the highlight toast), Plotly's hover label and Lumino's press and
  document order closed by the project's own code; one number computed in the page, the isosurface level, fixed
  at `3a63e97`. The verdict is the author's, at the ship (item 12).
- **The renders of K1's states:** add `--shots <dir>` to `kit.cjs`, a PNG and an `index.json` row per
  `see(label)` in each theme, run on the served build; commit the PNGs under `docs/design/trial/renders/`.
- **D9's page:** where the helper has no Artifact tool, hand back `BLOCKED` for the main session to publish
  `spikes/wp8.01/host/static/` by `/np-gui publish` (`.claude/skills/np-gui/publish.md`, step 6).
- **The trial's server** peaks near 13 GB while it warms each run's potential (`server.py:warm`, about 40 s):
  start the browser only after its log shows both "potential held" lines, or the container's memory limit
  kills it.

## Open

The `WORKER` handed back: `np-reviewer` walks again the nine rows fixed a second time.

## Next

Read the reviewer's reply in the prompt. Where the nine rows read pass: tick 10b `[x]` in
`docs/plans/phase-8/wp8.01-the-kits-trial.md`, add to its Outcome one line, "the walk a third time: <pass, fail,
not applicable counts>; K4 met" with the reviewer's commit, commit `docs: tick WP8.01 item 10b`, then start item
11 (`docs/design/trial/report.md`, K4 shown as remeasured after the fixes). Where a row still fails: fix it in
`spikes/wp8.01/`, rebuild as below, commit, and hand back the same `WORKER` for those rows alone. Rebuild: `npm
run build` in `host/` and each changed plugin, `uv build --wheel --out-dir ../../wheels` in it, `bash env.sh`,
then in `host/` `npm run static -- "$(git rev-parse --path-format=absolute --git-common-dir)/wp8.01/freeze"`.
