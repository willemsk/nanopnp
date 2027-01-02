# WP0.1299 hand-off: ship, the screen fixes at review

- **Step:** Ship, part 2 (pull request #1302, draft). Both parts are reviewed. The screen review of round 2 has run and
  `np-builder` has fixed its findings. This hand-back is a `REVIEW` of that diff alone. Round 2 of the pictures is left.
- **Done:** `da73f2291 fix: close the screen review's findings in the warm look`, `83a0a1dac docs: take the guide's
  pictures again after the screen review`, and this note. The push gate and the documentation build passed on
  `3e43d772e`.
- **Measured:** The builder ran 364 component tests in 13 files, 121 tier 1 GUI tests, 14 browser tests and 14 records
  tests, all passing. Its K2 and `cut` showed no fault in six states.
- **Decided:** Screen findings 1 to 5 and 7 and doubts a to d are fixed; e to g stay (e and f are settled by the
  knowledge note, g is Mol*'s own border). In d, the choice `85 mm` stays Inter. A cut properties head takes the plan's
  0.875rem; longer names stay cut, whole in the tooltip. The accent text is now "Set by your theme. This choice applies
  to themes without an accent." The settings default line reads "Default Follow the system", a little awkward without a
  colon.
- **Open:** Nothing.
- **Not checked by the builder:** K1, the other states of the nine files, and the dark focus ring beyond its computed
  style.
- **Where things are:** `<s>` is `/tmp/claude-0/s/563464425800/scratchpad`. The screen review is
  `<s>/round-2/after/review.md`, the shots are beside it, and `<s>/round-2/run.sh` renders again. The builder's renders
  are in `<s>/fixes/`. Round 1's page URL is in `<s>/gallery/warm-colours/url`, and its `picks.json` in
  `records/design/warm-colours/round-1/`.
- **Next:** With the reviewer's reply (have any open finding handled as `np-ship/SKILL.md` §4 says):
  1. Render again with `<s>/round-2/run.sh`. Take K1, K2 and `cut` again on the fixed build (`RUN`), because the head
     and the tables change layout.
  2. Hand back `WORKER` for `gui-reader` (`np-gui/review.md` step 4) on the accent setting's texts, including the new
     one above and the default line. No record shows that it has read them.
  3. `/np-gui publish warm-colours` as round 2 (`PUBLISH`): copy round 1's `picks.json`, set `round` to 2, and set
     `earlier` to the shots that `.claude/scripts/gui/rounds.sh get warm-colours/round-1/shots <dir>` gives, or keep
     `<git common dir>/np-wp0.1299-before/all`. A card on a `frame-frame-*` shot says in its hint that the plot area
     holds a stand-in.
  4. `np-ship/SKILL.md` §4 steps 3 to 6: delete this note, set the plan's **Status** line, record the usage summary in
     the Outcome and **Measured**, read the early run (53256650220 ended `success` on `e46f965e6`) and make both parts
     ready from the bottom up. Part 2's head has had no full CI run; the ready run covers it.
