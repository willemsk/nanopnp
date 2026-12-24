# WP8.15 hand-off, implement: items 12 and 13

- **Step:** Implement, part 3 of 3, on `claude/optimistic-wright-2ey92v-part3`. Item 13 is ticked. Item 12 lacks the mark
  `big` alone, which the `RUN` handed back with this note measures, and then item 14's card.
- **Done:** `test: every map's speed in software, measured whole but for the big project (WP8.15 item 12)`, `feat: the
  rebuilt workbench packed for a graphics card, and its pack checked in software (WP8.15 item 13)`, and this note's
  commit. The chain in #1049 and #1050 names both numbers.
- **Measured:** Every short mark is in [the audit](../../design/audit/wp8.15.json) under `after`; each meets its line but
  `redraw`, which software only reports. The slowest first draw on a fresh server is Meso's structure, 3.1 s, so no first
  read passes D8's 5 s and none needs a review item. The dry run of the pack took about 2 minutes: 85 MB, 29 parts, the
  login valid, both measures ran (`<git common dir>/wp8.15/t4/dry.log`).
- **Decided:** Two faults of the kept scripts, in `faults_fixed`. The slow redraw's cause, in the plan under item 2's
  marks. The dry run makes both measures and not `control` alone, so that a project the pack lacks shows here.
- **Open:**
  - Colab reported `Active assignments: 1` at a usage rate of 2.73 units an hour and a balance of 534.89, before this
    package started any session. It is not this package's; it was not looked into or stopped. The author should be told.
  - The marks of the digest, round 4 of `study`, are not collected. A `change` on one is fixed in part 1.
  - The draft release's archive of the trial's fixture is out of date: the solver's keys have moved since nanopnp
    0.8.1.dev4, so `fixture.sh` solves both cases again, about 33 minutes. Nothing was published.
- **Next:** Read the `RUN`'s log, `<git common dir>/wp8.15/run12.log`.
  1. **Item 12:** put `big` of `<git common dir>/wp8.15/big12.json` in place of the audit's `after.study.big`, and bring the
     sentences of `about` on `after.study.big` up to date; keep the present `points.filled_ms`, which this run does not
     measure, and say when it was. Compare each screen with D13's targets (ready 10 s, open 3 s, a change 1 s). For each
     one missed, write `docs/project/review/REV-8.15-<k>.md`, owned by WP8.16; REV-8.15-1 is taken. Tick item 12.
  2. **Item 14:** copy `<git common dir>/wp8.15/t4/wp8.15-t4.json` to `docs/design/audit/`, unless `wp8.15-t4-failed.json`
     lies beside it or its `failed_at` is not null; then fix the route and hand back a second `RUN` (a route that fails
     twice leaves REV-258 open, D10). Then the item's Outcome, REV-258 and the knowledge note. If `redraw` misses on the
     card, put it to the author with the cause that the plan gives.
  3. **Item 15:** the records, then *Finishing* in `np-implement/SKILL.md`, with part 3's pull request on the base
     `claude/optimistic-wright-2ey92v-part2`.
  A browser run needs `NANOPNP_CHROMIUM=/usr/bin/google-chrome` and `NODE_PATH=/usr/local/lib/node_modules_global`;
  `kit.cjs` also needs an `npm ci` in `.claude/scripts/gui/`. `<git common dir>/wp8.15/m12.sh <out> <part>...` runs the
  short marks again, from the worktree its second line names. Run nothing beside a measure.
