---
id: REV-0.1127-1
title: "On the documentation's site a keyboard's focus is invisible in the header"
area: documentation
severity: medium
status: fixed
ruling: 'none; found by the screen review of WP0.1127''s part 4, 28 December 2026, in older code (RUL-p988-4). Fixed by the chore of pull request 1142'
---

# REV-0.1127-1: the site's theme misses four accessibility marks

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

*Fixed:* the chore of pull request 1142, in `docs/stylesheets/brand.css`, as recommended. Measured again on the front
page, the guide to meshes and *Equations and current*, in both themes at 1440 and 390 px:

| What | Light | Dark | Needed |
|---|---|---|---|
| The focus ring on the header's logo and repository link, the tabs and the theme's switch, now white and 2 px wide | 6.72 | 8.67 | 3 |
| The focus ring on the footer's links and its credit | 16.1, 18.0 | 17.8, 18.6 | 3 |
| The focus ring in a phone's menu, at the least | 6.72 | 8.17 | 3 |
| The title of a phone's menu | 4.64 | 6.03 | 4.5 |
| The tabs and the breadcrumbs, height | 24 px | 24 px | 24 px |

- The entries of the side navigation stay 18.2 px high. Their centres are at least 26.9 px apart, so they meet the
  spacing exception of 2.5.8.
- The dark footer has a line along its top.
- The search box draws no ring, as before: it shows its focus by opening.
- `shoot.cjs` found one more mark on the same pages: in the light theme, the punctuation and the variables of a code
  block had a contrast just under 4.5. They now take `muted` too, at a contrast of about 5.
