---
type: Ruling Record
title: "8.2 p782: The design digest as cards, agreed 7 December 2026"
description: "Records the author's ruling at the chore of pull request 782: a render goes to the author as a page of at most 4 feel cards and 12 change cards, each a detail card zoomed beside the earlier round's crop or a try card on the page to try, each asking one plain question with its identifiers folded, the note first and pins on the picture; the recorded clip is left as REV-p782-1."
---

#### 8.2 p782: The design digest as cards, agreed 7 December 2026

The author's ruling on 7 December 2026, given at `/np-chore` on branch
`claude/np-gui-digest-rework-6ipgif`, on REV-8.04-9. The author's statement, from WP8.04's collect:
"all screens are highly similar and the descriptive text typically somewhat cryptic, so it is
difficult to judge. Maybe for general feel we still keep the full screen ones, but for detail we use
zoom ins? I feel like this procedure is not the most efficient for me to judge changes and give
direction." The command set six items in order and had the first three built in any case: feel and
detail cards, the earlier round's crop beside the new one, and one plain question per card with the
identifiers folded. Asked, with items 1 to 3 estimated at about 5½ agent hours, over the author's
4-hour line, "Which of items 4 to 6 should go in this chore now? Anything left out becomes an open
review item for a later chore", and offered "6: fewer cards, capped", "4: note first, pin a note on
the picture" and "5a: behaviour cards that link the page to try", each recommended, and "5b: behaviour
as a recorded clip", the author chose the three recommended. Asked whether the chore is built in lanes
where they pay, the author chose that, and the split was judged serial (RUL-p722-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p782-1 | **A render goes to the author as cards.** A digest holds at most 4 **feel** cards, whole screens for the overall look, and at most 12 change cards, one per change that needs the author's decision, not one per screen: a **detail** card, the part of the screen that changed zoomed, its box drawn on a thumbnail of the whole screen and the same part of the earlier round's render beside it, with an optional picture of the difference; or a **try** card, a behaviour as folding or the tree driving the form, taken in steps on the page to try. Each card asks one plain question in the author's words. Its record's identifiers, decisions, findings and open items, are folded under it and `collect` copies them; the build refuses them in the text the author reads. The note comes first on each card, and the author may pin a note on a spot of the picture, kept with its x and y | `digest.py` builds the cards from a `picks.json`, crops a region given in pixels or by a box the renderer recorded, and refuses more than 4 feel or 12 change cards unless the author asks for the full set. A second Haiku brief checks that each crop shows what its question asks. A card's verdict holds for the shots it stands for; the verdict words per kind, the `verdicts` collection keyed by the card's id with its round, and the gallery's privacy stand. The recorded clip of a behaviour is not built: REV-p782-1 owns it. RUL-P8.3-5's digest of at most 20 picks becomes a digest of cards, each move's screen beside today's | §8.4.4's `/np-gui` rule; `.claude/skills/np-gui/` (`publish.md`, `describe.md`, `collect.md`, `render.md`); RUL-P8.3-5's digest form, at this chore |
