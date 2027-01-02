# WP0.1299 hand-off: ship, the review of the reworded texts

- **Step:** Ship, part 2 (pull request #1302, draft). `np-builder` has reworded the reader's texts; `REVIEW` (medium
  effort) of `5cff224a4...b9841783b` is handed back, then round 2 of the pictures and the ready steps.
- **Done:** `fix: reword the accent texts and the default line (WP0.1299)` (`b9841783b`, landed). The review of
  `0bad8a85f` is under #1302's **Verification**.
- **Measured:** Of the reader's 7 texts, 2 fine and 5 wrong.
- **Decided:** The accent's description compares Amber with Violet ("looks more like the warning colour") rather than
  saying "can be mistaken for", which overstates (the plan's D3). The held text says the choice is used only with
  themes that have no accent colour of their own, which settles finding 4 of `wp0.1299-4.md`. The line under a changed
  field reads "Default: X".
- **Open:** Nothing.
- **Where things are:** `<s>` is `/tmp/claude-0/s/563464425800/scratchpad`. `<s>/round-2/fixed/` holds the 31 shots of
  round 2 on the fixed build, with `index.json`, under the ids of `<s>/round-2/after/` (the shots before the fixes, with
  `review.md`). Should it be gone, copy them from `<git common dir>/np-wp0.1299-measure-4/<file>/shots/`. Round 1's page
  URL is in `<s>/gallery/warm-colours/url`, and its `picks.json` in `records/design/warm-colours/round-1/`.
- **Next:** Record the review's outcome (report link, base and head) under #1302's **Verification**. Then:
  1. `/np-gui publish warm-colours` as round 2 (`PUBLISH`), with the shots of `<s>/round-2/fixed/` (take again the
     `frame-frame-accent-*` shots, whose texts changed). Copy round 1's `picks.json`, set `round` to 2, and set
     `earlier` to the shots that `.claude/scripts/gui/rounds.sh get warm-colours/round-1/shots <dir>` gives, or keep
     `<git common dir>/np-wp0.1299-before/all`. A card on a `frame-frame-*` shot says in its hint that the plot area
     holds a stand-in.
  2. `np-ship/SKILL.md` §4 steps 3 to 6: delete this note, set the plan's **Status** line, record the usage summary in
     the Outcome and **Measured**, read the early run (53256650220 ended `success` on `e46f965e6`) and make both parts
     ready from the bottom up. Part 2's head has had no full CI run; the ready run covers it.
