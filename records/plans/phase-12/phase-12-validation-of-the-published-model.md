# Phase 12 (Validation of the published model): the program reproduces the paper, and each run says how far it was checked

**Status: planned, not started. Eight packages, WP12.01 to WP12.08, planned on 29 December 2026 by Opus 5.6 at `xhigh`
effort, the author's choice for this session (RUL-P12.1-1 to RUL-P12.1-12), and reviewed the same day
([the report](../../code_reviews/pr1185.md)). Release: v0.10, or the next minor version if Phase 15 closes first
(§2.7).**

## In brief

**What changes.** Version 0.10 is the first release whose numbers were checked against your paper and against your
measured currents. Every run says whether it is validated, extrapolated or outside, and why. PlyAB is solved as a second
pore. The water stands still at 0 mV in the classical model, as it should. The program can be installed from PyPI and
cited by its own DOI, and a tutorial works on ClyA with its charge.

**Cost.** About 14 sessions, 71 agent hours and 93 times you act, against 9, 41 and 58 first estimated: PlyAB, the split
into smaller steps, and the two small extras you chose make the difference. The runs take about 10 to 20 machine hours.
Small files made from your data on both pores become public, and that cannot be undone.

**What could go wrong.** Correcting the water may move stored numbers, which you then approve. The match with the paper
may miss its mark, which holds the release and comes to you. A measured current may be missed, which narrows the range
called validated and holds nothing. The paper's solves at 5 M may fail on a protein pore, as they did on another one.

**Your call.** Will you merge this plan? *Recommendation:* yes, since each package comes back to you with its own plan.
Which two salts did PlyAB's measurement near zero voltage use, and on which side was each? *Recommendation:* tell us
before the fifth package, or that measurement is left out.

## Context

`SPECIFICATION.md` governs. Identifiers here are pointers, and the rulings are this round's, RUL-P12.1-1 to RUL-P12.1-12
([the record](../../../specification/history/phase-12.1-validation-of-the-published-model-planned.md)), on those of the
re-plan (RUL-p1150-3, RUL-p1150-7, RUL-p1150-13). [The input note](../sessions/phases-6-to-11.md) gathered the content;
where it differs from a ruling, the ruling holds.

Phase 12 answers one question: **does the program solve the published model, and where does that model agree with
experiment?** Its gate is §8.1's. It opens the main line and builds no new physics.

True of the codebase today:

- **The paper's pore was solved once, and nothing gates it.** `nanopnp_dev/paper.py` writes the cases and sets 27 points
  beside the paper and 21 beside the measurements (`docs/project/paper-comparison.json`): the current within 1.2 % of
  the paper's, and off the measured one by 13, 2.4 and 1.6 % (root mean square) at 0.05, 0.5 and 3 M. Its reference
  files are the author's, so the `tier3` job of `.github/workflows/ci.yml` skips and may fail without effect, and
  `tests/tier4/` holds no test.
- **The in-pore averages exist in a test alone.** `tests/tier2/mesh/test_axis_weight_order.py` `_in_pore` gives the
  ions' averages and the mobile charge with its wall and bulk parts. No library function, record key or `outputs` word
  does, and nothing gives the peak of the radially averaged potential, though `post/sections.py` `section_values`
  averages a field over a height.
- **The ions' force on the water is written as charge times field** (`physics/flow.py` `ionic_force`), on a velocity of
  second order and a pressure of first (`physics/coupled_model.py`). No test holds the water at rest at a charged wall.
  At equilibrium in the classical model this force is a pure gradient, which only a pressure can balance.
- **A run's deviations are recorded, and its conditions are compared with nothing.** `io/defaults.py` `deviations` lists
  each switch off its default. No code compares a salt or a voltage with a range, and no field of the manifest names the
  pore's origin.
- **The paper's charge frames do not fit the program's own outline** at one histidine (REV-7.17-1), so ClyA-AS was never
  solved with its charge on an outline that the program drew.

Read in the headers of the author's files on 29 December 2026 (RUL-P12.1-1): the pore averages cover 5 mM to 5 M and
±500 mV as integrals over a volume of 384.0 nm³, of which 129.5 nm³ is the wall layer. They come from the reference
model's version 6 and the currents from version 8. At 5 mM and −200 and +50 mV the versions' currents differ by less
than 0.01 % and their water flows by 0.7 %.

Read in PlyAB's files the same day (RUL-P12.1-4), all in NaCl at 25 °C: measured currents of the E2 and R variants at 1
M and of R at 0.3 M, each from −200 to +200 mV in steps of 10 mV, those at 0.3 M without a standard deviation; a current
near zero bias for each variant between unequal reservoirs; the atoms with their charges of both variants; the reference
model's own outline of the E variant, and its currents and flows from 150 mM up. The two files that hold E2's currents
at 1 M are mirrored, and R's agree. The one beside the simulation, `plyab_exp_current.csv`, has the right sign (the
author, 29 December 2026): −3,112 pA at −200 mV. The simulated currents agree with it, larger at negative voltage for E2
and at positive for R.

Risks: RSK-09 is measured by WP12.03 and RSK-22 lessened; the phase opens none.

Excluded: new physics, Phase 13's; the analyte's forces on PlyAB, Phase 11's (OPN-03); the field-by-field comparison
with COMSOL exports, kept and not required (VAL-01 to VAL-04); the JOSS paper, Phase 17's (RUL-P12.1-5); FraC and the
series against pH, which Phase 17 takes with whatever data have arrived (RUL-p1150-6).

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| Two comparisons, two jobs | The paper's simulation gates the release; the measured currents set the validated range | A gap to experiment can be the model's own limit, which no code change mends (RUL-P12.1-7) |
| The marks against the paper | The difference between our own runs in our settings and in the reference model's, with rounding and mesh error, judged on new points | 27 results are known, so a mark chosen now would rest on them (RUL-P12.1-3) |
| The marks against experiment | Two standard deviations or 5 %, whichever is larger | The spread between pores, and the uncertainty of the wall (RUL-P12.1-7; §7.5) |
| Where it runs | On GitHub, from small committed files: a few points nightly, the full set before a release | A check that needs one computer stops being run (RUL-P12.1-2) |
| The order | The water; the averages and files; ClyA; its own outline; PlyAB; the classes; the tutorials; the close | Each result rests on the one before (RUL-P12.1-8) |
| The second pore | PlyAB, gating nothing | The author named it, against the recommendation (RUL-P12.1-4) |
| A run's class | Physics, salt, conditions and pore, with one limit on the conditions for every pore | It claims what was measured (RUL-P12.1-6, RUL-P12.1-10) |
| JOSS | At v1.0 | RUL-P12.1-5, against the recommendation |
| Two extras | HOLE's radius beside ours; an optional spline, off by default | RUL-P12.1-9, against the recommendation |

## Conventions established by earlier phases

- **A mark is registered before its number is known, and a miss is fixed or put to the author** (RUL-P7.1-8). **A moved
  walk of VER-62 is re-pinned by the author's ruling** (G10).
- **Each solve names its stabilisation mode**, and the validated one is `none` (NUM-12, NUM-13; §7.4).
- **A departure from the validated model is a switch, off by default** (FR-25), and **fitted numbers are data**.
- **Tier 2 is mended before a Tier 3 gap is read** (§7.1), and **the model is never tuned to close one** (RSK-09).
- **A pore average is a volume average** (ruling 6; G6). **The current is positive from trans to cis** (§6.7).
- **A capability is a library capability first** (BC11), and **a shell computes no physical number** (QR-13).
- **The author marks rendered screens through `/np-gui`** (AJ8).

## Work packages

Each package claims its `VER-` items at its own plan, numbered on from VER-134 or from what Phase 15 has taken by then.
No package waits on another stream; the wait that §8.1 set, the fifth part of WP0.1151, is met. Phase 15's trust summary
shows FR-49's class once WP12.06 has merged. Where both phases change a file, the later merge rebases.

### WP12.01 — The water at rest (REV-0.1127-3, NUM-04, PHY-08; RUL-p1150-13)

- **Scope:** Why the classical model `pnp-ns` moves the water at 0 mV between equal reservoirs, and its repair. The
  cause is not known. The plan ranks the candidates and says what each result leads to: rounded rims, which the author's
  answer A3 tests first; the pressure freed of the ions' ideal osmotic part, which leaves in the force only what no
  pressure can balance; a pressure of second order; a pressure-robust test function; one more quadrature order (NUM-07's
  NOTE). Spike 5a's estimates of the second candidate on a cylinder, 12 to 19 % better at 0.1 M and worse at 1 M, are of
  another model and are a warning, not a result. The least change that meets the bound is taken.
- **Rounded rims change the pore's outline,** and VAL-16's gated leg solves on the reference's (§5.2.1), so that only
  the solver differs. They are measured first and not taken where the solver change is enough (RUL-12.01-1). If rounding
  alone meets the bound, the author rules, before WP12.03, on which outline that leg solves.
- **If the pressure changes its meaning,** every reader of it is given back the physical one: the exports, the maps, the
  forces on a body and the stored field norms (`post/export.py`, `plot/data/fields.py`, `post/forces.py`,
  `solve/stage.py`).
- **Proposed test, Tier 2:** at rest in the classical model on a charged pore, on a series that refines every triangle
  evenly, the fastest water and the flow rate each below a bound and falling at a registered order. The bound is a share
  of the flow at the smallest bias that is compared, argued before the first run. The full model's flow at 0 mV is
  reported and not gated, since its corrections break the Einstein relation (PHY-14); the reference model's own is in
  the author's tables.
- **Moved numbers:** the package re-pins VER-62 and VER-80 once, by the author's ruling, with old and new values side by
  side.

### WP12.02 — The pore's averages, and the reference files (VAL-16, VAL-17; RUL-P12.1-1, RUL-P12.1-2)

- **Scope:** Library quantities, each a record key and a word of `outputs`: each ion's average over the pore, the mobile
  charge with its wall and bulk parts at 0.5 nm, the radially averaged potential with its peaks, and the flow over the
  bias. The pore's region is read from the mesh of any pore, not from ClyA's numbers. The paper's tables and the
  measured currents are committed with source, unit and sign. The charge file is made from the 50 frames.
- **The charge file's form is open.** A gridded table can be refused on our mesh as the delivered one was, because the
  mesh under-resolves it (PHY-19's NOTE; VAL-15). So the package first shows a form that the program accepts and whose
  charge it conserves. If no small file meets QR-03, the author rules on the gated leg's charge before WP12.03.
- **Settled here:** OPN-01, from the potential's map at 0.15 M; and the reference's continuity row, from the model
  report, which is put to the author (PHY-07's NOTE; RUL-7.09-1). A change of the default would move the water flow by
  about 10⁻⁴ and re-pin stored numbers.
- **Proposed tests:** Tier 1, each average of a field with a closed form over a cone and a cylinder; the tables'
  readers. Tier 2, our pore volume and wall layer against 384.0 and 129.5 nm³, and the committed charge file's charge on
  the mesh within QR-03's 0.1 %. Tier 3, once and recorded, the charge file against the frames: the charge within 0.1 %
  and one point's current within a bound registered first. It reads the archive, which Tiers 1 and 2 may not (§7.1).
- **It runs partly on the author's computer,** where the frames are.

### WP12.03 — ClyA-AS against the paper and the measurements (VAL-07 to VAL-10, VAL-16, VAL-17, QR-02, QR-05)

- **Scope:** First the marks, from a few points solved in both settings, committed before any comparison. Then the new
  points against the paper; the classical model and the three ablations; every measured current; the reversal potential
  between 1 M and 0.15 M beside the measured selectivity (VAL-09, FR-48). The nightly leg and the release's full set.
  The validated range as a data file.
- **Settled here:** grad-div under the density continuity, if that switch is on in any run (REV-7.09-1); and how a range
  is drawn around points of which some miss.
- **Tier 3 and Tier 4 legs:** all of them. A gap that appears under one ablation alone is attributed to that correction.
  A point that the packing gate refuses at 5 M is reported here, solved again under WP12.04 and judged at the close.
- **Its time on GitHub is measured first.** Two solves on the reference mesh took 17 to 27 minutes on a Linux runner,
  the `tier3` job ends at 60 minutes, and it may fail without effect. The plan sizes the nightly leg and splits the full
  set over jobs by that measurement, in a job that can fail the run.
- **When the full set runs is settled here.** Each package's merge gets a tag, and `release.yml` then runs `ci.yml` with
  `full: true` on it. Left so, every package's merge would pay for the full set, and the close's miss would be found
  with v0.10.0 already tagged. So the set runs on the close's tree before it merges, and on no alpha's tag.
- **Proposed test:** the gated leg fails on a planted error of twice the current's mark, and on a missing file.

### WP12.04 — ClyA-AS on the program's own outline, and the edges of the range (VAL-16, VAL-17, FR-17, REV-61)

- **Scope:** The histidine first (REV-7.17-1), then the recorded leg on the outline of stages 1 to 5. Example 07 at its
  default sizes (REV-46). The refused corners at 5 M and the disagreeing routes at 0.005 M on meshes that resolve the
  wall (REV-7.15-1 to REV-7.15-3): if a resolved solve is still refused, the author rules on FR-17's envelope or
  PHY-06's gate. The plan-time wall check on generated meshes (REV-64); the outline's settings in a reference case's
  identity, whose split the author rules (REV-p979-1); HOLE's radius beside ours, with HOLE vetted and used by the check
  alone (CON-09); the spline, off by default and recorded as a deviation when on.
- **Proposed tests:** Tier 1, the spline reproduces a circle's arc within a bound and moves no key while off; two
  outlines give two identities. Tier 2, the wall check at plan time.
- **It runs partly on the author's computer,** because stages 1 to 5 read the trajectory, which stays in the archive.
- This is the largest package. Its plan offers the author a stack of two parts: the runs; then the additions.

### WP12.05 — PlyAB, a second pore (VAL-07, VAL-08, OPN-03; RUL-P12.1-4, RUL-P12.1-11)

- **Scope:** Both variants, E2 and R, which differ in charge on nearly one outline, so that the pair tests the charge.
  First E2 on the reference model's outline, beside that model's own currents, as ClyA was; then both on the outline
  that the program draws from the author's structures, 13-fold and wider than ClyA. The currents beside the measured
  ones at 1 M and, for R, at 0.3 M, on §7.5's marks, reported and gating nothing; where no standard deviation is given,
  5 % alone. The current near zero bias between unequal reservoirs, once the author names the two salts (FR-48). What
  the files answer of OPN-03, handed to Phase 11.
- **E2's currents** are read from `plyab_exp_current.csv`, whose sign the author confirmed; the mirrored file is not
  used.
- **What becomes public** (RUL-P12.1-11): the measured currents, the reference model's currents and outline, and one
  charge file for each variant, committed as ClyA's are. The leg on the outline that the program draws reads the
  structures, which stay with the author, so it runs once and is recorded.
- **Proposed test:** none beyond the comparison; a fault found in a stage gets its own test there.

### WP12.06 — The class of each run (FR-49; RUL-P12.1-6, RUL-P12.1-7, RUL-P12.1-10)

- **Scope:** The class with its reason in the run record and the manifest, from the range's data file; in
  `nanopnp inspect`, a sweep's dataset, Analysis and Study's table; the guide's page. A run recorded earlier reads *not
  classed*.
- **Proposed tests, Tier 1:** a run of each class; each edge of the range on both sides; a switch off its default is
  outside; another pore is extrapolated within the compared conditions and outside beyond them; moving the range moves
  the class of a new run and never of a stored one.

### WP12.07 — The tutorials, PyPI and the DOI (QR-15; RUL-P12.1-5)

- **Scope:** Two tutorials: ClyA-AS's current–voltage curve from the committed files, and a user's own structure from
  the entry to a classed run. The validation page, generated from the records; the release workflow's upload to PyPI and
  the DOI's archive, each tried on the services' test sites first; the install pages. The first tutorial's files stand
  where GitHub's download keeps them, which leaves out `tests/` (`.gitattributes`).
- **Verified by** VER-45, VER-46 on the first tutorial, and a trial upload installed on the three platforms.

### WP12.08 — The close

The interactive pages are computed again here, with `numerics.log_variables: true` written into
`docs/explainers/clya.case.yaml` first (RUL-12.01-8; WP12.01's D14).

- **Scope:** Each open decision resolved or carried, the full set and the numbers below on the package's own tree, the
  end-of-phase report, the `CHANGELOG.md` section and `CITATION.cff` with the DOI.
- The repository tags each merge in merge order, and this package's merge takes the release tag alone (§8.4.1).
  `/np-ship phase 12` ships it.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 | The data, where the check runs, the marks, the second pore, JOSS, a run's class, what the measurements decide, the order, the extras | **Settled by the author, 29 December 2026** (RUL-P12.1-1 to RUL-P12.1-10) |
| 2 | The bound of the water at rest, the repair, and the re-pin | **Bound and repair settled, 30 December 2026**, before the first run: VER-138, and a change in the solver on the present outline (RUL-12.01-1). The author rules the re-pin at WP12.01's build |
| 3 | Whether the coupled models gain a quadrature order (NUM-07's NOTE). It moved no compared number by more than 1.7 × 10⁻⁷, so the comparison cannot judge it | **Settled by the author, 30 December 2026:** every model gains it, at WP12.01 (RUL-12.01-2) |
| 4 | Which continuity the model states | The author, at WP12.02, from the reference's model report |
| 5 | How the parts of a mark are added; the mark of VAL-10's *same order*; which points are solved; how a range is drawn around a miss; which points run nightly | WP12.03's plan, before any run. The fallback marks are settled (RUL-P12.1-3, RUL-P12.1-12) |
| 6 | Whether a solve that stays refused at 5 M narrows FR-17 or changes PHY-06's gate | The author, at WP12.04 |
| 7 | Which of the outline's settings name a reference case | The author, at WP12.04's plan |
| 8 | The sign of E2's voltage | **Settled by the author, 29 December 2026:** as in the simulation and the file beside it |
| 9 | The two salts of the measurement near zero bias, and the side of each | The author, before WP12.05 |
| 10 | Whether PlyAB becomes a checked pore, for which salts, and whether one variant can stand for the other | The author, at WP12.05's result |
| 11 | The class at another temperature, of a pore narrower than ClyA-AS's 3.3 nm, and on a coarse mesh, which is no switch and so no deviation; and how a run's pore is recognised as the checked one | WP12.06's plan, which asks the author |
| 12 | Whether small files made from PlyAB's data may be public | **Settled by the author, 29 December 2026:** yes, as ClyA's (RUL-P12.1-11) |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| The paper's data, the measured currents, the frames and the model report | WP12.02 | Supplied, 29 December 2026 (RUL-P12.1-1) |
| One session on the computer that holds the frames, because they are too large to pass through the connection to the author's cloud folder | WP12.02 | The package commits the tables, and the charge file waits; with it WP12.03 |
| A session on the computer that holds the trajectory, for the recorded leg and the refused histidine | WP12.04 | The leg on the program's own outline waits, and with it criterion 9 |
| PlyAB's files | WP12.05 | Supplied, 29 December 2026, but for the large files' stored copies, which were still uploading (RUL-P12.1-4) |
| The two salts of PlyAB's measurement near zero bias, and the side of each | WP12.05 | That measurement is left out |
| Rulings on a re-pin, the continuity row, the refused solves and the identity's settings | WP12.01, WP12.02, WP12.04 | The package waits |
| A verdict on the digest of the screens that show the class, and of the spline's control | WP12.04, WP12.06 | The package waits |
| Accounts on PyPI and on the archive that gives the DOI, linked to the repository, and the authors and licence of the record | WP12.07 | The release is tagged without them, and QR-15 stays open |
| Merges | Each package | It waits |

## Verification

```bash
.claude/hooks/gate.sh run
uv run just docs
```

| Package | Tier | Identifiers |
|---|---|---|
| WP12.01 | 2 | The water at rest; VER-14, VER-18, VER-22; VER-62 and VER-80 |
| WP12.02 | 1, 2, 3 | The averages against closed forms; the reference files; QR-03 on the charge file; that file against the frames, at Tier 3 |
| WP12.03 | 3, 4 | VAL-07 to VAL-10, VAL-16, VAL-17 |
| WP12.04 | 1, 2, 3 | The recorded leg; the spline; the identity (VAL-03); the wall check (NUM-34) |
| WP12.05 | 4 | VAL-07 and VAL-08 on PlyAB, recorded |
| WP12.06 | 1 | FR-49's classes and their edges |
| WP12.07 | 2 | VER-45, VER-46 |
| WP12.08 | none new | The full set on the close's tree |

**The phase is complete when** (§8.1's gate; a miss is fixed, or put to the author before the package merges):

1. **Tiers 1 and 2 pass on Linux, macOS and Windows,** Python 3.12 to 3.14, on the close's own full run. No waiver.
2. **The water is at rest** in the classical model at 0 mV within WP12.01's bound, and falls at its registered order. No
   prediction: the cause is open. Before the repair the fastest water is 5.6 mm/s.
3. **Stored numbers move once,** in WP12.01, or once more on the author's ruling of the continuity row; every other
   package holds VER-62 and VER-80 to 10⁻⁸. Predicted for the rest: at most 3 × 10⁻¹², Phase 6's largest. A miss is
   reverted.
4. **VAL-16 passes on new points** within the marks measured first. Predicted from the 27 known points: the current and
   conductance within 1.2 %, the transport number within 0.002, the water flow within 1.1 % and the rectification within
   1.5 %. On a miss the cause is sought in the ablations and the reference's settings, and the author rules; no mark is
   argued again.
5. **VAL-17 passes** the same way. Predicted for the potential and the averages: nothing, since none was compared.
6. **VAL-10 passes:** the classical model over-estimates the current as the paper's table does, in the same direction at
   each point and within the mark that WP12.03 registers before the run.
7. **Every measured current of the author's file is compared,** its verdict recorded, and the validated range drawn by
   the registered rule. The 21 known points pass. A miss is reported and holds nothing (RUL-P12.1-7).
8. **The nightly leg and the release's full set run on GitHub** from the repository alone, skip nothing, and fail on a
   planted error of twice the current's mark.
9. **ClyA-AS is solved on the program's own outline,** and each refused corner converges on a resolving mesh or has the
   author's ruling.
10. **PlyAB is compared** at every measured current of R, and of E2 at 1 M. Predicted from the reference model's
    own currents, read after the marks were ruled: at 24 sampled points, every 50 mV, it lies within the marks at 21 and
    misses three at +150 and +200 mV, by 5.3 to 6.2 %.
11. **Every new run carries its class and reason,** by WP12.06's tests.
12. **The first tutorial runs from the committed files** (VER-46), and the trial package installs on the three
    platforms.
13. **Each review item the phase owns is `fixed` or ruled; each open decision is resolved or carried;** and **each
    package is reported** with its sessions, agent hours and touches against this plan's 14, 71 and 93.

## End-of-phase report

The close fills these in, each with what gives it:

- The platforms (criterion 1): the close's full run.
- The water at rest, mesh by mesh, and the full model's flow at 0 mV (criterion 2): WP12.01's test.
- The re-pinned walks, old and new, and the largest drift since (criterion 3): VER-62 and VER-80.
- Each mark with its parts, and each new point beside the paper (criteria 4 to 6): the comparison's record.
- Each measured current beside ours, the misses and the validated range (criterion 7): the same record.
- The nightly leg's and the full set's time on GitHub (criterion 8): their runs.
- ClyA-AS on the program's own outline, the refused corners and HOLE's radius (criterion 9): WP12.04's record.
- PlyAB beside its measurements (criterion 10): WP12.05's record.
- The DOI, the PyPI version and the installs (criterion 12): WP12.07's record.
- Each package's sessions, agent hours, touches and first window (criterion 13): `.claude/scripts/usage.py --summary`.
