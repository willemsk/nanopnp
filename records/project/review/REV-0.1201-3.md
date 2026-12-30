---
id: REV-0.1201-3
title: A table wider than its view cuts its last visible column through the numbers
area: interface
severity: low
status: deferred
ruling: 'none; older than WP0.1201, found by the review of its screens (RUL-p988-4). Owned by Phase 16, whose work on the views next changes the tables'
---

# REV-0.1201-3: *Residue's charge* reads *2.00* with its last figure cut

Owner: Phase 16, which next changes the views.

In Molecular's *Titratable groups* at 1440 × 900 the table is wider than its view, and the view's edge passes through the
column *Residue's charge (e)*, so that `2.000` and `−1.000` lose their last figure and could be read as other numbers. *Rungs*
cuts the head *Least damping* in the same way. The view's foot already names the columns that are not whole, under *More
columns* (`web/plugins/views/table/`), and the table scrolls sideways.

*Recommendation:* fade the last column that does not stand whole, or leave it out until the table is scrolled, so that no
number is seen in part (WB-120).
