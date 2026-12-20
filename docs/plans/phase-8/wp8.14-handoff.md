# WP8.14 hand-off, implement item 23 (the digest's publish)

- **Step:** Implement, item 23 (the digest, `/np-gui publish molecular`, round 3). Steps 1 to 6 and 9 are done; steps 7
  and 8 are handed back as `PUBLISH`. Then `/np-gui collect` once the author has marked the page. No package PR is
  open yet.
- **Done:** `docs/design/molecular/round-3/` (`picks.json`, `digest.json`, the 7 light shots) and this note, in one
  commit, `docs: WP8.14 hand-off, item 23's publish`.
- **Measured:** `digest.py build`: 15 cards (3 feel, 12 detail) cover 7 of 14 shots; the 7 dark shots are unjudged.
  The crop check (`<git common dir>/wp8.14/describe/crops-1.jsonl`): 12 rows, 10 `shows: yes`, 2 `partly`.
- **Decided:**
  - The built page is `<git common dir>/wp8.14/gallery/molecular/` (`index.html`, `digest.json`, `shots/`, `cards/`);
    its picks are `<git common dir>/wp8.14/digest/molecular/picks.json`, which the round-3 copy equals.
  - Crop check: `meso-layers` was `partly` because *built* under layer 2 was cut; its region is now
    `[245, 470, 230, 385]`, taking in *built* and Build density, and its hint now says layer 2 shows only its first
    row above the form's edge. `layer-drawn`'s region is now `[493, 150, 455, 680]`, so Residue charge's legend is
    whole. `layers` stays `partly`: layer 2's opacity is below the form's scroll edge at y = 830 in the shot, so no
    region shows it, and the hint already says so. `net-charge-plot`'s cut label is the defect its question asks.
  - Every card's crops and thumbnail were read by eye after the rebuild; none needs another change.
- **Open:** none.
- **Next:** the main session publishes `<git common dir>/wp8.14/gallery/molecular/` (`/np-gui publish` steps 7 and 8;
  round 3, no earlier URL is held) and gives the author the URL. Once the author has marked it, the next helper, on
  Opus 5.5 at high, hands back `MARKS` (`url:` the URL in `<git common dir>/wp8.14/gallery/molecular/url`,
  `topic: molecular`, `round: 3`, `digest: docs/design/molecular/round-3/digest.json`), then follows
  `.claude/skills/np-gui/collect.md` from step 2 with the rows it receives, writing
  `docs/design/reviews/<yyyy-mm-dd>-molecular.md`, and ticks item 23 in
  `docs/plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md`.
