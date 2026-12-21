# WP8.27 hand-off, item 12's cards

**Step.** Implement: items 1 to 11 built and ticked. Item 12, round 1 of the `continuum-physics` digest, is built
and committed under `docs/design/continuum-physics/round-1/`, and is with the main session to publish (`PUBLISH`,
`/np-gui publish` steps 7 and 8).

**Done.** `docs: WP8.27 hand-off, item 12's cards` (this commit), with the round's `picks.json`, `digest.json`,
`earlier.json` and the eight light shots its cards show.

**Measured.**

- `render_workbench.py --kit <r> --states <copy> --json --only k1 --state-ids <ids> --shots <r>/shots` over copies of
  the two states files without their `measures`: Continuum's `mesh-quality`, `region-places`, `mesh-part` and
  `region-domain` in 34 s, K1 0 of 8 runs failing; Physics' `electrolyte`, `electrolyte-own`, `electrolyte-folded`,
  `conditions-solid`, `names` and `exposed` in 36 s, K1 0 of 12 failing; no page error.
- `digest.py build`: 15 cards (3 `feel`, 12 `detail`) over 9 of 20 shots; the dark shots and `frame-exposed-light`
  `unjudged`.

**Decided.**

- The topic is `continuum-physics`, its round 1, one page for both suites. `earlier` is
  `docs/design/continuum-physics/round-1/earlier.json`, an index naming three round-1 shots of `continuum/` and
  `physics/` (the build's `Render` takes one source), so `mesh-parts`, `wall-factor` and `names-unit` show round 1
  beside them.
- Steps 2 and 6 (Haiku describers, crop check) were replaced by my own inspection of every shot and crop, as a
  helper starts no agents (as WP8.26's round 2).
- Cards: `mesh`, `electrolyte-own`, `electrolyte-folded` (feel; the last stands for `frame-electrolyte-light`, the
  same screen under `pnp-ns`); `quality-bars` (D2), `worst-zoom` (D3), `edges-switch` (look 1), `centre-grip` (D4,
  look 4), `domain-values` (D4), `mesh-parts` (D5), `set-name-cut` (D6, look 2), `set-text` (D7, look 3),
  `wall-factor` (D10), `conditions-pick` (D11), `names-unit` (D12), `label-cut`. D8 and D9 are judged on the
  `electrolyte-folded` feel card, D6's adding on `electrolyte-own`'s; D13's one-ended range does not show on a screen.
- `npm ci` in `.claude/scripts/gui/` was needed in this worktree (`axe-core`).
- Two findings came from picking. Neither is mended; the author is asked on its card:
  - `worst-zoom`: Zoom to *Worst element 1* leaves element 1020 (r = 11.3 nm) near the map's left edge; the map
    spans r from 3 to 73 nm, past the reservoir at 30 nm, so the window is not centred on the centroid as D3 says.
    The z axis shows only its 0 tick. The *Zoom to* chooser reads *Choose a place* after the zoom.
  - `label-cut`: Electrolyte's form cuts *Concentration*, *Trans concentration* and *Temperature* by their boxes,
    and Variable names' form cuts the units mol/m³ and A/m² at the table's right edge; the `cut` mark measures
    values, not labels or units.
- Seen, not carded: with an element or a bar picked, only its cells are edged though *Edges* reads on
  (`web/plugins/views/map/draw.ts`, by design); `edges-switch`'s hint says so.

**Open.** None.

**Next.** The main session lands this commit, then publishes `<git common dir>/wp8.27/gallery/continuum-physics/`
(`index.html`, `shots/`, `cards/`, `picks.json`) as round 1 of the `continuum-physics` topic (`/np-gui publish`
steps 7 and 8), saves the URL as `<git common dir>/wp8.27/gallery/continuum-physics/url`, and reads the marks
(`/np-gui collect`). The next helper (Opus 5.5 at high) starts `/np-implement wp 8.27` at item 12's collect with those
rows (`.claude/skills/np-gui/collect.md` step 2), mends what the author asks (`worst-zoom` in
`web/plugins/views/map/`, `label-cut` in the form's stylesheet, `centre-grip`, `set-name-cut`, `set-text` and
`edges-switch` as marked), ticks item 12, and goes on to the finish (`finish.md`).
