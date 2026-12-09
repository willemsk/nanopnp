# Publish a digest for the author's verdicts

`/np-gui publish <topic> [<r>...]`. The author judges a round on one private page of cards, at most 4
**feel** cards, whole screens for the overall look, and at most 12 **change** cards, each one change
that needs the author's decision: a **detail** card, the part of the screen that changed zoomed beside
the same part in the earlier round, or a **try** card, a behaviour taken in steps on the page to try.
Each card asks one plain question. `collect` reads the marks back. One page per topic; a new round
republishes to the same URL.

Whole screens that differ by a few pixels are hard to judge, and a card that names findings by number
is hard to read: the author's words, WP8.04's collect, 7 December 2026 (REV-8.04-9).

## Choose the cards

1. **Group.** `uv run python .claude/scripts/gui/digest.py similar <r>/index.json...` prints the
   groups of light shots whose pictures barely differ. A later render's `index.json` goes after the
   earlier one's and replaces its shots of the same id.
2. **Describe.** Split the light shots into batches of about 14 and start one Haiku sub-agent per
   batch, in one message, with the first brief of `describe.md` beside this file. Each writes JSON
   Lines to `<s>/digest/<topic>/describe/`. The rows are what is visible, not a judgement; check by eye
   any defect you take into a card.
3. **Pick.** One card per change that needs a decision, not one per screen. A change, in this order:
   - each decision of the package a screen shows (the plan's D-rows);
   - each reviewer finding the package fixed, where the fix is visible;
   - each open review item or reviewer question the author can answer from a picture;
   - each describer defect you confirmed;
   - the empty state a new user meets;
   - dark only where dark is the question (a menu's edge).

   A change of look is a detail card, cropped to the part that changed. A change of behaviour, as
   folding, the tree's selection driving the form or the dock, is a try card, where the round has a
   page to try (`render.md`, `--try`); without one, a detail card of the state it ends in. The feel
   cards are the screens the round's look is judged on: the main layout, and another layout or size
   only where it is the question. A screen with no decision gets no card: name its shots in a card's
   `stands_for`, or in `unjudged` with the reason. Look at every pick yourself before you write it.
4. **Write `<s>/digest/<topic>/picks.json`**: `title`, `lede`, `round`, `label` (this round's name,
   as "Round 2, the tree"), `earlier` where any card has a before (`render`, the earlier round's
   `index.json` or its folder of PNGs, from the repository's root or absolute, and `label`),
   `unjudged` (`patterns` and `why`), and `picks`. `verdicts`, the words a card is marked with, is
   `["keep", "drop", "change"]` unless the page or the card gives its own: `["prefer", "borrow",
   "reject"]` for layouts to choose among. Each card has:
   - `id`, within `[A-Za-z0-9._-]`: the verdict's key. `kind`, `feel`, `detail` or `try`. `shot`, the
     shot it shows, or its `id` where that is a shot.
   - `title`, a few words naming the part (*The project tree*), and `question`: one question in the
     author's words, answered by looking (*Is the count of changed values easy to find?*). `hint`,
     optional: what to ignore or where to look. These and a try card's `steps` carry no record's
     identifier, no WB-, REV-, RUL-, D-row, critique or finding number: the build refuses them.
   - `record`: the identifiers the card serves, its decisions, findings, open items and the old pick
     it replaces, which the page folds under *For the record* and `collect` copies.
   - A detail card's `region`: `[x, y, w, h]` in the shot's pixels, or the name of a box its renderer
     recorded (`boxes` in `index.json`: each `data-region`, `dialog`, `menu`, `listbox`, and the parts
     `render_workbench.py` names). `pad`, default 12, widens it. `before`, optional: `shot` in the
     earlier render and its own `region` where the part moved. `diff`, optional, where the two crops
     are of one size and the part kept its place: a picture of the after crop with its new ink in
     magenta and its lost ink in teal.
   - A try card's `link`, the page to try's path beside the page with the state it opens in
     (`try/index.html?layout=a`), and `steps`, each a plain sentence; `shot` and `region`, optional,
     the still it starts from.
   - `stands_for`, optional: shell patterns (`*`, `{a,b}`) for the shots its verdict covers.
   - `live`, optional: the path of an interactive board published beside the page, which the card
     links, for a board whose plots are judged by zooming and turning them. The host has two limits:
     it refuses `%` in a path, and it serves only listed extensions, `.json`, `.txt`, `.js`, `.css`
     and `.html` among them, not `.bin` and not a file without one. A board's every file is named
     within `[A-Za-z0-9._-]`, its binary data as base64 text ending `.b64.txt` (REV-8.01-1).
5. **Build.** `uv run python .claude/scripts/gui/digest.py build <picks.json> <r>/index.json...
   <s>/gallery/<topic>/` writes, into a folder of its own, `index.html`, `digest.json`, each card's
   whole shot under `shots/`, and under `cards/` each crop, its earlier crop, its difference and its
   thumbnail of the whole screen with the part boxed, and removes a crop of a card no longer built.
   It refuses, naming each fault and writing nothing, a shot left to no card and no `unjudged`
   pattern, a shot that failed in its render, a shot or box not in its render, a field not of its
   form, a difference of crops of unlike size, an identifier in the author's text, and more than 4
   feel or 12 detail and try cards.
6. **Check the crops.** Start one Haiku sub-agent per batch of about 12 detail cards, in one message,
   with the second brief of `describe.md`. Where a row says the crop does not show what its question
   asks, or its `changed` names another change, move the region and build again. Then look at each
   card's crops and its thumbnail yourself.

## Publish

7. Load the `artifact-capabilities` skill and the page guidance (`artifact-design`, or the Artifact
   tool's `quickstart`). Publish `index.html` with `shots/` and `cards/` through `files`, and with the
   page to try under `try/` where a card links it, and the `db` capability. Each mark saves at once to
   the `verdicts` collection, keyed by the card's id, with the fields `verdict`, `note`, `pins` and
   `round`; a pin is `{x, y, note}`, `x` and `y` in the card's shot's pixels.
   A helper of `/np-carry` has no artifact tool: it does step 9, commits, and hands back `PUBLISH`
   here, and the main session does steps 7 and 8 (`.claude/workflow/helper.md`; RUL-8.06-4).
8. The first time, record the URL in `<s>/gallery/<topic>/url`; a later round passes it as `url`
   and bumps `round`. Print the URL. `/np-ship` puts it under the PR's **Verification**.
9. Commit the round's `picks.json`, `digest.json` and the shots its cards show under
   `docs/design/<topic>/round-<n>/`: the next round's `earlier` reads them there once the scratchpad
   is gone.

The full set, one card per shot, is built only when the author asks for it: `"full": true` in the
picks lifts the caps. Mockups, concept boards and choice panels are few enough to publish whole, one
feel card each, under `full`: with the verdicts `fine` or `change` for a mockup, `prefer`, `borrow`
or `reject` for a concept board, and `A`, `B`, `either` or `neither` for a choice panel, its two
variants side by side.

The worked example is WP8.04's first round rebuilt as cards: `docs/design/frame/round-1/cards/`,
its before the trial's render in `docs/design/trial/renders/`.
