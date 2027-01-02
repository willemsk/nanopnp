---
id: REV-15.03-2
title: "A box's placeholder is below the contrast of 4.5:1 in the dark theme"
area: interface
severity: low
status: fixed
ruling: 'none; found by the screen review of WP15.03'
---

# REV-15.03-2: placeholders are faint in the dark theme

Owner: the next package that changes the workbench's form styles.

No rule in `web/src/frame/frame.css` sets the colour of a placeholder, so each box takes the browser's own grey. The
screen review of WP15.03 measured #757575 on #1c2027, 3.55:1, under the 4.5:1 of WCAG 1.4.3; in the light theme it is
4.61:1. It holds for every box of the workbench that has a placeholder, and predates WP15.03.

*Recommendation.* Set `::placeholder { color: var(--muted); opacity: 1; }` in the frame's styles, and add a placeholder
to the contrast check of `.claude/scripts/gui/`, which does not measure one.

*Fixed by WP0.1299's item 5:* one rule in `frame.css` sets every placeholder in `--muted`, and `shoot.cjs` measures it.
