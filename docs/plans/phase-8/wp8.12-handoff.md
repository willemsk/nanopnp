# WP8.12 hand-off, item 18's records and digest built

- **Step:** Implement, item 18 (the records). The records are committed and the round-2 digest is built and
  committed; it is handed back as `PUBLISH`. Item 18 stays unticked until the land passes and the digest is
  published. Opus 5.5 at high.
- **Done:**
  - `7b8460e` docs: WP8.12's records, the changelog, the guide, the review items and the ledger (WP8.12 item 18).
  - `dd3d732` docs: the digest of Analysis as built, round 2 (WP8.12 item 18).
  - this note's commit.
- **Measured:** K1 over `analysis.states.json`'s 12 states, light and dark: 24 runs, 0 failing, no page error, in
  99 s. The digest: 13 cards (3 feel, 10 detail, 4 with today's Analysis beside), 12 of 24 shots covered, the
  dark 12 unjudged; its folder is 2.9 MB. `uv run just docs` and `uv run pytest -m records` (3) pass.
- **Decided:**
  - The digest links no try page: the round-1 page's views plugin was 10.6 MB (Mol* 5.1 MB, a 4.5 MB chunk), so
    leaving out Mol* alone would still not publish. Each behaviour is a detail card of its resulting state.
  - The before render is today's Analysis on the classic `solved` state, shot at 1440 × 900 by a scratch script
    over `render_shell.py`'s `start`, `entry` and `COMPARE_VIEWS` (`/home/user/nanopnp/.git/wp8.12/classic/`);
    the classic comparison maps did not draw within 4 s, so only the explorer is used as a before.
  - REV-8.12-4 (new, WP8.16 recommended) holds item 5's review findings F18, F21 and F25, which only the hand-off
    notes held, and *Cut values*' "-1.024e-16" (`numbers.shown` with no unit).
  - Ledger lines 5-3, 5-8 and 5-12 stay `open` with WP8.12's part marked fixed, since WP8.24 or WP8.28 owns the
    rest; 5-1, 5-4, 5-5 and 5-10 are `fixed`. REV-267 stays `accepted`: its points on today's tiles lapse at WP8.13.
  - Seen, not filed: in the `quantities` state the map group's form shows with no view open, because the state
    resets the layout after an earlier state selected the group on the same server; a state artefact.
  - The phase plan's WP8.12 section and both **Status** lines are left for the finish, after item 19.
- **Open:** None.
- **Next:** The main session lands these commits and publishes
  `/home/user/nanopnp/.git/wp8.12/digest/analysis/round-2/out/` to the round-1 URL as round 2. The next helper then
  ticks item 18 (`docs: tick WP8.12 item 18`) in `docs/plans/phase-8/wp8.12-the-tree-of-results.md`, adds the
  digest's URL to the plan's item 18 Outcome, writes the PR's title and body to `np-pr-title` and `np-pr.md` under
  `$(git rev-parse --git-common-dir)` (`.claude/workflow/finish.md`, *The PR contract*), and hands back `REVIEW`;
  item 19 waits for the author's marks.
