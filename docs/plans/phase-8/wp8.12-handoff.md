# WP8.12 hand-off, item 6's marks recorded and its questions asked

- **Step:** Implement, item 6 (the round). The digest's marks are read (`collect.md` step 1, served by the main
  session) and recorded (step 2) in `docs/design/reviews/2026-12-15-analysis.md`. Item 6's three open questions are
  handed back as `ASK`. Opus 5.5 at high.
- **Done:** This note's commit, which adds the review record.
- **Measured:** 12 cards marked of 12, standing for 17 light shots of 36; 0 pins; 6 notes. The page to try holds
  106 files and 13 MB, of which `plugins/views/molstar/molstar.js` is 5.3 MB and `plugins/views/view-BgZGmIgG.js`
  4.7 MB.
- **Decided:**
  - The round's URL is `https://claude.ai/artifact/8PhPdqGhBwjky4r5cV983r` (round 1, topic `analysis`). The main
    session published it without `try/`, so the three try cards were marked from their shots ("Did not try").
  - Settled by the marks, and built in item 8: *Data* grouped by study (the `kind` grouping and the `grouping` query
    removed); a run's deviations as one line with *Show the 7* (board V4 B); the scrubber, and the choice among
    mirrored, side by side and difference, in both the view's strip and the group's form ("Both!"); the three
    two-run ways kept; layout bar removed.
  - The revolution's change is built in item 9: an opacity per material in the group's form, smooth shading and
    anti-aliased edges with no gaps, and an optional colour for a material the field does not map (grey by default).
    A texture becomes a review item at item 14.
  - Two follow-up chores after the merge, named in the record and to be named in the package's report: the
    materials rule folded into `docs/design/workbench.md` and the GUI reviewer's checklist (RUL-p801-5); and a page to
    try built without the plugins its topic does not use, so the publisher can read each file whole. Item 13's
    digest builds its page to try that way.
- **Open:** The `ASK`'s three questions, verbatim:
  - "You marked both layout B (the tree, the form and one view) and layout tiles (a narrow tree, the form folded and
    four views two by two) as prefer. The plan keeps one layout as the one Analysis opens with and removes the others.
    Which should Analysis open with, and should the other stay one command away? [D3; WB-13, WB-71]"
  - "Layout bar showed each run as a button in a bar above the views; you marked it borrow with the note "Looks
    clumsy." The layout itself is removed. Today the run every view shows is chosen under Data in the tree (Shown
    run). What should Analysis take from the bar? [D3, D11; WB-61]"
  - "With Data grouped by study, as you chose, the tree lists Shown run first, then each study with its runs and
    sweeps. Shown run follows the newest run until you pick one. In a project with several studies, which study
    should Shown run follow? The solved example has one study, so this matters once a project holds two. [D11;
    WB-61]"
- **Next:** With the author's answers, fill in the *Disposition* of `layout-b`, `layout-tiles`, `layout-bar` and
  `grouping` and the paragraph *What is put to the author* in `docs/design/reviews/2026-12-15-analysis.md`, quoting
  each answer, and tick item 6 in `docs/plans/phase-8/wp8.12-the-tree-of-results.md`. Then start item 7: each ruling a
  row from WB-113 in `docs/design/workbench.md`, the next free number, with RUL-8.12-4 onwards in
  `specification/history/wp8.12-the-tree-of-results.md`, amending WB-54, WB-61 and VER-112 where a ruling
  moves them; then `uv run just docs`.
