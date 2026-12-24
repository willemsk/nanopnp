# WP8.15 hand-off, implement: items 8 to 11

- **Step:** Implement, part 2 of 3 closed. Items 8 to 11 are ticked. The main session lands this commit on
  `claude/optimistic-wright-2ey92v-part2`, opens part 2's pull request from `np-pr-title`, `np-pr.md` and
  `np-pr-base`, and links the two parts (`stack.md`, *Linking*).
- **Done:** e6cfe081c `feat: a drawing keeps the objects of what is unchanged and deletes the rest (WP8.15 item 8)`,
  add2ed197 `feat: a grid is drawn as one image, a texel for each cell (WP8.15 item 9)`, abf6e0984 `feat: past eight,
  the graphics view hidden longest gives up its memory until it is shown (WP8.15 item 10)`, and this note's commit.
- **Measured:** In SwiftShader, on this part's tree, not in the audit, since item 12 measures every mark again.
  - Meso's `redraw`: median 108 ms (548 before the package, 295 after part 1), 95th percentile 1,192 ms (1,529, then
    1,345); the molecule beside it 401 ms (788, then 571).
  - Meso's zoom, 95th percentile: 47 ms (66 before); drag 30 ms (30).
  - Continuum's Mesh of 108,052 triangles: C1 0.68 s, its first page 1.54 s (1.05 before); drag 30 ms, zoom 47 ms, both
    as before.
  - The browser's limit, 16 contexts, is `contexts` in [the audit](../../design/audit/wp8.15.json).
- **Decided:** Nothing the plan's *Implementation details* does not hold: see *As built* under items 8 and 10. No
  screen changed, so no digest is due for this part.
- **Open:**
  - The marks of the digest, round 4 of `study`, are not collected. A `change` on one is fixed in part 1.
  - Meso's `redraw` at the 95th percentile, which item 14 gates at 200 ms on the card. About one click in five takes
    1.2 s. A throwaway log of the reads gives the server no part in it: every read ends within 0.2 s of the click. In
    the slow click it shows in full before any other, the molecule's scene arrived before the map's and the marks',
    so it looks as if Mol*'s loading holds the page's thread until the map may draw. That cause is inferred from the
    order of the reads and was not profiled. A card may shorten it; if `redraw` still misses there, profile a slow click
    first.
- **Next:** Branch part 3 from part 2's landed head (`stack.md`, rule 2), as `claude/optimistic-wright-2ey92v-part3`.
  Update the chain in both open descriptions with the number of part 2's pull request. Where the digest's marks have
  come, collect them (`MARKS`, topic `study`, round 4). Then start item 12: look for the trial's fixture under
  `<git common dir>/wp8.01/fixture`, and hand back a `RUN` of `.claude/scripts/gui/fixture.sh` where it is absent.
  A browser run needs `NANOPNP_CHROMIUM=/usr/bin/google-chrome`; `frames.cjs` and `kit.cjs` also need
  `NODE_PATH=/usr/local/lib/node_modules_global`, `kit.cjs` an `npm ci` in `.claude/scripts/gui/`, and `--states` the
  file's path, not its name alone. A run on `big` works on the one build: copy `<git common dir>/wp8.08/big-*` first
  and put it back after. The commit hook reads the tree before a shell call starts, so edit in one call and commit in
  the next.
