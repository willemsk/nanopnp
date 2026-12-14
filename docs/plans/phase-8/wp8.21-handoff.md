# WP8.21 hand-off

**Step:** implement, item 14 (the digest): built and committed, handed back `PUBLISH`; its marks are next. VER-106 (m)
still fails in a whole-file run (task 22), untouched by this step.

**Done:**
- `365c01eb` docs: WP8.21's digest, round 2 of the shared views (WP8.21 item 14): `docs/design/views/round-2/` (`picks.json`, `digest.json`, the cards' shots), the state
  `map-inverted` in `.claude/scripts/gui/gallery/views.states.json`, and item 14's Outcome in the plan.
- This note's commit.

**Measured:**
- The render (`--kit --only k1 --shots`, 20 states, both themes): 2 min 47 s; K1 0 of 40 runs failing.
- The digest: 13 cards (1 feel, 12 change) cover 20 of 41 shots; the rest are dark or the equations, under `unjudged`.

**Decided:**
- The topic is `views`, round 2, republished to round 1's page (`https://claude.ai/artifact/NTbr4tA5KFtyiVPGhUjtmw`,
  WP8.05's plan line 309), as WP8.20 made the frame's round 2; the last note's `docs/design/wp8.21/round-1/` is not used.
- No Haiku describer or crop checker ran: a helper starts no agent, so every light shot and every crop was inspected
  by eye here. Seen and put on cards: the plot's *Table* and *Copy CSV* icons look alike; the narrow properties
  cut the range's numbers off (`-49.969` as `-49.96`); an inverted range also turns the palette to the default and
  draws the map in one colour.
- A plot's legend needs two series, which no gallery chart has, so no legend state was added.
- The saved map's shot is a composite made in the scratchpad (screen crop `[493, 121, 932, 709]` beside the download
  scaled to that size); its sources are kept in `<git common dir>/wp8.21/digest/saved-render/`.

**Open:** none.

**Next:** the main session publishes `<git common dir>/wp8.21/digest/views/` (with `shots/` and `cards/`, no try page)
to the URL in its `url` file as round 2 (`/np-gui publish` steps 7 and 8), and hands the author the URL. Once the marks
are in, the next helper starts at `/np-gui collect` step 2 with the rows (`.claude/skills/np-gui/collect.md`),
topic `views`, round 2, `docs/design/views/round-2/digest.json`; the card `range-inverted` has the verdicts keep,
refuse, swap and change, and its answer may amend WB-111. Then tick item 14. Model: Opus 5.5 at high effort.
