# WP0.1299 hand-off: item 9, the round built and awaiting publication

- **Step:** Implement, stretch 3 (items 8 to 10, Sonnet 5.6 at high, D10). Items 1 to 8 are done. Item 9's digest is
  built and handed back as `PUBLISH`; its tick waits for the page.
- **Done:** `fix: measure every screen in the warm colours` (item 8), and `docs: WP0.1299 round 1 of pictures` with this
  note.
- **Measured:** K1 in 557 runs, and K2 and `cut` in 1114 runs each, over 280 states, all met after one fix (a hovered
  quiet button at 1.17:1 light and 1.19:1 dark). Round 1 has 4 *feel* cards and 9 *detail* cards, and its 12 pictures are
  stored as `warm-colours/round-1/shots` on `design-rounds`.
- **Decided:** By the plan, under the author's instruction. A quiet button under the pointer draws a control's edge
  (WB-172's row). The two warning cards take their own verdicts, *keep*, *drop* or *change* for the ochre and *prefer* or
  *reject* for the olive. The picks are the plan's list, so no describer grouped the shots, and the crops were checked by
  eye.
- **Open:** Nothing.
- **Where things are:** `<s>` is the session's scratchpad. The built page is `<s>/gallery/warm-colours/`, and its URL goes
  in `<s>/gallery/warm-colours/url`. Should a later change alter a card's screen, its states files and `run.sh` are in
  `<s>/round/`.
- **This machine:** `nproc` gives 4. Browser tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium`. A fresh worktree
  needs `uv run just web` and `npm ci --prefix .claude/scripts/gui` before a render.
- **Next:** Where the page is published, tick item 9 in the plan. Then item 10: read `.claude/workflow/stack.md` and
  `.claude/workflow/pr.md`, bring the plan's status line up to date, write part 1's `np-pr-title`, `np-pr.md` and
  `np-pr-base` in `$(git rev-parse --git-common-dir)`, with the round's URL under **Verification**, and hand back `DONE`
  with `land: yes`. The pull request is a draft, and states that its review awaits `/np-ship`.
