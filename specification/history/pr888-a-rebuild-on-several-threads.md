---
type: Ruling Record
title: "8.2 p888: A rebuild on several threads, agreed 16 December 2026"
description: "Records the author's ruling at the chore of pull request 888: a solve's threaded assembly agrees with the serial one at rounding and not bit for bit, and it is kept; a reproduction compares a route agreement's relative difference by how far it moved, not relative to itself."
---

#### 8.2 p888: A rebuild on several threads, agreed 16 December 2026

The author's statement on 16 December 2026, given to `/np-chore` on branch `claude/peaceful-meitner-qp5wji`, asked to
fix the test that fails unless one thread runs: `tests/tier1/test_project.py`'s
`test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record`, recorded as REV-p855-1. It asked whether the test
or the library is wrong, and for the choice to be put to the author if the answer changes what a clause promises.

The chore measured on `main` at `b0ccf80`, on four cores. Unpinned, the test failed twice: the rebuild's
`route_agreement.relative_difference`, about `1.99e-10`, moved by `7.9e-6` and `1.6e-5` of itself against the tolerance of
`1e-6`; pinned to one thread it passed twice. Three solves of the charged tube in one process, with every OpenBLAS pool
held to one thread at run time, still differed; with only the solve's task manager held to one thread they were bit
identical. The first Newton step of two such solves started from a bit-identical state and assembled a different Jacobian
and residual. The currents came back to about `1e-15` and the fields' norms in their last digits, with the same 83
Newton steps. QR-07's NOTE on threads said the threaded assembly writes the serial one's Jacobian and residual, and
RUL-7.16-3 reverts the threading where it misses its mark. The chore put one question to the author with
`AskUserQuestion`, with each option's consequences and a preview: compare the route agreement as a gap (*the
recommendation*), build the equations serially, or pin the test alone. The author took the recommendation.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p888-1 | **A reproduction compares a route agreement's relative difference by how far it moved, and the threaded assembly is kept though it agrees with the serial one at rounding alone.** Asked how to fix a rebuild that fails on several threads, the author chose "Compare it as a gap (Recommended)" over "Build the equations serially" and "Pin the test to one thread" | `compare` in `api/reproduce.py` holds `route_agreement.relative_difference` to `\|Δ\| ≤` the tolerance, and every other scalar relative to itself, as before. QR-07's NOTE says the threaded assembly agrees at rounding, not bit for bit, so a result's last digits move with the thread count and between threaded runs. The rebuild test rebuilds on four threads whatever the host pins. RUL-7.16-3's condition is met at rounding, and the threading stays. REV-p855-1 is fixed | QR-07's NOTE on threads; §5.3.2's NOTE on QR-08, in this pull request |
