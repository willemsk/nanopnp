# WP8.22 hand-off

**Step:** implement, item 10 (the digest): `/np-gui publish` steps 1 to 6 and 9 done, round 3 of the `frame` topic
built and committed; publishing it (steps 7 and 8) is the main session's, then the marks. Written by Opus 5.5 at
high, a `/np-carry` helper, on the branch whose last push was `25f1c4a`.

**Done:**

- `docs: WP8.22's digest, round 3 of the frame (WP8.22 item 10)`: `docs/design/frame/round-3/{picks.json,digest.json,shots/}`.
- `docs: WP8.22 hand-off, digest built` (this commit)

**Measured:** 9 cards (1 feel, 8 detail) cover 11 of the 90 shots built from the kit's `frame` and `molecular`
renders; the rest fall under `unjudged`.

**Decided:**

- The topic is `frame`, round 3, its earlier render `docs/design/frame/round-2/shots` (the title bar's before).
- Only the `frame` and `molecular` renders are built: the six suites' shot ids collide (`frame-exposed`, `frame-log`,
  `frame-new-study`), and physics, continuum, meso and study changed on screen only by gaining the Edit menu. Meso's
  outline *Undo* and *Redo* sit below the form's fold in every meso shot, so no card shows them.
- Steps 2 and 6's Haiku describers were not started (a helper has no agent tool): every card's shot, crop and
  thumbnail was read by eye instead, and the light shots of the frame suite looked over for defects.
- The cards: `feel-undone`; `title-bar` (against round 2); `edit-menu`, whose hint explains the study's ✕ (301.25 K
  outside the 298.15 K fit); `menu-edge-dark` (7a2a5e0's fix); `undone-notice`, whose hint names the model's name
  breaking at its hyphen; `palette-edit` (Redo listed before Undo, alphabetical); `guard-setting` (the setting's name
  *Ask before resetting or quitting* now that Reset no longer asks); `reset-at-once`; `discard-staged`.
- The built page is copied to `$(git rev-parse --git-common-dir)/wp8.22/digest/frame/` (`index.html`, `shots/`,
  `cards/`, `digest.json`).

**Open:** none.

**Next:** The main session publishes `$(git rev-parse --git-common-dir)/wp8.22/digest/frame/` per
`.claude/skills/np-gui/publish.md` steps 7 and 8 (republishing to the `frame` topic's page from WP8.20 if its URL is
held; otherwise a new page) and gives the author the URL. Once the author's marks are in, the main session reads them
(`collect.md` step 1) and starts the next helper, Opus 5.5 at high, with the rows: it follows
`.claude/skills/np-gui/collect.md` from step 2 over `docs/design/frame/round-3/digest.json`, acts on each mark (a
`change` on `guard-setting` or `palette-edit` is a small fix in `src/nanopnp/gui/web/settings.py` or
`web/src/frame/Palette.tsx`), records the outcome in the plan's Outcomes and ticks item 10 of
`docs/plans/phase-8/wp8.22-undo-and-redo.md`.
