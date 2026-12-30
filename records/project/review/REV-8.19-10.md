---
id: REV-8.19-10
title: 'Study''s screens: marks, names and columns'
area: interface
severity: low
status: fixed
ruling: 'none; found by the screen review and the plugin''s critique of WP8.19''s stack at its ship. Deferred to the project''s re-plan by the session carrying WP8.19 on 27 December 2026, under the author''s delegation and open to their change. Placed in the standalone polish package, `/np-plan new the screen items with no owning phase`, at the project re-plan of 28 December 2026 (RUL-p1150-18)'
---

# REV-8.19-10: study's screens: marks, names and columns

*Area:* interface. *Severity:* low. *Found:* WP8.19's ship, on 27 December 2026, in the shots of the stack's screens.
All are older than WP8.19, except that a long list of values now wraps in a narrow box instead of being cut.

- The *bias* box of a sweep is narrow, since the unit, the (i) and the × share its row; the (i) stands far from the name; and it shows `-0.2` with a hyphen where the table shows a minus sign (WB-21).
- A point that builds nothing has an empty *Stages it builds* cell and the state *not queued*.
- *Solves at once: 1, as set in Settings.* is not a link to the setting.
- *Run all not run*, *Combine rows as* and *Stages it builds* are longer than WB-127 asks.
- Number columns are left-aligned, where *Residues* aligns them right.
- A study's map shows ✕ beside a status bar of *0 problems* and gives no reason (WB-40). A tool with nothing to build has no mark on the map and `–` in the tree. Its tool names are links that look like plain text.
- The *Physics* table's heads *Value* and *Set to* stand over rows stacked one under another, and `Grounded side` wraps with half the row free.

*Recommendation:* say a blocked build's reason in its cell, drop the heads of the stacked *Physics* table, and shorten the three names with the design document.

*Carried* (27 December 2026). Deferred to the project's re-plan by the session that carries WP8.19, not by the author, on
the author's delegation, and open to their change. The re-plan holds it next.

**Fixed** by WP0.1201's item 12, all seven points (VER-142 (f), (g), (l) and (o); WB-41, WB-120). A swept list's name, its
(i) and its × stand over the box, which shows U+2212. A point that builds nothing says *nothing new*, and *Solves at once*
links to its setting. The three names are *Run remaining*, *Sweep type* and *Builds*. Columns of numbers are
right-aligned, a blocked tool's mark says why wherever it stands, a tool's name on the map is underlined, and *Physics*
has no heads.
