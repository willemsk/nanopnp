# WP8.22 hand-off

**Step:** implement, item 10 (the digest): published by the main session; `/np-gui collect` step 1 (reading the
marks) is the main session's, then steps 2 to 5 are the next helper's. Written by Opus 5.5 at low, a `/np-carry`
helper, on the branch whose last push was `930a490`.

**Done:**

- `docs: WP8.22 hand-off, marks asked` (this commit)

**Measured:** none this step. The digest holds 9 cards (1 feel, 8 detail) covering 11 of the 90 shots of the kit's
`frame` and `molecular` renders; the rest fall under `unjudged`.

**Decided:**

- The digest is published at `https://claude.ai/artifact/9q78sd6YbX7ueMXRTU1uny` (topic `frame`, round 3, the `db`
  capability declared); the URL is also saved in `<s>/gallery/frame/url`, where `<s>` is the scratchpad.
- The round's cards, in page order: `feel-undone`; `title-bar` (against round 2); `edit-menu`, whose hint explains the
  study's ✕ (301.25 K outside the 298.15 K fit); `menu-edge-dark`; `undone-notice`, whose hint names the model's name
  breaking at its hyphen; `palette-edit` (Redo listed before Undo, alphabetical); `guard-setting` (the setting's name
  *Ask before resetting or quitting* now that Reset no longer asks); `reset-at-once`; `discard-staged`. Their
  `record` fields and `members` are in `docs/design/frame/round-3/digest.json`.

**Open:** none.

**Next:** The main session gives the author the URL and round 3, waits for the author to confirm the marks are in,
reads the `verdicts` rows with `round` 3 (`.claude/skills/np-gui/collect.md` step 1), and starts the next helper,
Opus 5.5 at high, with the rows as JSON. That helper follows `.claude/skills/np-gui/collect.md` from step 2 over
`docs/design/frame/round-3/digest.json`, writing `docs/design/reviews/2026-12-15-frame.md` (or the day's date); it acts
on each mark (a `change` on `guard-setting` or `palette-edit` is a small fix in `src/nanopnp/gui/web/settings.py` or
`web/src/frame/Palette.tsx`, re-rendered with `uv run just web` first), records the outcome in the plan's Outcomes and
ticks item 10 of `docs/plans/phase-8/wp8.22-undo-and-redo.md`.
