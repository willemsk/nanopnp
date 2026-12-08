# WP8.05 hand-off

## Step

Implement, item 10: the verdicts are collected and recorded; the one `change` card's three asks are put to the author
as the round's first call. Item 10 stays unticked until each ask is acted on.

## Done

- `c0be031` docs: the digest's page of WP8.05, round 1 (WP8.05 item 9). Item 9 ticked, the URL in its Outcome; the
  URL also in `/home/user/nanopnp/.git/wp8.05/gallery/views/url` (publish.md step 8).
- This note's commit, `docs: WP8.05 hand-off, item 10's first call`, with the record
  `docs/design/reviews/2026-12-08-views.md`.

## Measured

- Verdicts, round 1: 10 of 10 cards marked, standing for 29 of 29 shots; 9 `keep` with no note, 1 `change`
  (`clip-vertex`), 0 pins, 0 comment threads.
- `@salusoft89/planegcs` 1.3.0, 5 October 2026, LGPL-2.0-or-later, 865,993 bytes unpacked (npm registry).
  `lucide-static` 1.89.0, ISC; `@tabler/icons` 3.56.0, MIT (npm registry, 8 December 2026).

## Decided

- The rubber band needs no solver: the gallery's outline (`gallery.py:outline`, a `polygon` layer over
  `self.vertices`) moves each corner alone. Today `furniture.ts:drawMarks` moves only the handle square while
  dragging; the edges are the vtk-drawn `edited` layer, redrawn after the write. `Vertices` in `scenes.py` and
  `scenes.d.ts` carries no order or closure; the edges' preview needs one (as `closed: bool = True`, the points in
  order), an addition to the interface, version 0, for `CHANGELOG.md`.
- The four pan buttons stand for WCAG 2.2 2.5.7 (`view.ts:273`); a one-button design keeps a single-click way.
- The strip is `chrome.ts:strip`, shared by the four views; labels in `map/view.ts:269-281`,
  `molecule/view.ts:272-278`, `plot/view.ts:341`. Buttons name themselves by `title` today.

## Open

The round's first call, verbatim as handed back:

1. Edges drag: "You asked that an outline's lines follow its corner while you drag it. …" Options: "Edges follow now,
   solver later (Recommended)", "Edges follow, and a solver now", "Leave as it is".
2. Strip icons: "You asked for the buttons above each view to be icons, …" Options: "Lucide's icons
   (Recommended)", "Tabler's icons", "Drawn by hand, as the frame's".
3. Pan mode: "You asked to reduce the four pan buttons to one pan mode. …" Options: "Pan mode; a click centres
   there (Recommended)", "One Pan button opening four arrows", "Keep four, as small arrows".

## Next

With the answers in the prompt:

1. Record them in `docs/design/reviews/2026-12-08-views.md`, in the author's words, as
   `2026-12-07-wp8.04-frame.md` does, and write `clip-vertex`'s disposition. A solver deferred, or any ask that
   outlives the session, is a `docs/project/review/REV-8.05-<k>.md` item with the package named.
2. Build each answer in `web/plugins/views/` (`chrome.ts`, `map/view.ts`, `map/furniture.ts`, `map/map.css`,
   the molecule's and the plot's strips), `scenes.py` and `scenes.d.ts` where `Vertices` changes, `CHANGELOG.md`;
   the gallery's states and checks in `.claude/scripts/gui/gallery/views.states.json` where a button's id changes.
   Run `uv run just web` and `uv run pytest tests/tier1/test_gui_views_map.py tests/tier1/test_gui_views_others.py
   tests/tier1/test_gui_views_linked.py`.
3. Render again and look (collect.md step 4): `clips.py` for `vertex-dragged` and `map-panned`, and the stills of
   the strips; K1 to K3 on the strip (`render_workbench.py --kit`), as item 8's Outcome names.
4. Tick item 10, commit with the record, then `.claude/skills/np-implement/finish.md`: Status lines,
   `docs/plans/phase-8/current.md`, and the PR, `feat: WP8.05 — the shared views`, by
   `gh api repos/willemsk/nanopnp/pulls`.
