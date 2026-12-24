# WP8.15 hand-off, implement: items 6a to 6g

- **Step:** Implement, part 1 of 3. Items 6a to 6g are ticked. The author's answer on *Points* is next, then item 7,
  whose `bytes` mark is measured, and which closes the part.
- **Done:** d81a914cd `docs: the slow causes of the big project (WP8.15 item 6a)`; 6033a8812 (6b); 5dfdd3caa (6c);
  6312390e4 (6d); 7c200e7b8 (6f); 4dd50c5e0 (6e); dbf9b99a7, 74ee21099 and the commit `feat: a write's looks at the
  files take their turn` (6g); and this note's commit, with the marks after.
- **Measured:** [The audit](../../design/audit/wp8.15.json), `after`, and the plan's *Grounding* under *D13* hold
  `big` after the fixes and `bytes` of the three small projects, every step met. First draws there are no slower: C1's median
  661 ms (1,052 before) on 108,052 triangles, 707 (1,181) on Meso's `pore`, 268 (429) on Analysis. The turn's gain:
  one selection's seven reads, 7.2 s together before, 2.0 s after.
- **Decided:**
  - `big` was served in place and put back byte for byte, its seed 7. A copy that restores it is not kept: a helper
    that serves it again copies it first, since each page writes its layout into the project file.
  - `frames.cjs` counted a probe's step as missed because the step reads no arrays, which is what criterion 16 asks
    of it. A step that must leave the scene alone now counts where a read of its suite answered it.
  - A run whose models' files stand as it recorded them is no longer refused where its case alone does not read.
  - RUL-8.15-4's record gives the confirmation of the targets as the carrying session relayed it; the context given
    to this helper marked those words as of unestablished author.
  - `Follow.poll` and the queue's tick take no turn, so that a solve's progress never waits.
- **Open:** One question handed back, on *Points*, quoted here: "Points still takes about 27 s to open on a planned
  sample of 5,000 points, and as long to answer a typed seed. Should its rows appear before what each point builds is
  worked out?" With "Rows first, the forecast after", "Leave it to the polish package" and "Work the forecast out only
  when asked".
- **Next:** Read the answer. If rows come first: add item 6h to the plan (`sweep/plan.py`, `gui/web/study.py`,
  `gui/workbench/suites/study.py`, VER-124 (r)): `build_plan` without its resolve took about 1 s of 10 s, so the rows,
  waves and starts are given from it, the plan and its forecast are worked out by `Opened.later` as `Outdated` does
  its answers, a topic named once they are, and the column and the form say that they are being worked out; a screen
  changes, so read `screens.md` first. If it is left: write `docs/project/review/REV-8.15-1.md`, owned by WP8.16, with
  the cause and the numbers of *D13*. Then item 7: `frames.cjs --marks bytes` is written under `after`, so write
  `np-pr-title`, `np-pr.md` and no `np-pr-base` for part 1, tick it and hand back `DONE` with `land: yes`.
  A browser run needs `NANOPNP_CHROMIUM=/usr/bin/google-chrome`, and `NODE_PATH=/usr/local/lib/node_modules_global`
  for `frames.cjs`. The commit hook reads the tree before a shell call starts, so edit in one call and commit in the
  next.
