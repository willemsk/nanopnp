---
id: REV-8.15-1
title: Points opens in 27 s on a sample of 5,000 points
area: interface
severity: low
status: fixed
ruling: RUL-8.15-4
---

# REV-8.15-1: *Points* opens in 27 s on a sample of 5,000 points

*Area:* interface. *Severity:* low. *Found:* WP8.15's item 6f, while the big project's slow causes were fixed
([the plan](../../plans/phase-8/wp8.15-the-performance-package.md), *Grounding*, D13).

*Points* and Sweep's form answered only once every point of the sweep was checked, resolved and keyed against the
store, 21 s of work for a new sample of 5,000 points. The table opened after 27 to 28 s and a typed seed was answered
after 27 s, where the targets of RUL-8.15-4 are 3 s and 1 s. Listing the points takes 0.2 s of that.

*Recommendation:* show the rows first and what each point builds after, leave the item to WP8.16, or work the forecast
out only when asked; the first was recommended. Taken by the carrying session under the author's delegation of
23 December 2026: "If there are clear speeds gains to be had that fall within the scope of this package, by all means
implement them. Use your best judgement on what a realistic and useable speed should be." The author was away and did
not pick it.

*Fixed (WP8.15 item 6h):* the rows, their waves and their starts are drawn from the sweep's outline, and the check and
the forecast are worked out behind the read, which names a topic once each is known. Until then the table says *not
known yet* for each point and *Run sweep* and *Write cluster script* are held (VER-124 (r)).

*The author's mark* (24 December 2026, round 4 of the digest `study`;
[the verdicts](../../design/reviews/2026-12-24-study.md)): the card `waiting` showed the table's rows with what each
point builds not yet known, said that the author was away when this was chosen, and asked "Would you rather have this
than an empty table for half a minute?" The author marked it `keep`, with no note, so the recommendation stands as the
author's own choice. The card did not offer "Work the forecast out only when asked".
