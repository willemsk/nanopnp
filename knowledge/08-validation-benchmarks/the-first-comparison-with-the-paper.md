---
type: Validation
title: The first comparison with the paper, ClyA-AS at 27 points (WP7.17)
description: What the close of Phase 7 measured when the program solved the paper's own pore, ClyA-AS with its 50 charge frames at -72 e, at 0.05, 0.5 and 3 M and nine biases. The current and conductance lie within 1.2 % of the paper's COMSOL values, the transport number within 0.0019, the water flow within 1.1 % and the rectification within 1.5 %; the current moves 0.003 % across three meshes, its error bar 0.009 %, verdict no-order. Recorded in bands, gating nothing (BC8).
tags:
- validation
- clya
- comsol
- paper
sources:
- id: wp7.17-plan
  resource: records/plans/phase-7/wp7.17-the-close.md
  title: WP7.17 plan, D1 to D7 and the Outcomes of items 1 and 2
- id: paper-comparison
  resource: docs/project/paper-comparison.json
  title: The comparison's record, its 27 rows, the rectification and the bar
- id: rul-7.17
  resource: specification/history/wp7.17-the-close.md
  title: RUL-7.17-1 to RUL-7.17-5
- id: rev-7.17-1
  resource: records/project/review/REV-7.17-1.md
  title: The generated outline's five points refused at one histidine's registration
generated:
  by: claude-code/0.8.0-alpha.18
  at: '2026-12-06T00:00:00Z'
verified:
- by: process:tests/tier1/validation/test_paper_comparison.py::test_the_papers_and_the_measured_columns_read_in_si_and_our_sign
  at: '2026-12-06T00:00:00Z'
---

## The first comparison with the paper, ClyA-AS at 27 points (WP7.17)

Until Phase 7's close the program had solved ClyA-AS only as five frozen cases, on the published mesh and with no
fixed charge. The close solved the paper's own pore: the shipped reference outline, meshed by stage 6 at the
published mesh's 44,316 elements, with the paper's 50 charge frames, PDB2PQR 2.1.1 at pH 7.5, −72 e, in the frozen
cases' electrolyte, physics and numerics, stabilisation `none`.[^plan] The 27 points are 0.05, 0.5 and 3 M at ±200,
±150, ±100, ±50 and +10 mV. `python -m nanopnp_dev.paper` writes the cases and reads the paper's table and the
measured currents in SI and in the program's sign [tested: test_the_papers_and_the_measured_columns_read_in_si_and_our_sign].

That comparison read the two tables in the author's archive. Since WP12.02 the tool reads the committed copies,
`currents-epnp-ns.csv` and `measured-currents.csv` in `data/reference/clya-as/`, whose rows are the author's byte for byte
[tested: test_ver156_a_row_of_each_table_of_currents_is_the_authors].

### Against the paper's COMSOL values

Every point converged. Relative to the paper's values (`fluxes_v8_NaCl_ePNP-NS_…csv`, COMSOL 5.4) [verified]:[^record]

| Quantity | Largest difference | Where |
|---|---|---|
| Current and conductance | 1.2 % | 0.5 M, +200 mV; every 0.05 M row within 1.0 %, every 3 M row 1.1 % |
| Transport number, absolute | 0.0019 | 0.05 M, +200 mV |
| Water flow | 1.1 % | 0.05 M, +100 to +200 mV |
| Rectification, `\|I(+V)\| / \|I(−V)\|` | 1.5 % | 0.05 M, ±200 mV, 1.664 against 1.640 |

The program's current is the larger in magnitude at every row but 0.05 M from −200 to +10 mV, and the gap grows with
the salt: about 0.1 to 1.0 % at 0.05 M, 0.6 to 1.2 % at 0.5 M, 1.1 % throughout at 3 M.[^record] The 3 M rows
clamp the Na⁺ concentration correction at its 5.3 M fit limit at 1,517 to 2,321 samples, where the double layer's
peak exceeds it.

### The gap is not this mesh's

At 0.5 M and +50 mV, three meshes of 44,316, 64,398 and 95,852 elements, `Session.mesh_error` at a ratio of 1.25: the
current moves 0.003 % across them, the verdict `no-order` and the bar 2.2 × 10⁻¹⁴ A, 0.009 % of the current, against
a 1.0 % gap from the paper at that point [verified].[^record] A refinement of the program's mesh does not close the
gap, so it lies in what differs between the two programs beyond the mesh's size: the element choice, the reference
model's own discretisation and its mesh, which Phase 12's VAL-16 examines.

### Against the measured currents

At the 21 rows from −150 to +150 mV with a measurement (`fluxes_exp_25C.csv`), the program's current is within 0.1 to
19.1 % of the measured mean and the paper's within 0.4 to 19.2 %; the largest, 0.05 M at +10 mV, where the current is
7.3 ± 0.8 pA [verified].[^record] At 0.5 and 3 M the program's current lies nearer the measurement than the paper's
at every row but 0.5 M at +150 mV. These are bands, not a verdict: the measurement has no agreed tolerance before
Phase 12 (RUL-7.17-3).

### The program's own outline: one histidine

The same five frozen points on the outline that stages 1 to 5 build from the trajectory were refused at the charge
step: the paper's frames do not register to the trajectory at CG of HIS 292 of chain C, 1.06 Å off, in 33 of the 50
frames.[^rev] The registration's check refuses as it should; the 27 rows on the reference outline check no residue
and stand.

### The cost

One worker on 24 cores: 3,074 s for the 27 points, at 3.75 GiB at peak; 2,708 s and 7.71 GiB for the three-mesh bar;
1.6 hours in all, against a projection of 3.1 to 3.9.[^plan]

[^plan]: WP7.17 plan, D1 to D7 and the Outcomes of items 1 and 2 (`records/plans/phase-7/wp7.17-the-close.md`),
    `linux-x86_64/X86_V3`, NGSolve 6.2.2608, P2 potential, concentrations and velocity, P1 pressure.
[^record]: `docs/project/paper-comparison.json`, `rows`, `rectification` and `mesh_error`, schema
    `nanopnp/paper-comparison/v0.8`, run on the twin of `bbc6ec16` before the rebase onto `main` (the record's
    `commit`); its tables in the Phase 7 plan's *End-of-phase report*.
[^rev]: `records/project/review/REV-7.17-1.md`.
