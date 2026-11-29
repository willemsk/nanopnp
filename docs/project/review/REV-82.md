---
id: REV-82
title: The push gate takes over 9 minutes against its 5-minute budget
area: performance
severity: medium
status: fixed
ruling: '[WP43](../../plans/phase-4/wp43-development-loop.md)'
---

# REV-82 — The push gate takes over 9 minutes against its 5-minute budget

*Area:* performance. *Severity:* medium. *Found:* [WP43](../../plans/phase-4/wp43-development-loop.md) item 10.

**Measured.** `gate.sh run` on tree `4d9c306` (2,213 tests, the development selection under branch
coverage and the `extended` walks without it, 4 cores, a quiet machine) took 555 s against
§8.2.10 J7's 300 s, beyond the 450 s its 50 % margin allows. WP43 D9 predicted the miss at 6.5 to
8 minutes: example 07's walk alone takes 421 to 477 s and cannot be shortened by the four ways of
§7.6's runtime NOTE without breaking its headroom rule. A follow-up after a pass is bounded below by
the same walk whenever the change reaches a process-starting test (REV-80).

**Fixed.** The author's ruling (J7), taken on the recommendation: `push_gate_s` is 600 s, the measured floor with room for example 07's walk (§8.2.10 J7 amended; VER-73; `.github/budgets.yaml`). The gate still logs the time and never fails on it. Splitting the walk stays open as a way to a lower figure.
