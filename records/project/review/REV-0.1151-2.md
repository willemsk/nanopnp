---
id: REV-0.1151-2
title: "Study and Analysis write a run's time in different zones"
area: workbench
severity: low
status: fixed
ruling: 'none; found by the plan of WP0.1151, 28 December 2026. RUL-0.1151-10: ISO format, local with its offset, on both screens. Owned by the package for the screen items (RUL-p1150-18)'
---

# REV-0.1151-2: one run, two times

Owner: the package for the screen items (RUL-0.1151-10; RUL-p1150-18).

Study names a run by its time in the local zone of the computer that serves the page, `Run 2, 28 Dec 15:04`
(`src/nanopnp/gui/web/study.py:_when`). Analysis writes the same run's time in UTC, `2026-12-28 14:04:10 UTC`
(`src/nanopnp/gui/workbench/suites/analysis.py:_time_of`). Outside UTC a user who compares the two screens reads two times
for one run, and Study's carries no zone. WP0.1151 keeps both, because it changes no screen (its plan's D2).

*Recommendation:* one zone for both screens, the reader's local one, with the zone named wherever a time is written in full.

**Ruled** (RUL-0.1151-10, 29 December 2026): both screens write ISO format, local with its offset,
`2026-12-28T15:04:10+01:00`. The owner above builds it, and WP0.1151 does not.

**Fixed** by WP0.1201's item 1. One function, `src/nanopnp/gui/web/when.py:written_at`, writes the time of a run and of a
built stage on every screen, and VER-142 (a) holds the three places that name a run's time to one text.
