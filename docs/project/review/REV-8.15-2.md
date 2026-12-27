---
id: REV-8.15-2
title: One change in twenty on the project map of a big project takes just over 1 s
area: interface
severity: low
status: fixed
ruling: RUL-8.15-4; owned by Phase 8, for WP8.16; changed in WP8.16 and to be measured again by WP8.19
---

# REV-8.15-2: one change in twenty on the project map of a big project takes just over 1 s

*Area:* interface. *Severity:* low. *Found:* WP8.15's item 12, in the big project's measures
([the audit](../../design/audit/wp8.15.json), `after.study.big`).

On the project of 1,000 solved points and 50 studies, a study selected on the project map is drawn as selected after
895 ms at the median and 1,063 ms at the 95th percentile of 20 changes, where RUL-8.15-4's target is 1 s. Every other
target is met at both. The target gates nothing.

*Cause:* served reads work one at a time, and a view's read goes before the waiting reads of the whole project, but not
before one that has begun (WP8.15's item 6g). A selection asks for the map, the problems, the tree and the marks at
once. The map's own read takes about 0.35 s. Timed again on 24 December 2026, read by read, the map was drawn after
0.53 to 0.65 s where its read worked first, after 0.73 to 0.96 s where the tree's or the problems' had begun, and after
1.01 and 1.03 s where the marks' had, which take about 0.43 s.

*Recommendation:* let the read of the marks make way for a view's read between two runs, as a sweep's plan does before
each point (`src/nanopnp/gui/web/turn.py`), or ask for the reads of the whole project only once the views' reads are
answered.

**Changed** by WP8.16 (item 15), not measured. A read of the whole project now waits up to 50 ms for a view's read to
come, so that the view's goes first (`Turn.taken(last=True)`; VER-124 (p)). One that has begun still runs to its end.
WP8.19, the close, runs the mark `big` again and settles this item by its number.

**Fixed** (WP8.19's item 51, 27 December 2026; [the audit](../../design/audit/wp8.19.json), `study-big`). The mark `big`
was run again at `633ae41`, alone on the machine, in software, on the project of 1,000 solved points and 50 studies. Over
20 changes, a study selected on the project map is drawn as selected after 544 ms at the median and 595 ms at the 95th
percentile, within RUL-8.15-4's 1 s. Every other target of the mark is met at both too.
