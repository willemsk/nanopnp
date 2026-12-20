# WP8.14 hand-off, implement item 23 (the digest's marks)

- **Step:** Implement, item 23 (the digest, `/np-gui collect`, topic `molecular`, round 3). The main session has
  published the page (`/np-gui publish` steps 7 and 8); the author has not marked it yet. This step hands back `MARKS`
  (`collect.md` step 1). No package PR is open yet.
- **Done:** this note, `docs: WP8.14 hand-off, item 23's marks`.
- **Measured:** nothing new; the digest has 15 cards (3 feel, 12 detail) covering 7 of 14 shots.
- **Decided:**
  - The page is <https://claude.ai/artifact/53ppUrFpei884e5jR6qJze>; its URL is saved in
    `<git common dir>/wp8.14/gallery/molecular/url`, and the page declares the `db` capability with the `verdicts`
    collection.
  - The round's `picks.json`, `digest.json`, and shots are committed under `docs/design/molecular/round-3/`; the built
    page is `<git common dir>/wp8.14/gallery/molecular/` (`index.html`, `digest.json`, `shots/`, `cards/`).
- **Open:** none.
- **Next:** once the author confirms the marks are in, the main session reads the `verdicts` rows whose `round` is 3
  (`collect.md` step 1) and starts the next helper, on Opus 5.5 at high, with them as JSON. That helper follows
  `.claude/skills/np-gui/collect.md` from step 2: it writes `docs/design/reviews/<yyyy-mm-dd>-molecular.md` (the
  digest table, one row per card in `docs/design/molecular/round-3/digest.json`'s order), acts on every note, pin,
  `drop`, and `change` (steps 3 and 4, rendering again with `/np-gui render` where a fix changes a screen), and ticks
  item 23 in `docs/plans/phase-8/wp8.14-the-structures-layers-and-moleculars-second-pass.md`, committing the record
  with the item.
