# WP0.1201 hand-off, implement

- **Step:** Implement, inside item 15 of [the plan](wp0.1201-screen-items.md). The screens' review and the critique are
  settled, and the digest `screen-items`, round 1, is built, checked and handed back as `PUBLISH`.
- **Done:** `6e5fca5` fix: the findings of the screens' review settled (WP0.1201 item 15), and the commit that holds this
  note with the digest's record.
- **Measured:** K1, K2 and `cut` over the 23 states rendered again: nothing fails (`records/design/audit/wp0.1201.json`).
  545 tests of the seven Tier 1 files, 478 component tests, and the browser suite's files for the tree, the frame and five
  suites pass.
- **Decided:** The findings that no fix answers, each in the reviewer's or the critique's words:
  - *Pane heads cut the name:* WB-103 rules the head to one line, with the name whole in its title.
  - *Study's differences cut the key:* WB-84 rules one line with the name whole in a tooltip.
  - *First and Second as heads:* asked on the card `numbers`.
  - *A layer over two lines:* fixed for names up to *Everything, cartoon*; asked on the card `layers`.
  - *The Outline key wraps:* VER-103 (ab) puts the key beside a map limited by its height.
  - *Plot axes and WB-161:* Phase 16 (RUL-p1150-9, REV-p1142-1).
  - *No trace of PDB ID with fetching off:* WB-109 offers the section only once the setting is on.
  - *A table's title 8 px in:* it stands over the first column's words, as WB-86 allows.
  - *A smaller time in deep rows, and the line of an empty Label at the left of a wide form:* as designed (the comments in
    `frame.css`).
  - *A table's last column cut, and a probe's words crossed by contours:* REV-0.1201-3 and REV-0.1201-4, both older.
- **For later items:**
  - Run `uv run just web` to its end before a render, and read its exit: it stops at a format or lint fault and leaves the
    old page in place.
  - Browser tests and renders need
    `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`,
    and `kit.cjs` needs `npm ci` in `.claude/scripts/gui/` once in a worktree.
  - The guide's pictures `workbench-meso.png`, `workbench-study.png` and `workbench-route.png` in `docs/guide/img/` show
    screens from before this package, and no script makes them: item 16 says so or takes them anew.
  - Item 16's changelog also names the served keys `term`, `page`, the tree's `closed` note, the row keys, a line's
    `cased`, a blocked tool's `tip`, and that `none` with an empty `word` draws no mark. `app:settings` takes `search`. A
    folding row draws its actions under its fields.
- **Kept outside the checkout,** all under `<git common dir>/wp0.1201/`:
  - `before/`, the screens from before the package, and `after/`, today's; a folder ending in `-3` replaces the others for
    its states. `after/review.md` and `after/critique.md` are the two replies, unedited.
  - `collect.py` gathers the digest's shots into `digest/{after,before}`; `digest/picks.json` is the source of the twelve
    cards, and `digest/out/` the built page.
  - `<git common dir>/wp8.08/pore-f41b8e14809d`, the pore's built project.
- **Open:** Nothing blocks. The author's marks on the page are awaited.
- **Next:** With the page published and its URL in `<git common dir>/wp0.1201/digest/url`, hand back `MARKS` for
  `screen-items`, round 1, with `records/design/screen-items/round-1/digest.json`. If the prompt already holds the marks,
  follow `.claude/skills/np-gui/collect.md` from step 2 instead: write `records/design/reviews/<date>-screen-items.md`, act on
  each mark, tick item 15, and go on with item 16.
