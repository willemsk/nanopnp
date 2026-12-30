---
id: REV-0.1202-6
title: WP15.03's plan says that WP0.1202 changes App.tsx, which it does not
area: documentation
severity: low
status: fixed
ruling: none; found by WP0.1202's ship review, 30 December 2026, in a plan that the package did not change
---

# REV-0.1202-6: a change to `App.tsx` that never landed

[WP15.03's plan](../../plans/phase-15/wp15.03-the-servers-solves.md), under *Dependencies*, says that WP0.1202 changes
`web/src/frame/App.tsx`, so that its part 2 rebases where it merges later. Only the trial's discarded patch changed that file,
and WP0.1202 leaves nothing under `web/`. Part 2 still rebases on WP0.1201, which the same sentence names. It is finding 1 of
[the review](../../code_reviews/wp0.1202-2.md).

*Recommendation:* drop the clause on WP0.1202 when WP15.03 is built.

**Fixed** on 30 December 2026, by WP15.03's item 23. The plan's *Dependencies* now name WP0.1201 alone as changing
`web/src/frame/App.tsx`.
