---
id: REV-0.1127-1
title: "On the documentation's site a keyboard's focus is invisible in the header"
area: documentation
severity: medium
status: deferred
ruling: 'none; found by the screen review of WP0.1127''s part 4, 28 December 2026, in older code (RUL-p988-4). Deferred to the next change of the site''s stylesheets'
---

# REV-0.1127-1: the site's theme misses four accessibility marks

Owner: the next change of `docs/stylesheets/`, or the next `/np-plan project`, whichever comes first.

The screen review of the explainers measured the whole page, so it also measured the theme about them (WCAG 2.2 AA):

| What | Measured | Needed |
|---|---|---|
| The focus ring on the header's logo, repository link and tabs, `#5b3fd6` on `#5b3fd6` | 1.0 | 3 (1.4.11, 2.4.7) |
| The focus ring on the footer's links, on its credit, and in a phone's menu | 2.39, 2.68, 1.29 to 2.83 | 3 |
| The tabs and the breadcrumbs, height | 18.2 px, 16 px | 24 px, or the spacing exception (2.5.8) |
| The entries of the side navigation on a page that shows it, height | 18.2 px | 24 px, or the spacing exception |
| The title of a phone's menu, `#6d6d6d` on `#ededed`, and about the same in the dark theme | 4.42 | 4.5 (1.4.3) |
| In the dark theme the footer has almost no edge against the page: a matter of looks, found by eye | not measured | — |

No focus ring failed in the dark theme. The breadcrumb that stood 8 px right of the title on a page without the side
navigation is mended in `brand.css` (part 5).

A reader who moves by keyboard cannot see where they are in the header.

*Recommendation:* in `docs/stylesheets/brand.css` give `:focus-visible` in `.md-header`, `.md-tabs`, `.md-footer` and the
drawer an outline in the text colour of each, `min-height: 24px` to the tabs' and the breadcrumbs' links, and
`.md-nav__title` the palette's `muted`. Then measure again with `.claude/scripts/gui/shoot.cjs` in both themes, at 1440
and 390 px.
