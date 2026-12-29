---
id: REV-0.1151-3
title: "Three measurement phases of the workbench's render kit are run by nothing"
area: tooling
severity: low
status: open
ruling: 'none; found by the review of part 1 of WP0.1151 (finding 5), 29 December 2026. RUL-0.1151-11: they go; WP0.1151''s item 54'
---

# REV-0.1151-3: `kit.cjs` keeps three phases that nothing runs

Owner: WP0.1151, item 54 (RUL-0.1151-11).

`.claude/scripts/gui/kit.cjs` has four phases. `render_workbench.py --kit` runs `frame`. No script runs the other three,
`base`, `full` and `failcheck`: they measure the page of WP8.01's trial, which the repository no longer holds, and the script's
header says so. WP0.1151 removed the code that nothing uses but kept these, because its plan keeps the file whole and
[its review](../../code_reviews/wp0.1151-2.md) left the choice to the author.

*Recommendation:* a chore of its own. It would remove about 400 lines, some of them shared with the `frame` phase, so it needs a
run of the kit in a browser that gives the same marks before and after.

**Ruled** (RUL-0.1151-11, 29 December 2026): the three phases go. WP0.1151's part 10 does it (item 54).
