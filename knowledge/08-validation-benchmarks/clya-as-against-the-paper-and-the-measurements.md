---
type: Validation
title: ClyA-AS against the paper and the measurements (WP12.03, WP12.04)
description: What 520 solves of ClyA-AS gave against the paper's tables at 21 salts and against 300 measured currents. The current lies within 2.4 % of the paper's and the water flow within 1.2 %. 160 of 1,835 comparisons miss tolerances that the project's own runs had set, most of them the transport number and the mean cation concentration. The likely cause, 0.9 e less fixed charge, is untested and does not explain the gap that grows above 2 M. Every measured current passes but 28 at 0.15 M and positive bias.
tags:
- validation
- clya
- comsol
- paper
sources:
- id: record
  resource: docs/project/clya-as-comparison.json
  title: The comparison's record, 520 solves with each verdict and difference
- id: marks
  resource: data/validation/clya-as-marks.yaml
  title: The tolerances with their parts, and the solves that gave them
- id: plan
  resource: records/plans/phase-12/wp12.03-clya-as-against-the-paper-and-the-measurements.md
  title: WP12.03 plan, D1 to D14 and the Outcomes of items 6, 8 and 9
- id: rulings
  resource: specification/history/wp12.03-clya-as-against-the-paper-and-the-measurements.md
  title: RUL-12.03-1 to RUL-12.03-6
generated:
  by: claude-code/0.10.1.dev58
  at: '2027-01-01T00:00:00Z'
verified:
- by: process:tests/tier1/validation/test_comparison.py::test_ver158_val16_val17_the_committed_record_passes_and_a_moved_current_fails
  at: '2027-01-01T00:00:00Z'
- by: process:tests/tier1/validation/test_validated_range.py::test_ver158_qr05_the_committed_range_covers_the_points_that_pass_and_no_other
  at: '2027-01-01T00:00:00Z'
---

## ClyA-AS against the paper and the measurements (WP12.03, WP12.04)

The full model was solved on the committed reference files at the 21 salts of the paper's tables, 0.005 to 5 M, up to
±200 mV, and at each of 300 measured currents off 0 mV; the classical model and the three models without one correction
at seven salts.[^record] Each tolerance was made first, from the program's own runs in its default settings and in the
reference's.[^marks] The record judged again gives its own verdicts
[tested: test_ver158_val16_val17_the_committed_record_passes_and_a_moved_current_fails].

### Against the paper

Over every judged point, those that miss included [verified]:[^record]

| Quantity | Largest difference | Tolerance | Judged | Missed |
|---|---|---|---|---|
| Current, and conductance alike | −2.4 %, 0.005 M, −200 mV | 2 % | 193 | 2 |
| Transport number | −0.0019, 0.075 M, +200 mV | 0.00074 | 193 | 87 |
| Water flow | −1.1 %, 0.005 M, −200 mV | 2.67 % | 193 | 0 |
| Rectification | +2.1 %, 0.005 M, 200 mV | 2 % | 95 | 1 |
| Mean cation concentration | −2.7 %, 0.005 M, −200 mV | 1.35 % | 181 | 40 |
| Mean anion concentration | +3.2 %, 0.005 M, +150 mV | 4.93 % | 181 | 0 |
| Mobile charge in the pore, and each of its two parts | −0.89 e, 1 M, −200 mV | 1 e or 1.2 to 1.8 % | 181 | 0 |
| Averaged potential, in each of three parts of the pore | +2.0 mV, 0.005 M, above 8 nm | 2.38 % or 0.5 mV | 63 | 28 |

The author accepted all 160 misses on record, 143 of them in RUL-12.03-5 and the 17 at 4 and 5 M in
RUL-12.04-8.[^rulings] No tolerance moved.

### What the gaps point to, and what stays open

- **Not the mesh, and not the reference's settings.** The program's own error bars are 0.007 % of the current and 0.00002
  of the transport number, and its run in the reference's settings closes neither kind of miss.[^plan]
- **Likely the fixed charge, which no run has tested.** The reference model holds −72.9 e on its mesh (OPN-06) and the
  program −72.0 e. The program's mobile charge in the pore is 0.72 to 0.89 e below the paper's at every point compared
  [verified].[^record] An estimate that takes 1.25 % more charge as 1.25 % less salt gives the transport number's sign
  and size, but lowers the root mean square of its gaps only from 0.00095 to 0.00064, and it has the wrong sign for the
  potential below 1.6 nm from 0.1 M up.[^plan] REV-12.03-1 holds the test that would settle it.
- **The transport number's gap above 2 M has another cause, which is not known.** At ±200 mV and from 0.5 M up the gap
  is smallest near 2 M, −0.0003 to −0.0005, and grows to −0.0014 to −0.0015 at 5 M [verified].[^record] The estimate
  above falls over the same range, from 0.0009 at 3 M to 0.0005 at 5 M. The reference's settings at 5 M and ±150 mV
  leave −0.0013 to −0.0014, so neither the mesh nor the elements make it.[^five] The model without the concentration's
  corrections and the one without the wall's each leave about half, against the paper's own table of each, and the
  classical model a sixth [verified].[^record] So it grows with the corrections that the two programs apply, or comes
  from the tables. REV-12.04-1 holds it.
- **The current's 1.1 % at 3 M belongs to the wall correction.** The gap falls to 0.03 % in the model without that
  correction, against the paper's own table of it [verified].[^record]

### The classical model, and what the packing gate refused

The classical model's excess current over the full model's matches the paper's within 1.8 percentage points at each of
the 27 points from 0.005 to 0.5 M that the first full set solved, and within 3.5 at all 56, up to 5 M
[verified].[^record] In that first set PHY-06's gate refused 54 solves, always at the wall near r = 2.18 nm, z = 0.4 nm:
17 of the full model at 4 and 5 M, 29 of the classical one from 0.5 M up, and 8 of the models without one correction.
None was the pore's own limit. 4 and 5 M needed a salt step that is split, and a model without ion sizes has no such
limit (NUM-18, PHY-06; WP12.04). The set solved again refuses nothing, and its other 466 solves give their values to
every recorded digit, but for the last digit of three currents at 0 mV, which are rounding alone [verified].[^again]

### Against the measured currents

A measured current passes within two of its standard deviations or 5 %, whichever is larger [verified]:[^record]

| Salt | Pass | Mean size of the difference | Range |
|---|---|---|---|
| 0.05 M | 60 of 60 | 12 % | +5 to +23 % |
| 0.15 M | 32 of 60 | 5.9 % | +0.8 to +15 % |
| 0.5 M | 60 of 60 | 2.2 % | −3.5 to +0.8 % |
| 1 M | 60 of 60 | 1.0 % | −2.0 to +2.9 % |
| 3 M | 60 of 60 | 1.1 % | −3.2 to +0.9 % |

The 28 misses are every current at 0.15 M from +15 to +150 mV. The paper's own currents stand 6 to 14 % above the same
measurements, so the published model misses them too. The validated range leaves those conditions out
[tested: test_ver158_qr05_the_committed_range_covers_the_points_that_pass_and_no_other]: between 0.05 and 0.5 M it
reaches from −150 to +10 mV, and from 0.5 to 3 M the whole of ±150 mV.

Between 1 M in *cis* and 0.15 M in *trans* the junction's potential is +16.5 mV, a permeability ratio of 2.44, where
11.5 ± 0.7 mV and 1.9 were measured. This is recorded and judges nothing.

### How well a result repeats

Six points solved twice on GitHub's runners, along different ramps of the bias, gave the same differences to 10⁻¹⁰ of the
tolerance [verified].[^plan] The full set took 24 machine hours, its longest job 156 minutes.

[^record]: `docs/project/clya-as-comparison.json`, `solves`, run on `678d312`, after a first run on `bdfd042`; its figure stands beside it.
[^again]: The same file as committed at `382026d` and at WP12.04's item 10, compared value by value.
[^five]: Three solves at 5 M and 0 and ±150 mV in the reference's settings (`comparison/cases.py`, `reference`), 44,316
    elements, no stabilisation, on the code of `03bc5b1`, run at WP12.04's item 10 and not committed.
[^marks]: `data/validation/clya-as-marks.yaml`, run on `003f682`; the table in `SPECIFICATION.md` §7.4.
[^plan]: WP12.03 plan, the Outcomes of items 6, 8 and 9.
[^rulings]: RUL-12.03-1 to RUL-12.03-6; RUL-12.04-8.
