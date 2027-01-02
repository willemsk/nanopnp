# WP0.1299 hand-off: part 2 built, the ship next

- **Step:** Implement, stretch 4 done (items 11 to 15). Every item of the plan is ticked. Part 2's review is still to run.
- **Done:** `feat: warm neutrals in the logo and the documentation site` (`fdbff9487`), `feat: warm neutrals in the
  documentation's figures and explainers` (`ce26c0e7d`), `docs: take the guide's nine pictures again in the warm
  colours` (`897b35b7c`), `docs: close the round's marks with none` (`7b3afd4f1`), `docs: close WP0.1299's records`
  (`f7c4b3520`), `docs: take the guide's pictures again with part 1's review fixes` (`5e7dc626b`) and this note.
- **Measured:** Code on the built site is 4.54:1 or more in light and 5.42:1 or more in dark, over 110 pages; it was
  4.37:1 at the least before the fix. The figures' term colours are 4.54:1 or more. The tests passed: 16 of the style
  and explainer figure, 53 of `web/tests/explainers/`, 51 static, 22 of the theme colours and 14 records tests.
  `uv run just docs` passed on the final tree.
- **Decided, small choices that the plan left open:**
  - Material's special code colour, an escape in a string, takes `--code-string`.
  - The four pictures of ClyA come from `pore.py`'s project with the prepared model alone, renamed `clya`.
  - The pictures are PNGs of 256 colours from a weighted palette, because a median-cut one turned the green ticks grey
    and the orange dot red.
- **Not carried here:** The pictures were taken from a build with `web/` of part 1's `69969a7e7`, applied and then
  restored. The branch does not hold that commit, so the main session brings part 2 onto part 1's head.
- **Marks:** Round 1 had none when item 14 was built.
- **Open:** Nothing.
- **The pull request files:** `np-pr-title`, `np-pr-base` and `np-pr.md` of part 2 are in
  `$(git rev-parse --git-common-dir)`. Its chain says that part 1 is built; bring its state up to date.
- **Next:** The main session brings this branch onto part 1's head, lands it, opens part 2's draft pull request against
  `plan/warm-colours-accent-setting`, links the stack (`stack.md`, *Linking*) and runs `/np-ship wp 0.1299` for part 2,
  on Sonnet 5.6 at high.
