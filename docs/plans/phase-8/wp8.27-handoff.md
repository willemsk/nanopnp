# WP8.27 hand-off, item 12's marks

**Step.** Implement: items 1 to 11 built and ticked. Item 12, round 1 of the `continuum-physics` digest, is built
under `docs/design/continuum-physics/round-1/` and published at https://claude.ai/artifact/WvJ5NJP1PwwdKgFhrhMHxS
(saved in `<git common dir>/wp8.27/gallery/continuum-physics/url`). Its `verdicts` collection was empty when this
step ran, so the step handed back `MARKS` for the main session to read once the author has marked.

**Done.** `dc86d274 docs: WP8.27 hand-off, item 12's cards` (the round's `picks.json`, `digest.json`, `earlier.json`
and the eight light shots); `docs: WP8.27 hand-off, item 12's marks` (this note).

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

**Next.** The main session gives the author the URL and round 1, and once the author confirms the marks are in, reads
the page's `verdicts` rows for round 1 (`/np-gui collect` step 1) and passes them as JSON to the next helper (Opus 5.5
at high). That helper starts `/np-implement wp 8.27` at item 12's collect, step 2
(`.claude/skills/np-gui/collect.md`), writing `docs/design/reviews/<yyyy-mm-dd>-continuum-physics.md` from those rows
and `docs/design/continuum-physics/round-1/digest.json`; mends what the author asks (`worst-zoom` in
`web/plugins/views/map/`, `label-cut` in the form's stylesheet, `centre-grip`, `set-name-cut`, `set-text` and
`edges-switch` as marked); renders again (`uv run just web` first); ticks item 12; and goes on to the finish
(`finish.md`).
