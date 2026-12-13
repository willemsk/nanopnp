# Why work packages take longer, and how to speed them up again

**Status: report, written 9 December 2026 at chore PR 808; its proposals await the author.**

Read-only analysis of `willemsk/nanopnp`, phases 5 to 8, written 9 December 2026 at `main` = `c3636be`.
Sources: the GitHub REST API (PRs, PR commits, PR files, Actions runs of `ci.yml`), a full clone of the
history (sizes at each package's merge commit), `.claude/measures/**/*.jsonl` with
`usage.py --summary`, the plans' **Measured** lines and the Phase 6 and 7 records' cost tables, the
review reports and `REV-*` files, and timings I took myself on `main` (4 CPUs, idle machine).
Made at the chore of pull request 808 at the author's request, by a read-only agent; its raw tables and
scripts stayed in that session's scratch space and are not kept. It is planning input, not a ruling:
each proposal of §9 needs the author's decision (`SPECIFICATION.md` governs).

## 1. The answer in brief

- **The slowdown is real, and it comes with Phase 8.** Phase 7 merged 3.55 packages a day; Phase 8 merges 1.30.
  The median wall-clock from a plan's merge to its build's merge went from 3.7 h in Phase 7 to 10.6 h in Phase 8.
  The median active agent time went from 2.6 to 6.8 agent hours.
- **Most of the wall-clock rise is waiting for the author's digest verdicts, and the night.** WP8.04 took 26.2 h
  and WP8.06 took 24.2 h. In each, about 16 h fall in two gaps: one after the digest is published at night (8.2 h
  and 8.7 h) and one while the build waits for the author's marks (8.6 h and 7.1 h). The Phase 8 plan rules that
  for each GUI package's digest "The package waits", so this is a ruling and not a bug.
- **Most of the rise in active time comes from bigger work.** Phase 8 packages have about 5 times the added lines
  (median 9,300 against 1,800), 1.5 times the decisions (12 against 8) and a planned serial build of 430 to 940
  minutes, against 50 to 255 in Phase 7. On top of the code they carry a design loop: boards, a gallery, the
  digest tooling, WCAG walks and verdict fixes. Phase 8 packages spend fewer agent hours per added line than
  Phase 7's did.
- **Overhead grows with package size, but it is not out of control.** Cache reads per agent hour hold steady,
  at about 15 to 60 M in Phase 7 and 17 to 34 M in Phase 8. The per-PR CI time is flat at a median 8 to 9 min a
  run. The workflow text grew only 5 % over Phase 8. The overheads that do scale with size are the number of
  helpers (median 11.5 to 18.5), the bookkeeping commits (median about 11 to 23 per PR), the serialized lands
  (11 to 15 per package in 8.05 and 8.06, each running a push gate of about 6 to 8 min), the review scope
  (62 to 148 files against 16 to 43) and the review's spill-over. The spill-over is REV items (9, 5 and 3 against
  1 to 3) plus follow-up chores: #784 took 1.1 agent hours and #801 took 3.2 agent hours with 143 M cache reads.
- **Over the long run the fixed cost did grow a lot.** From WP5.01 to WP8.06:
  - the workflow text a helper can be told to read grew 2.4 times (13.5k to 33.0k words);
  - the specification's text grew from 70k to 118k words, and its history from 23k to 145k;
  - the per-push test run roughly doubled (about 240 s in mid-Phase 5 to 351 s of pytest alone today).
  These raise every helper's start-up cost and every land's cost. They are not what changed between Phase 7
  and Phase 8.

## 2. Per package (phases 5 to 8)

Columns:
- **plan→merge h**: from the plan PR's merge to the build PR's merge, in hours. It is "—" where no separate
  plan PR exists.
- **PR open→merge h**: the build PR's lifetime. This is mostly the ship: review, fixes, CI, and the author's
  merge.
- **commits (code / hand-off+tick+measures)**: the build PR's commit count. The bracket gives the `feat|fix|test|refactor` commits,
  then the bookkeeping commits.
- **+lines**: the build PR's additions.
- **items and decisions**: counted from each plan's `### Work items` checklist and `### Decisions` table. Phase 5's plans
  use another format, so their item counts are unreliable.
- **agent h, helpers, touches, out M, cache-read M**: the plans' **Measured** lines; the Phase 7 record's
  table for agent hours; `.claude/measures` for 8.04 to 8.06. Blank means not recorded.
- **workflow words**: `.claude/skills` + `agents` + `workflow` + `rules` + `CLAUDE.md` at the merge commit.
- **spec words**: `specification/` without `history/`.
- **test fns**: `def test_` in `tests/**/test_*.py`.
- **CI runs**: `ci.yml` pull_request runs during the PR's life.

| WP | plan merged → build merged | plan→merge h | PR open→merge h | commits (code / hand-off+tick+measures) | +lines | items | decisions | plan words | agent h | helpers | touches | out M | cache-read M | workflow words | spec words | test fns | CI runs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5.01 | 10-24 20:17 → 10-27 11:24 | 63.1 | 62.5 | 22 (0 / 0) | 12369 | 0 | 6 | 6466 |  |  |  |  |  | 13484 | 69583 | 1349 | - |
| 5.02 | — → 11-03 09:12 | — | 13.2 | 17 (9 / 0) | 11923 | 0 | 6 | 3002 |  |  |  |  |  | 15237 | 74064 | 1406 | 6 |
| 5.03 | — → 11-03 14:18 | — | 4.6 | 12 (6 / 1) | 1737 | 2 | 5 | 2710 |  |  |  |  |  | 15237 | 74796 | 1413 | 6 |
| 5.04 | 11-03 16:24 → 11-03 19:28 | 3.1 | 2.1 | 10 (6 / 1) | 1516 | 0 | 6 | 2702 |  |  |  |  |  | 15237 | 75691 | 1421 | 3 |
| 5.05 | 11-03 19:51 → 11-04 11:50 | 16.0 | 14.9 | 13 (9 / 0) | 1650 | 1 | 6 | 2690 |  |  |  |  |  | 15237 | 77081 | 1433 | 4 |
| 5.06 | 11-04 12:41 → 11-04 14:41 | 2.0 | 1.1 | 11 (6 / 0) | 790 | 2 | 6 | 2374 |  |  |  |  |  | 15239 | 77300 | 1437 | 4 |
| 5.07 | 11-04 15:13 → 11-04 22:27 | 7.2 | 5.4 | 13 (6 / 0) | 2276 | 3 | 6 | 3213 |  |  |  |  |  | 15240 | 78636 | 1452 | 3 |
| 5.08 | 11-05 12:35 → 11-05 21:19 | 8.7 | 4.7 | 18 (11 / 0) | 5667 | 4 | 7 | 3511 |  |  |  |  |  | 17266 | 79797 | 1464 | 4 |
| 5.09 | 11-06 07:59 → 11-08 10:46 | 50.8 | 0.7 | 7 (4 / 0) | 542 | 3 | 6 | 2336 |  |  |  |  |  | 17266 | 80422 | 1466 | 2 |
| 5.10 | 11-08 22:45 → 11-09 11:14 | 12.5 | 4.5 | 20 (3 / 0) | 6331 | 0 | 11 | 4555 |  |  |  |  |  | 18111 | 80827 | 1469 | 6 |
| 5.11 | 11-09 13:51 → 11-09 17:23 | 3.5 | 1.8 | 14 (1 / 0) | 2125 | 3 | 7 | 3663 |  |  |  |  |  | 18303 | 79025 | 1469 | 3 |
| 5.12 | 11-09 20:16 → 11-10 11:09 | 14.9 | 0.6 | 19 (2 / 0) | 2767 | 7 | 9 | 3569 |  |  |  |  |  | 18303 | 78935 | 1469 | 2 |
| 5.13 | 11-10 11:51 → 11-10 14:48 | 3.0 | 2.2 | 9 (4 / 0) | 621 | 1 | 6 | 2917 |  |  |  |  |  | 18303 | 79059 | 1474 | 2 |
| 5.14 | 11-10 15:51 → 11-10 17:13 | 1.4 | 0.9 | 7 (3 / 0) | 572 | 1 | 7 | 3048 |  |  |  |  |  | 18303 | 79128 | 1477 | 2 |
| 5.15 | 11-10 20:46 → 11-11 13:20 | 16.6 | 13.9 | 20 (14 / 0) | 5000 | 2 | 11 | 3980 |  |  |  |  |  | 19552 | 79923 | 1485 | 3 |
| 5.16 | 11-11 17:16 → 11-12 13:04 | 19.8 | 13.1 | 21 (14 / 0) | 6515 | 1 | 9 | 5350 |  |  |  |  |  | 19781 | 81364 | 1498 | 4 |
| 5.17 | 11-12 14:25 → 11-13 11:54 | 21.5 | 13.1 | 19 (11 / 0) | 6000 | 2 | 10 | 4581 |  |  |  |  |  | 19889 | 82255 | 1502 | 3 |
| 5.18 | 11-13 13:40 → 11-16 20:15 | 78.6 | 7.1 | 19 (11 / 0) | 5580 | 3 | 11 | 4884 |  |  |  |  |  | 19961 | 83054 | 1508 | 5 |
| 5.19 | 11-17 08:01 → 11-18 21:24 | 37.4 | 3.3 | 22 (13 / 0) | 6738 | 5 | 12 | 5864 |  |  |  |  |  | 20107 | 84020 | 1518 | 4 |
| 5.20 | 11-19 07:44 → 11-19 18:02 | 10.3 | 4.3 | 19 (12 / 0) | 4256 | 3 | 9 | 4964 |  |  |  |  |  | 20247 | 84451 | 1528 | 5 |
| 5.21 | 11-19 19:36 → 11-20 18:07 | 22.5 | 3.8 | 23 (15 / 0) | 6486 | 3 | 12 | 3823 |  |  |  |  |  | 20247 | 85363 | 1545 | 5 |
| 5.22 | — → 11-21 12:40 | — | 2.6 | 9 (0 / 0) | 2116 |  |  |  |  |  |  |  |  | 20276 | 85598 | 1545 | 4 |
| 5.27 | 11-21 18:19 → 11-22 06:24 | 12.1 | 10.2 | 15 (7 / 0) | 1421 | 1 | 10 | 3365 |  |  |  |  |  | 20115 | 84943 | 1551 | 3 |
| 5.28 | 11-22 07:29 → 11-22 10:29 | 3.0 | 0.9 | 8 (0 / 0) | 539 | 1 | 7 | 3410 |  |  |  |  |  | 20115 | 84970 | 1551 | 2 |
| 6.01 | 11-22 14:41 → 11-22 18:05 | 3.4 | 1.5 | 11 (3 / 0) | 501 | 5 | 9 | 3101 |  |  |  |  |  | 20548 | 86330 | 1550 | 2 |
| 6.02 | — → 11-23 06:26 | — | 14.2 | 14 (4 / 0) | 6475 | 2 | 8 | 4788 |  |  |  |  |  | 20645 | 86668 | 1550 | 7 |
| 6.03 | 11-23 10:37 → 11-23 15:25 | 4.8 | 4.0 | 12 (0 / 0) | 550 | 2 | 8 | 4055 |  |  |  |  |  | 18758 | 86682 | 1550 | 4 |
| 6.04 | 11-24 06:14 → 11-24 14:31 | 8.3 | 4.3 | 19 (0 / 0) | 3706 | 4 | 8 | 4353 |  |  |  |  |  | 18850 | 87423 | 1550 | 3 |
| 6.05 | 11-24 20:00 → 11-25 07:36 | 11.6 | 11.0 | 12 (2 / 0) | 633 | 8 | 8 | 3930 |  |  |  |  |  | 19989 | 89839 | 1550 | 3 |
| 6.06 | — → 11-25 14:51 | — | 5.9 | 9 (2 / 0) | 1090 | 1 | 10 | 3836 | 3.3 | 9 |  |  |  | 19989 | 90323 | 1555 | 6 |
| 6.07 | — → 11-26 06:26 | — | 13.8 | 22 (3 / 1) | 1247 | 0 | 7 | 2574 | 0.9 | 1 | 7 | 0.13 | 30 | 22693 | 90844 | 1555 | 5 |
| 6.08 | — → 11-26 12:21 | — | 1.6 | 15 (1 / 6) | 857 | 1 | 7 | 3583 | 1.5 | 6 | 4 |  |  | 23781 | 91428 | 1561 | 7 |
| 6.09 | 11-26 20:23 → 11-27 08:08 | 11.8 | 10.0 | 13 (0 / 5) | 601 | 2 | 8 | 4608 | 1.2 | 6 | 2 |  |  | 23894 | 91428 | 1561 | 5 |
| 6.10 | — → 11-27 20:23 | — | 4.5 | 13 (4 / 5) | 2850 | 7 | 9 | 4448 | 4.0 | 8 | 7 | 0.46 | 80 | 24394 | 93531 | 1570 | 6 |
| 6.11 | — → 11-28 10:40 | — | 2.9 | 27 (5 / 9) | 1704 | 6 | 11 | 3744 | 3.0 | 13 | 6 | 0.53 |  | 24741 | 94388 | 1576 | 11 |
| 6.12 | — → 11-28 14:53 | — | 2.1 | 14 (4 / 5) | 3502 | 6 | 8 | 3545 | 1.9 | 7 | 3 |  |  | 24741 | 94624 | 1579 | 7 |
| 6.13 | — → 11-28 17:05 | — | 1.7 | 10 (2 / 3) | 623 | 0 | 6 | 3400 | 0.9 |  | 3 |  |  | 24741 | 94975 | 1582 | 4 |
| 6.14 | — → 11-29 09:01 | — | 1.5 | 15 (1 / 5) | 1107 | 0 | 7 | 4294 | 1.5 | 7 | 4 | 0.29 | 37 | 24741 | 95441 | 1587 | 6 |
| 6.15 | — → 11-29 11:31 | — | 1.5 | 17 (3 / 5) | 1164 | 0 | 6 | 4388 | 2.1 | 7 | 4 | 0.44 | 44 | 24741 | 95808 | 1593 | 6 |
| 6.16 | — → 11-29 15:28 | — | 3.2 | 32 (7 / 11) | 1122 | 1 | 6 | 5165 | 3.4 | 18 |  |  |  | 24741 | 96154 | 1600 | 13 |
| 6.17 | 11-30 11:01 → 11-30 12:45 | 1.7 | 0.9 | 21 (6 / 9) | 1924 | 7 | 8 | 4172 | 3.9 | 10 | 6 | 0.57 | 84 | 27902 | 98172 | 1616 | 4 |
| 6.18 | 11-30 14:19 → 11-30 16:31 | 2.2 | 1.6 | 17 (3 / 9) | 433 | 5 | 8 | 3881 | 1.6 | 8 | 3 | 0.26 | 32 | 27929 | 99141 | 1618 | 5 |
| 7.01 | 12-01 09:03 → 12-01 18:42 | 9.6 | 7.8 | 51 (9 / 20) | 2638 | 10 | 9 | 5789 | 3.7 | 10 | 4 | 0.45 | 61 | 28504 | 100175 | 1625 | 18 |
| 7.02 | 12-01 19:27 → 12-02 07:20 | 11.9 | 3.4 | 50 (22 / 24) | 3827 | 7 | 8 | 3653 | 9.0 |  | 5 | 1.08 |  | 28504 | 100426 | 1636 | 4 |
| 7.03 | 12-02 09:07 → 12-02 11:18 | 2.2 | 0.8 | 23 (7 / 11) | 1318 | 8 | 8 | 3552 | 2.1 | 12 | 4 | 0.37 |  | 28504 | 101075 | 1648 | 4 |
| 7.04 | 12-02 12:11 → 12-02 13:51 | 1.7 | 1.0 | 12 (6 / 2) | 1358 | 7 | 8 | 3848 | 2.0 | 7 | 4 | 0.37 |  | 28504 | 101947 | 1658 | 3 |
| 7.05 | 12-02 15:40 → 12-02 19:44 | 4.1 | 3.2 | 23 (6 / 11) | 2382 | 6 | 9 | 5482 | 2.7 | 15 | 8 |  |  | 28536 | 103054 | 1667 | 6 |
| 7.18 | 12-02 20:42 → 12-03 00:58 | 4.3 | 2.8 | 23 (7 / 11) | 1149 | 7 | 9 | 3319 | 3.0 | 11 | 4 | 0.41 | 81 | 28536 | 103792 | 1677 | 4 |
| 7.06 | 12-03 01:38 → 12-03 06:45 | 5.1 | 4.4 | 23 (8 / 10) | 1190 | 8 | 9 | 3972 | 1.3 | 7 | 4 | 0.30 | 53 | 28536 | 103838 | 1684 | 5 |
| 7.07 | 12-03 07:56 → 12-03 11:18 | 3.4 | 1.7 | 33 (9 / 19) | 4930 | 10 | 9 | 4671 | 3.0 | 15 | 13 | 0.63 | 138 | 28549 | 104174 | 1696 | 8 |
| 7.08 | 12-03 14:15 → 12-03 17:52 | 3.6 | 2.4 | 28 (8 / 12) | 2827 | 10 | 8 | 5741 | 2.4 | 9 | 6 | 0.63 | 115 | 28685 | 105514 | 1726 | 7 |
| 7.09 | 12-03 18:50 → 12-03 22:37 | 3.8 | 1.1 | 31 (11 / 16) | 1470 | 10 | 8 | 4203 | 3.8 | 9 | 5 | 0.33 | 66 | 28685 | 106165 | 1732 | 4 |
| 7.10 | 12-04 09:00 → 12-04 11:50 | 2.8 | 1.9 | 33 (10 / 15) | 1826 | 9 | 8 | 4029 | 1.8 | 18 | 6 | 0.56 | 104 | 28685 | 108053 | 1749 | 8 |
| 7.11 | 12-04 13:05 → 12-04 15:14 | 2.2 | 0.8 | 21 (7 / 4) | 1699 | 10 | 10 | 4516 | 2.4 |  | 6 |  |  | 31022 | 109555 | 1759 | 4 |
| 7.12 | 12-04 16:17 → 12-04 18:27 | 2.2 | 0.8 | 27 (7 / 14) | 1808 | 9 | 8 | 3589 | 2.3 |  | 4 |  |  | 31022 | 110161 | 1770 | 4 |
| 7.13 | 12-04 19:56 → 12-04 21:32 | 1.6 | 0.8 | 14 (7 / 3) | 1657 | 8 | 8 | 4185 | 2.1 |  | 5 |  |  | 31022 | 111680 | 1788 | 4 |
| 7.14 | 12-05 08:06 → 12-05 11:55 | 3.8 | 2.4 | 32 (13 / 11) | 3093 | 14 | 8 | 3744 | 4.6 |  | 7 |  |  | 31058 | 113191 | 1790 | 8 |
| 7.15 | 12-05 13:01 → 12-05 14:51 | 1.8 | 0.6 | 20 (7 / 7) | 471 | 8 | 7 | 5322 | 2.5 |  | 5 | 0.30 | 48 | 31058 | 113410 | 1792 | 3 |
| 7.16 | 12-05 15:42 → 12-05 20:58 | 5.3 | 2.2 | 42 (10 / 21) | 4240 | 9 | 8 | 5783 | 5.5 | 22 | 8 | 0.57 | 82 | 31114 | 113749 | 1796 | 11 |
| 7.17 | 12-06 06:22 → 12-06 13:45 | 7.4 | 3.4 | 30 (5 / 9) | 7589 | 8 | 12 | 4847 | 4.8 | 13 | 11 | 0.57 | 76 | 31256 | 114248 | 1807 | 11 |
| 8.01 | 12-05 09:36 → 12-05 21:53 | 12.3 | 2.1 | 45 (10 / 20) | 8215 | 12 | 12 | 7580 | 5.9 | 19 | 8 | 0.84 | 121 | 31170 | 113827 | 1796 | 6 |
| 8.02 | 12-06 08:01 → 12-06 13:02 | 5.0 | 1.7 | 32 (5 / 19) | 10922 | 10 | 10 | 5325 | 4.3 | 14 | 6 | 0.50 | 67 | 31256 | 114267 | 1804 | 7 |
| 8.03 | 12-06 15:56 → 12-06 18:38 | 2.7 | 1.6 | 27 (6 / 4) | 5818 | 9 | 10 | 3923 | 2.3 | 8 |  |  |  | 31256 | 115639 | 1818 | 5 |
| 8.04 | 12-06 19:53 → 12-07 22:08 | 26.2 | 1.2 | 68 (22 / 36) | 13959 | 14 | 14 | 4942 | 10.6 | 33 | 15 | 1.50 | 295 | 31346 | 116512 | 1832 | 6 |
| 8.05 | 12-08 07:37 → 12-08 16:32 | 8.9 | 4.0 | 51 (15 / 25) | 10259 | 10 | 12 | 4688 | 12.9 | 23 | 12 | 0.99 | 216 | 32529 | 117370 | 1854 | 8 |
| 8.06 | 12-08 18:23 → 12-09 18:32 | 24.2 | 3.1 | 46 (11 / 23) | 8339 | 11 | 14 | 5288 | 7.8 | 18 | 12 | 1.15 | 262 | 32956 | 118124 | 1872 | 4 |

Package rows are in merge order within a phase. WP7.18 merged between 7.05 and 7.06. WP8.01 and 8.02 ran as a
second stream beside 7.14 to 7.17. 8.03's cost covers only part of the package, and 8.02's covers it to the
review. 8.05 adds a plan session (0.6 h, 50 M cache reads) and 8.06 the follow-up chore #801 (3.2 h, 143 M),
neither in the row.

### Per phase (medians)

| Phase | packages | median plan→merge h | median PR open→merge h | median commits | median code commits | median +lines | median items | median decisions | median plan words | median agent h | median helpers | median cache-read M | workflow words at end | spec words at end | test fns at end |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 24 | 12.5 | 4.4 | 16.0 | 6.0 | 2521.5 | 2.0 | 7.0 | 3511.0 | — | — | — | 20115 | 84970 | 1551 |
| 6 | 18 | 4.8 | 3.0 | 14.5 | 3.0 | 1114.5 | 2.0 | 8.0 | 3992.5 | 1.9 | 7.5 | 40.5 | 27929 | 99141 | 1618 |
| 7 | 18 | 3.7 | 2.0 | 27.5 | 7.5 | 1817.0 | 8.5 | 8.0 | 4194.0 | 2.6 | 11.5 | 78.5 | 31256 | 114248 | 1807 |
| 8 | 6 | 10.6 | 1.9 | 45.5 | 10.5 | 9299.0 | 10.5 | 12.0 | 5115.0 | 6.8 | 18.5 | 216.0 | 32956 | 118124 | 1872 |

Merge cadence (all packages of a phase, first build merge to last):

| Phase | packages | median gap between build merges | packages per day |
|---|---|---|---|
| 5 | 24 | 18.6 h | 0.89 |
| 6 | 18 | 12.2 h | 2.14 |
| 7 | 18 | 4.8 h | 3.55 |
| 8 | 6 | 18.4 h | 1.30 |

**Trend.** Phases 5 to 7 got faster: the carry (WP6.05 to 6.07) and narrow, library-side packages made Phase 7
the quickest. Phase 8 reverses this:
- the wall-clock per package is 2.9 times Phase 7's;
- the agent hours are 2.6 times;
- the helpers are 1.6 times;
- the cache reads are 2.8 times;
- the added lines are 5.1 times.
The build PR's open-to-merge time did not grow (median 2.0 h in Phase 7, 1.9 h in Phase 8). The time went
before the PR opens, in the build.

## 3. Where Phase 8's wall-clock went (data)

Gaps over 45 minutes between consecutive commit author-times on the build branch:

| WP | plan→merge | the gaps | active span |
|---|---|---|---|
| 8.01 | 12.3 h | six gaps of 0.7 to 1.4 h (runs, the trial's measures, a verdict) | about 11.6 h, by day |
| 8.02 | 5.0 h | none | 4.4 h |
| 8.03 | 2.7 h | none | 1.9 h |
| 8.04 | 26.2 h | **8.2 h** (22:28 → 06:46, the digest published overnight) and **8.6 h** (06:55 → 15:32, waiting for the verdicts) | 2.5 h + 6.3 h |
| 8.05 | 8.9 h | 1.0 h before the ship's pull-in. The plan PR itself waited 8.9 h overnight for the merge | 8.1 h |
| 8.06 | 24.2 h | **8.7 h** (22:22 → 07:06, overnight, the digest) and **7.1 h** (07:45 → 14:56, waiting for the marks) | 3.8 h + 1.2 h + the ship |

For comparison, the largest Phase 7 gap is 2.1 h (WP7.17). The two gaps for the digest verdicts and the night
make up about 65 % of 8.04's and 8.06's wall-clock. The Phase 8 plan's table of the author's touches says:
"A verdict on each package's digest of its screens … WP8.04 to WP8.10, WP8.12, WP8.14, WP8.16 to WP8.18 |
The package waits". Nine more packages are bound by this rule.

## 4. The measured cost

| Package | agent h | helpers | touches | out M (all models) | cache-read M | cache-read M per agent h |
|---|---|---|---|---|---|---|
| Phase 6 carried, 6.06–6.18 (record) | 31.3 total, 2.4 mean | 1–18 | 2–7 | 0.26–0.57 | 32–84 | 13–28 |
| Phase 7 (record) | 54.2 total, 2.6 median | 7–22 | 4–13 | 0.30–1.08 | 48–138 | 15–58 |
| 8.01 | 5.9 | 19 | 8 | 0.84 | 121 | 21 |
| 8.02 (to the review) | 4.3 | 14 | 6 | 0.50 | 67 | 16 |
| 8.04 | 10.6 | 33 | 15 | 1.50 | 295 | 28 |
| 8.05 | 12.9 | 23 | 12 | 0.99 | 216 | 17 |
| 8.06 | 7.8 | 18 | 12 | 1.15 | 262 | 34 |
| chore #801 (8.06's review marks as rules, and the sweep) | 3.2 | 6 | 6 | 0.46 | 143 | 45 |
| chore #784 (8.04's background server, stale items) | 1.1 | 5 | 3 | 0.21 | 34 | 31 |

**Reading before a helper's first edit** (project-text words, from `.claude/measures`, the limit 10,000):

| Branch | implement helpers: mean / max / over 10k | plan helpers: mean / max | ship helpers: mean |
|---|---|---|---|
| WP8.04 | 8,847 / 15,691 / 8 of 20 | 31,619 / 43,890 | 6,281 |
| WP8.05 | 11,003 / 15,758 / 6 of 8 | 18,506 / 25,265 (its plan session) | 6,025 |
| WP8.06 | 7,920 / 12,993 / 2 of 9 | 22,565 / 28,302 | 7,695 |
| WP8.07 plan | — | 17,490 / 21,840 | — |

Compare Phase 7: 11 of 43 first windows were over 10,000 words (record). Phase 6's close: "most helpers' windows since WP6.08
read over 8,000". A helper also starts at about 12.7k tokens of system context
(`knowledge/07-software-stack/26-what-a-claude-code-helper-can-do.md`).

## 5. The workflow, the specification and the tests over time

Words at the merge commit of each sampled package:

| WP | date | skills | agents | workflow | rules | CLAUDE.md | spec text | spec history | knowledge | test files | test fns | src lines |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5.01 | 10-27 | 9548 | 491 | 985 | 673 | 1787 | 69583 | 23042 | 88919 | 163 | 1349 | 50869 |
| 5.21 | 11-20 | 13744 | 515 | 3084 | 715 | 2189 | 85363 | 56416 | 93482 | 184 | 1545 | 84466 |
| 6.01 | 11-22 | 13773 | 513 | 3237 | 715 | 2310 | 86330 | 65948 | 94512 | 183 | 1550 | 80973 |
| 6.05 | 11-25 | 15192 | 513 | 2004 | 781 | 1499 | 89839 | 81894 | 95285 | 183 | 1550 | 80973 |
| 6.10 | 11-27 | 17448 | 1589 | 2879 | 781 | 1697 | 93531 | 91706 | 98198 | 185 | 1570 | 81685 |
| 6.17 | 11-30 | 19636 | 1687 | 3875 | 813 | 1891 | 98172 | 97933 | 102600 | 192 | 1616 | 83711 |
| 7.01 | 12-01 | 20087 | 1770 | 3922 | 813 | 1912 | 100175 | 105168 | 104837 | 193 | 1625 | 83817 |
| 7.11 | 12-04 | 20652 | 1811 | 5784 | 826 | 1949 | 109555 | 118343 | 111530 | 210 | 1759 | 91372 |
| 7.17 | 12-06 | 20850 | 1811 | 5820 | 826 | 1949 | 114248 | 135212 | 119471 | 216 | 1807 | 95051 |
| 8.03 | 12-06 | 20850 | 1811 | 5820 | 826 | 1949 | 115639 | 138863 | 120177 | 218 | 1818 | 95634 |
| 8.06 | 12-09 | 22446 | 1811 | 5924 | 826 | 1949 | 118124 | 144701 | 122953 | 226 | 1872 | 99967 |

- From WP5.01 to WP8.06:
  - skills grew 2.4 times (9.5k to 22.4k words);
  - `.claude/workflow/` 6 times (1.0k to 5.9k);
  - agents 3.7 times (0.5k to 1.8k);
  - the specification's text 1.7 times;
  - its history 6.3 times;
  - test functions 1.39 times.
- Phase 8 alone added about 5 % to each, but only 3.6 % to test functions.
- The workflow cites more rulings: 0 distinct `RUL-` identifiers at WP6.12, 5 at 6.18, 13 at 7.17 and 16 at
  8.06. `specification/history/` grew from 51 files (5.28) to 148 (8.06).
- What a helper reads is its skill files, `helper.md` (1,216 words), `core.md` (1,548), the plan (4–7.5k), the
  hand-off note, and the specification clauses it looks up. The largest skill files are:
  - `np-carry/SKILL.md` 2,473 words (read by the main session);
  - `np-ship/wp.md` 2,139;
  - `np-plan/wp.md` 2,083;
  - `steward` 1,849;
  - `lanes.md` 1,715;
  - `np-gui/render.md` 1,714.

## 6. The gate, the land and CI

Measured here on `main` (`c3636be`), 4 CPUs, `OMP/OPENBLAS/MKL_NUM_THREADS=1`, nothing else running:

| Stage | wall |
|---|---|
| `uv run pytest -n auto --dist loadfile` (the push gate's selection, Tiers 1–2; 2,266 passed, 196 skipped, the browser/Gmsh/APBS tests among the skips) | **351 s** |
| `uv run pytest -m tier1 -n auto` (the commit gate's test stage) | **160 s** |
| `uv run mypy src/` (cold cache) | 23 s |
| `uv run just docs` (strict build, run by `land.sh` when `src/`, `docs/`, `knowledge/`… changed) | 22 s |

- A land is: records check, docs build, rebase, measures commit, the push gate (lint, mypy, `just web`,
  pytest with the browser tests), then the push. That is about 7 to 8 min, which matches `helper.md`'s "about
  8 minutes".
- Recorded push-gate times: 227 to 251 s in mid-Phase 5 (WP5.09–5.14), 539 s at Phase 5's close, 412 to 506 s
  in Phase 6, and 444 s at Phase 6's close. No push-gate time is recorded for Phase 7 or 8. The gate log lives
  in each container's `.git` and is not committed.
- Each of the slowest tests spends its time in **fixture set-up**, repeated on each xdist worker because of
  `--dist loadfile`:
  - `test_models.py` setup 54.7 s;
  - `test_exclusion_stern.py` 47.9 s;
  - `test_stabilised_mode.py` 33.3 s;
  - `test_project.py` 25.1 s and 13.8 s;
  - `test_gui_screens.py` 17.9 s;
  - `test_sweep_plan.py` 15.3 s;
  - `test_sweep.py` 14.3 s.
- **Lands per package.** Since PR 771, each land commits one `chore: log the measures`. 8.05 has 15 such
  commits and 8.06 has 11; 8.04 has 4, because logging started mid-package.
  - At about 7 to 8 min each, that is roughly 1.3 to 2 h of serialized gate time in 8.05 and 8.06. This is
    inferred: the main session "starts no helper … while a land runs".
  - Some of these lands follow a prose-only hand-off, which runs only ruff and the records' tests. I could not
    tell which, because the per-land gate time is not logged.
- **CI.** For each build PR, 3 to 18 `ci.yml` runs; the median per run is 7 to 10 min in phases 6 to 8, and the
  longest runs are 9 to 11 min. Failures are almost none. CI did not grow and is not the bottleneck.
- **Cache and gates (inferred from `lanes.md` and the knowledge note).** A commit gate runs Tier 1, about 2.7 to
  4 min alone. A helper waits on it in the foreground and its prompt cache lives 5 min. While two lanes run,
  `lanes.md` puts each commit gate at "about 7 minutes". So in lanes each commit gate likely outlives the 5-min
  cache, and the helper rewrites its whole context on its next call. The cache writes are not logged, so I could
  not confirm this.

## 7. Review and hand-off overhead

| WP | review reports (findings) | REV items | follow-up chore |
|---|---|---|---|
| 7.01–7.17 | 1–3 per package (5–12 findings each; pull-in reviews 1–2) | 0–3 per package | — |
| 8.01 | 1 (23 findings, 22 fixed) | 2 | — |
| 8.02 | 1 (9) | 0 | — |
| 8.03 | 2 (12; 1) | 0 | — |
| 8.04 | 1 (15) | 9 | #784, 1.1 agent h, 10 commits |
| 8.05 | 3: the plan's review, the package's (16), the pull-in's (3) | 5 | — |
| 8.06 | 1 (9) | 3 | #801, 3.2 agent h, 22 commits, 195 files, 4 REV items |

Review scope: Phase 8 reviews read 62 to 148 files, where Phase 7's read 16 to 43.

Bookkeeping commits per build PR (hand-off notes + ticks + measures):
- Phase 6 carried: 3 to 11;
- Phase 7: median 11;
- Phase 8: 20, 19, 4, 36, 25 and 23.

Phase 8 also builds design tooling inside its packages, outside `src/`:
- `.claude/scripts/gui/*`: 1,100 lines in 8.04, 1,580 in 8.05 and 550 in 8.06;
- `docs/design/`: up to 10,600 lines in 8.02.

**Chores.** Eleven chore PRs merged in Phase 8's 4.5 days (#745, 752, 753, 759, 762, 770, 771, 782, 784, 793,
801). Phase 7's 5 days had four (#683, 708, 711, 722). WP8.06 itself changed `/np-carry` twice
(RUL-8.06-4, RUL-8.06-5).

## 8. Causes, ranked by evidence

What the data shows:

1. **The author's digest verdicts, waited on before the merge.** About 16 of 26 h (8.04) and 16 of 24 h (8.06),
   measured from commit gaps; the Phase 8 plan rules "The package waits". This is the largest single cause of
   wall-clock time. It costs no agent hours.
2. **Bigger packages, with a different kind of work.** Phase 8 has:
   - 5 times the added lines;
   - 1.5 times the decisions;
   - planned serial builds 2 to 4 times longer;
   - review scope 3 to 4 times larger;
   - plus the GUI design loop (boards, gallery, digest, K4 walk, verdict fixes) in every package.
   Agent hours rose 2.6 times. Cache reads per agent hour did not rise. So the active-time growth is mostly the
   work itself, not a per-hour overhead.
3. **Helper count and the bookkeeping that comes with each hand-off.** Median helpers went from 11.5 to 18.5,
   with 33 in 8.04. Bookkeeping commits went from 11 to 23. Lands, at 11 to 15 per package, each serialize a
   gate of about 7 to 8 min. The counts are measured; their time share is estimated at 15 to 25 % of agent hours
   from land count × gate time.
4. **Review spill-over.** REV items went from 1 to 3 per package to 3 to 9. A plan review appeared in 8.05.
   Post-package chores cost 1.1 and 3.2 agent hours.
5. **Workflow churn during the phase.** Eleven chores against four, with rules added mid-package. Each change
   is then read by every later helper, and some force rebases (`--onto-main`). The counts are data; the cost in
   time is inferred.

What I infer, with weaker evidence:

6. **The fixed start-up cost of each helper.** A helper starts at about 12.7k tokens and reads 8 to 11k words
   before its first edit (40 to 75 % of implement helpers over the 10k limit in 8.04 and 8.05). A plan helper
   reads 17 to 44k words. With 18 to 33 helpers, that is roughly 0.5 to 0.9 M tokens of fresh context per
   package, each written to cache. This is long-run growth (2.4 times since 5.01), not a Phase 8 jump.
7. **Cache rewrites in lanes.** Commit gates of about 7 min exceed the helper's 5-min cache TTL. Lanes ran in
   8.05 and 8.06. Not measurable from the logs.
8. **The test suite and the gate.** About 2 times since mid-Phase 5, and only 3.6 % more test functions in
   Phase 8. This adds to each land and each commit, but it did not change between Phase 7 and Phase 8. CI is flat.

## 9. Speed-up proposals, ranked by expected saving

None weakens a test, a tolerance or the review.

1. **Stop holding the merge for the digest's verdicts.** This needs the author's ruling, because it amends the
   Phase 8 touch table.
   - The evidence: 8 to 9 h of verdict wait plus an overnight gap in 8.04 and 8.06, and nine more packages
     bound by the rule.
   - Option (a): publish the digest when the build is done, merge after the review and CI, and make the next
     package's first item "the verdicts on WP8.n's digest, fixed".
   - Option (b): let the next package's plan helper, or the second stream, run while the verdict is pending.
     Concurrent streams are already allowed.
   - Option (c): fix one daily time for verdicts, and order the items so the digest is published early, with
     items that do not depend on it built while it waits. In 8.04, items 1 to 5 led to the digest at 22:28 and
     items 6 to 14 followed the verdicts.
   - Expected saving: **8 to 16 h of wall-clock per GUI package**, about 3 to 6 days over the rest of Phase 8.
     No agent hours are saved.
2. **Keep packages near Phase 7's size.** Set a planning cap: about 300 min of planned serial build, at most
   about 8 items and 8 to 10 decisions. Split a suite into its seam and form, then the suite.
   - The evidence: Phase 7's packages (50 to 255 min serial) took a median 2.6 agent hours with one review round
     and 1 to 3 REV items. Phase 8's (430 to 940 min) took 7.8 to 12.9 agent hours, with review scopes of 62 to
     148 files, up to 3 review reports, up to 9 REV items and follow-up chores.
   - Smaller diffs make smaller reviews and fewer pull-ins.
   - Expected saving: the work stays the same. Spill-over chores, pull-in reviews and REV items should shrink
     toward Phase 7's rate, roughly 2 to 4 agent hours per Phase 8-sized package. Combine this with proposal 1,
     or each smaller package adds its own digest wait.
3. **Make a helper cover more than one item, and land less often.**
   - Today an implement helper often covers one item and its hand-off is landed: 33 helpers and 21 hand-off
     commits in 8.04, 15 lands in 8.05.
   - Let a helper go on through consecutive items while its context is below a set size.
   - Mark a hand-off whose commits are prose only as `land: no` and push it with the next code land. Its gate
     is cheap, but each land still runs the records check, the docs build, the rebase and the measures commit,
     and serializes the session.
   - Expected saving: halving helpers and lands saves about 0.3 to 0.5 M fresh tokens of start-up per package
     and about 40 to 60 min of serialized land time (6 to 8 lands × 7 to 8 min).
   - Cheap first step: add the gate's seconds and whether it was prose-only to `usage.py --log`'s line, so the
     next package measures this directly.
4. **Batch workflow changes until a phase closes.**
   - The evidence: 11 chores in 4.5 days, #801 at 3.2 agent hours and 143 M cache reads, and RUL changes
     inside WP8.06.
   - Keep standing-rule and tooling changes as REV items that the close, or one chore per few packages, takes
     up. The exception is a change that blocks the next package.
   - Expected saving: 3 to 6 agent hours per phase. There are also fewer `--onto-main` rebases, and the reading
     stays stable for helpers.
5. **Cut the per-push gate's repeated fixture set-up.**
   - The evidence: today's push selection takes 351 s. Its slowest entries are module-scoped set-ups repeated
     per worker: 55 s, 48 s, 33 s, 25 s, 18 s, 15 s and 14 s.
   - Build those artefacts once per session, through the content-addressed store or a session fixture that
     reads a cached solve. The checks and tolerances stay the same.
   - Rebalance `--dist loadfile` so that the 50 s tests do not sit at the tail.
   - Expected saving: 1 to 2 min per land and per CI run. At about 12 lands a package, that is 12 to 24 min of
     serialized time per package. Measure it before and after with `--durations`.
6. **Trim what each helper reads.**
   - The evidence: 40 to 75 % of implement first windows in 8.04 and 8.05 were over 10k words. Plan helpers
     read 17 to 44k.
   - Split the long files into the part every helper needs and the part one situation needs: `np-ship/wp.md`
     2.1k, `np-plan/wp.md` 2.1k, `lanes.md` 1.7k, `steward` 1.8k, `np-gui/render.md` 1.7k.
   - Make the plan's *Grounding* and *Implementation details* for an item readable alone, so a builder reads its
     item's slice rather than the whole 5k-word plan.
   - Expected saving: about 3 to 5k words (about 4 to 7k tokens) per helper start, × about 20 helpers. This is
     mainly tokens, with a small amount of time.
7. **Avoid cache-expiring waits in lanes.** The commit gate there is about 7 min against a 5-min cache.
   - Option: run a lane worker's commit gate in the background and poll it, as the main session does.
   - Option: give each lane worker an explicit `-n 2`, so the two gates do not starve each other.
   - Expected saving: one full-context cache rewrite per lane commit. The cache writes are not logged, so I
     cannot size it. Logging them is the first step.

## 10. What I could not measure

- **Cache writes and dollar cost.** `usage.py --log` records output tokens and cache reads only. No price for
  these models is in the repository, so I report tokens, not money.
- **Agent hours for Phase 5 and WP6.01 to 6.05.** These are recorded in a different form, before the carry,
  so the earlier medians are not comparable. Also missing are 8.03's full cost and 8.02's ship.
- **Per-land gate times and whether each land was prose-only.** The gate log stays in each container's `.git`.
  There are no push-gate times on record for Phase 7 or 8; my 351 s pytest figure excludes the browser, Gmsh
  and APBS tests, which were skipped here.
- **How long a helper takes to start and read before it works.** Only the words are logged, not the minutes.
- **An exact split of the active time into build, review, land and author.** Sections 3 and 7 infer it from
  commit gaps and counts.
- **Phase 5 work items.** Those plans use another checklist format, so their item counts are unreliable.
