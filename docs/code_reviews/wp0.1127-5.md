# Code review wp0.1127-5: The viewer of the explainers, part 4 of 5

2026-12-28 · PR #1137, base `cca9f39b`, head `c0448444` · scope: `git diff cca9f39b...c0448444`, items 16 to 19 of the
plan [`docs/plans/standalone/wp0.1127-interactive-explainers.md`](../plans/standalone/wp0.1127-interactive-explainers.md),
against VER-131 (g), VER-132 (j) to (p), VER-46, §7.1, §7.6, NUM-24, NUM-27, PHY-06 and RUL-0.1127-1 to RUL-0.1127-21 ·
reviewer: `np-reviewer`, with the `/code-review` hunt's ten leads · status: completed. Part 3's review is
[`wp0.1127-4.md`](wp0.1127-4.md).

Checks run: the diff of the viewer, the index, the exporter, the equations, the clauses and the tests, read against D2,
D4, D6, D7, D12, D14 and Q9 to Q17. The maps of round 2's two trial indexes, 80 states, were decoded and held against
the pages' colour ranges and against each other's masks. Both trial pages were opened in Chromium with the fixes. Tests
run, one file at a time, all passing: `web/tests/explainers/{drawings,host,equations}.test.ts`,
`tests/tier1/validation/test_explainers.py`, `tests/tier1/physics/test_switchable_equations.py`; the types and the lint
of the viewer. Each new component test, and those of the label and the probe, fails on the reviewed head's viewer. No gate by hand, no benchmark, no
sweep, no `--nightly`. Nothing that a job stores or that `take` compares has changed.

## Findings

Line numbers are the reviewed head's. Findings 1 to 10 are the hunt's leads in its order; 11 to 14 are the reviewer's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `docs/javascripts/explainers/shares.mjs:72`, `table.mjs:87`; physics axis (NUM-27; VER-132) | Confirmed. In the trial at 0 mV and 0.15 M Na⁺ carries 97.9, −175.7 and 77.8 pA by diffusion, migration and steric flux, and the page wrote 0.0 pA for each beside its bar. The net currents do need the zero: at 1 M their round-off is 0.09 to 0.12 pA | Fixed: each term has its own value, and the net currents alone are none where nothing drives an ion. New test |
| 2 | Important | `docs/javascripts/explainers/table.mjs:30`, `words.mjs:57`, `:65`; physics axis | Confirmed, also in the sentence beside the current ("against the full model's direction") | Fixed: a current that reads as none compares as none, whatever its sign. New test |
| 3 | Important | `docs/javascripts/explainers/maps.mjs:475`, `:669`; physics axis (VER-132 (c)) | Confirmed by reading, and by a test with such bytes. None of the trial's 80 states has such a point | Fixed: the wall is where no quantity of the water has a value, and a point in the water without an ion's value reads "no value here". New test. Four such points about one cell would still be grey, without an outline |
| 4 | Important | `docs/javascripts/explainers/curve.mjs:117`; standards axis | Confirmed. At 0 mV a press took the reader to 1 M | Fixed: a press goes to the nearest point, or to the present line's where two marks lie within 3 px, and the words on hover are that point's. New test |
| 5 | Minor | `docs/javascripts/explainers/study.mjs:122`; standards axis | Confirmed | Fixed: the figure is drawn before it listens. Checked in the browser; no test, by §8.2.13 N1 |
| 6 | Minor | `docs/javascripts/explainers/study.mjs:228`; specification axis (VER-132 (j)) | Confirmed. No present study has two switches that take one part | Fixed: a part that another switch still takes stays off. Q17 stands as built. New test |
| 7 | Minor | `src/nanopnp/validation/explainer_export.py:1072`, `:1077`; specification axis (VER-132 (k); PHY-06) | Confirmed. These words are made when the parts are joined, so the running computation is not touched | Fixed: digits are added until the value differs from the limit, 100.04% for 1.0004. The test of the packing words takes both values |
| 8 | Minor | `docs/javascripts/explainers/maps.mjs:585`; physics axis (D14) | Confirmed, and one press is enough. Without the viscosity's wall factor the speed reaches 125.7 mm/s at −150 mV on a bar to 98.2, at 57 of 3,444 points; without migration the potential reaches −689 mV on a bar to −497. The presets' extents are stored by a job; the limits are made of them when its parts are joined | Fixed in the viewer: the bar ends in a point where the map goes past it, and the note says so. No range moves. New test. A range over every state could be joined from the scales that each file of maps holds, but migration's state would widen the potential's bar by 1.4 for all, against the plan's choice of the presets |
| 9 | Minor | `docs/javascripts/explainers/maps.mjs:246`; standards axis | Confirmed | Fixed: the cross stays on its half, also through a 0 typed on the way. The probe's test covers it |
| 10 | Minor | `docs/javascripts/explainers/label.mjs:14`; specification axis (Q9; RUL-0.1127-1) | Confirmed. Q9 decided that the label names the points, and the trial's own 0.11% at 1 M is above the 0.09% stated. The first page's bound covers some 26 of its 868 states too | Fixed: "in the 2 states checked, 0.15 M at −150 mV and 0.15 M at 150 mV"; the points are left out where the check covers each. The label's test covers both |
| 11 | Minor | `docs/javascripts/explainers/controls.mjs:80`; standards axis | Confirmed by reading. A small negative current was spoken as "minus 0.0 picoamperes" | Fixed |
| 12 | Minor | `docs/javascripts/explainers/curve.mjs:114`; physics axis (NUM-27) | Confirmed. At 0 mV and 1 M the words on hover gave the round-off, 0.1 pA, where the page says 0.0 | Fixed with 4 |
| 13 | Minor | `docs/javascripts/explainers/maps.mjs:446`; physics axis | Doubt. A range that ends at the bulk itself divided by zero, and the map was grey. No present study has one | Fixed |
| 14 | Minor | `web/tests/explainers/equations.test.ts:144`, `:174`; standards axis (§8.2.13 N1, N3) | Confirmed. The order of the equations and the maps, and a clause's link, guard no number and stand in no part of VER-132 | Dropped, in a commit of their own |

## Left to the author

- **"Classical" keeps the density's salt factor** (`docs/explainers/equations.yaml`, `presets`; specification axis,
  minor, in part 3's file). The preset turns off the corrections that the page switches, and RUL-0.1127-6 holds density on,
  so the state is not the classical model whole. Density moved the current by at most 0.08% in the prototype. The file's
  digest guards the running computation. *Recommendation:* one sentence in the page's prose (item 20), and no change of
  the data.

## Checked and found true

- **The direction of a current (NUM-24).** `ψ` is 1 in cis, so a positive current flows towards cis, as the page says.
- **The mirrored half.** The radial part of an arrow changes sign there and the axial one does not.
- **The digits (VER-132 (o)).** A byte is wrong by half a step at most, and the speed's margin is no less than its error.
- **No state under another's name.** The maps are cleared before the next are read, and a late answer is not drawn.
- **What a job stores.** `said`, `without`, `band_nm`, `factors` and `titles` are made in `joined`, so the run on part 3's
  head joins here.
- **Refusals in plain words.** They carry no identifier, and each limit is read from its gate.
- **Dependencies (CON-09, D6).** The viewer takes KaTeX alone and fetches nothing from another host.
