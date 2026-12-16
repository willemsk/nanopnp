# WP8.13 hand-off, item 15's digest committed, out to publish

- **Step:** Implement, item 15 (the digest, `/np-gui publish frame`, round 4). Steps 1 to 6 and 9 of
  `.claude/skills/np-gui/publish.md` are done; steps 7 and 8 are the main session's `PUBLISH`. Next comes `MARKS`, then
  `.claude/skills/np-gui/collect.md` step 2.
- **Done:** `docs: WP8.13's digest, round 4 of the frame (WP8.13 item 15)`: `docs/design/frame/round-4/` holds
  `picks.json`, `digest.json` and the nine shots the cards show. The built page is in
  `/home/user/nanopnp/.git/wp8.13/digest/out/`; the render and describer rows are beside it.
- **Measured:** Describers: 10 shot rows and 8 crop rows; every crop row `shows: yes`. The build: 11 cards (1 feel,
  10 detail) cover 10 of 20 shots.
- **Decided:**
  - Two describer defects were confirmed by eye and added as cards, following molecular round 2's precedent
    (`Describer defect confirmed by eye`): `range-cut` (Analysis' colour range box cuts `0.4303` at its right edge,
    `frame-layout-a-light`) and `structure-none` (Molecular shows the word `None` under *Structure file* for a model
    that reads a PQR file, `frame-store-ask-light`). Neither is made by WP8.13; the lede says so. A `change` mark on
    either is a follow-up for its owning screen's package, not a WP8.13 fix, unless the author says otherwise.
  - Two describer defects were rejected by eye: the keyboard-shortcut table cut at the Settings sheet's bottom is the
    sheet's scroll, and Meso's empty area is the subject of the `no-tools` card.
  - The crops' `cut` notes (titles above `about-licence`, `modified-only` and `store-ask`; a control below
    `your-theme`) are only neighbours at the crop edge, so no region moved.
  - The frame's earlier rounds have no recorded URL and no round-3 page, so round 4 publishes as a new page
    (`url: none`); the main session saves the new URL in `/home/user/nanopnp/.git/wp8.13/gallery/frame/url`.
- **Open:** None.
- **Next:**
  1. With the URL and round the main session passes after publishing, hand back `MARKS` with `url:` that URL,
     `topic: frame`, `round: 4` and `digest: docs/design/frame/round-4/digest.json` (`.claude/workflow/handbacks.md`).
  2. With the author's round-4 rows, run `.claude/skills/np-gui/collect.md` from step 2.
  3. Tick item 15 in `docs/plans/phase-8/wp8.13-todays-workbench-leaves.md` and continue at
     `.claude/skills/np-implement/finish.md`.
