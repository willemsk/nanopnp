# WP8.20 hand-off

**Step:** implement, finished: item 15's marks collected and applied (`/np-gui collect` steps 2 to 5), the finish
(`.claude/skills/np-implement/finish.md`) done. The PR is not yet open: its title and body are in
`<git common dir>/np-pr-title` and `<git common dir>/np-pr.md` for the main session to open after the land.

**Done:**
- `da06934 feat: WP8.20 the digest's marks, panes grown on wide screens`: the review record
  `docs/design/reviews/2026-12-14-frame.md`; the panes grow above 1440 px (`App.tsx`, `drawnWidths`); `--tree-indent`
  12 px (`docs/design/tokens.css`); a form note's long word wraps (`frame.css`, `.np-FormNoteBody`); the new (q) test
  at 2560 px; the drawer's test waits for the drawer to come to rest; WB-103, REV-8.10-2, the changelog and the
  criteria note amended; item 15 ticked.
- The finish's commit, `docs: WP8.20 hand-off, finish`: both Status lines, the delivered summary, the phase plan's
  line, `current.md`, and this note.

**Measured:**
- At 2560 × 1440: tree 334 px, properties 409 px, view area 1,757 px (`kit.cjs`'s `view_area`).
- K1 0 of 10 runs failing over `conditions-2560`, `layout-a`, `palette`, `problems`, `rail-folded`.
- `test_gui_frame.py`: 66 passed with the browser required (`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`;
  Playwright's own headless shell 1255 is absent here). The drawer test failed 1 in 4 runs at the base `3863fce`
  (229.99998 against 230); 5 of 5 pass after the wait.
- A level-2 tree label has 59 px at 188 px, in place of 51.

**Decided:**
- Growth is added, not scaled: drawn = min(greatest, kept + (width − 1440) × default / 1440), so a drag still tracks
  the pointer and the kept size stays as saved; nothing changes at or below 1440 px.
- The indent changed on the token, so the palette's groups move in step with the tree (12 px).
- The `refused` card's defect, kept by the author with no note, was fixed as a small fault (§8.2.58 BH1).
- No note states a rule beyond its screen, so no follow-up chore (RUL-p801-5).
- The next tag on merge, if WP8.20 merges next: `v0.9.0-alpha.10`.

**Open:** none.

**Next:** the main session lands, then opens the PR with `gh api repos/{owner}/{repo}/pulls -f title="$(cat <git
common dir>/np-pr-title)" -f head=<the package's branch> -f base=main -F body=@<git common dir>/np-pr.md`, and starts
`/np-ship wp 8.20` (Sonnet 5.5 at medium effort) on that PR.
