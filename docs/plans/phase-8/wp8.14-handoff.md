# WP8.14 hand-off, implement item 23 (the digest's cards)

- **Step:** Implement, item 23 (the digest, `/np-gui publish molecular`, round 3). Steps 1 to 5 are done: the cards
  are picked, written and built. Step 6's crop check is handed back as `WORKER`; then step 6's own look, step 9 and
  `PUBLISH`. No package PR is open yet.
- **Done:** this note.
- **Measured:** `digest.py build`: 15 cards (3 feel, 12 detail) cover the 7 light shots; the 7 dark shots are
  unjudged.
- **Decided:**
  - The picks are `<git common dir>/wp8.14/digest/molecular/picks.json`; the built page is
    `<git common dir>/wp8.14/gallery/molecular/` (`index.html`, `digest.json`, `shots/`, `cards/`). Both sit under
    the git common dir because the scratchpad is the session's. `earlier.render` is
    `docs/design/molecular/round-2/shots`.
  - Feel: `layered` (View with two layers), `frames` (Protonation over three frames), `empty-model` (the new model's
    whole screen, which also stands for the drop zone, D6, so no `drop-zone` card). Detail: `new-model`,
    `frame-slider`, `rmsd-plot`, `view-note`, `layers` (before round 2's `frame-view-light` `[325, 215, 270, 190]`),
    `layer-drawn`, `cut-switch` (before `frame-view-clipped-light` `[325, 360, 270, 50]`), `fetch`, `pka-range`,
    `net-charge-plot`, `meso-layers`, `dielectric`. `view-note` was added to ask the hand-off's question of the
    View note over the colours; its hint names two defects confirmed by eye (Background's label runs into its box;
    both colours' boxes cut *As in the settings*).
  - Describers' defects confirmed by eye and carried in hints: the RMSD rule's label on the axis (`rmsd-plot`); *The
    case's* pH label cut (`net-charge-plot`). The rows' cut-off rows at a form's or table's bottom edge are
    scrolling, not defects; the tooltip over Prepare's button is the hovered +.
  - Charge edit's search (D9) and Prepare's draft view (D4) are named in the lede as having no screen this round.
- **Open:** none.
- **Next:** the next helper, on Opus 5.5 at high, takes the crop checker's rows (in its prompt, or at
  `<git common dir>/wp8.14/describe/crops-1.jsonl`): for any row whose `shows` is not `yes`, or whose `changed`
  names a different change, adjusts that card's `region` in the picks and rebuilds with `uv run python
  .claude/scripts/gui/digest.py build <git common dir>/wp8.14/digest/molecular/picks.json <git common
  dir>/wp8.14/render/index.json <git common dir>/wp8.14/gallery/molecular/`; reads every card's crops and
  thumbnail in `cards/` by eye; then copies `picks.json`, `digest.json` and the 7 `shots/` PNGs to
  `docs/design/molecular/round-3/` (step 9), commits, and hands back `PUBLISH` (`folder:` the gallery path,
  `topic: molecular`, `round: 3`, `url-file:` `<git common dir>/wp8.14/gallery/molecular/url`, `url: none` unless
  the main session holds round 2's URL; none is held in the records).
