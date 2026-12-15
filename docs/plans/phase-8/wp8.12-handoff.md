# WP8.12 hand-off, item 5's states and drawn boards

- **Step:** Implement, item 5 (the boards): the states and the drawn boards are written and rendered; `/np-gui
  review` is handed back as `WORKER` (a `gui-reviewer`); its findings, the page to try and `publish` remain. Opus 5.5
  at high.
- **Done:**
  - `bcc9e7e` chore: Analysis's states and drawn boards for the design round (WP8.12 item 5, part 1).
- **Measured:** K1 over `analysis.states.json`'s 13 states, light and dark: 26 runs, 0 failing, in 70 s (three
  servers). The view area is 962 px wide under `b` and `bar` at 1440 × 900, 1224 px under `tiles`; 1757 and 2198 px at
  2560 × 1440.
- **Decided:**
  - The renders are kept in `/home/user/nanopnp/.git/wp8.12/render-1/`: `frame/` (the kit's 26 shots and
    `index.json`, ids `frame-<state>-<scheme>`), `concepts/` (the drawn boards' 10 shots, ids
    `concepts-analysis-<board>-1440-<scheme>`), `kit-k1.json` and `change.diff` (`origin/main...HEAD`). Reproduce
    with `render_workbench.py --kit <r> --states .claude/scripts/gui/analysis.states.json --only k1 --shots <r>/shots
    --json`, and the boards with `shoot.cjs` over `file://` entries of `docs/design/concepts/analysis/[vw]*.html` at
    1440 × 900, `wait_ms` 3000 and no `expand`.
  - The drawn boards are concept boards in `docs/design/concepts/analysis/` on the tree round's 2WCD data
    (`../tree/data.js`, `draw.js`): W1 Wireframe B whole, *later* marking streamlines, Experimental, export and *Copy
    Python* (WP8.24, WP8.25) and *Inspect diff* (WP8.28); V1 the revolution; V2 the scrubber in the strip (A) or the
    settings (B); V3 mirrored, side by side and difference; V4 the deviations as built (A) or one line (B). No board
    shows a number the library did not compute.
  - A run's deviations are shot live too (`b-run`), so V4 asks only where they stand.
  - `b-comparison` shows the refusal *tube-bias compares two runs. Its map is drawn as a pair or a difference.* until
    item 8: it goes under the digest's `unjudged`, V3 standing for it.
  - Seen and left to the round: under `tiles` the 160 px tree breaks words mid-word (*Sho wn run*); a Data node selected
    under `b` leaves the view area empty.
- **Open:** None.
- **Next:** The main session's `gui-reviewer` reply arrives in the prompt. Save it unedited to
  `/home/user/nanopnp/.git/wp8.12/render-1/review.md`, resolve each finding as `review.md` step 3 says (fix small ones,
  re-render the states touched), and skip the `impeccable` critique where the host lacks it. Then build the page to
  try: `render_workbench.py --try` walks only `frame.states.json`'s layouts, so give it `--states` to freeze the reads
  of `analysis.states.json`'s states, each page at its `query`. Then `/np-gui publish analysis` steps 1 to 6 and 9
  (`.claude/skills/np-gui/publish.md`): feel cards for the three layouts at 1440 (`frame-b-map`, `frame-tiles`,
  `frame-bar`) and the drawn W1, prefer/borrow/reject; detail cards for the grouping (`b-study` against `b-map`), the
  deviations (V4 with `b-run`), the scrubber (V2), the two runs (V3), the revolution (V1); commit, and hand back
  `PUBLISH`.
