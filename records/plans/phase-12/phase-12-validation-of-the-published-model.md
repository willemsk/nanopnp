# Phase 12 (Validation of the published model): the program reproduces the paper, and each run says how far it was checked

**Status: in progress. Delivered: WP12.01, WP12.02, WP12.03. Eight packages, WP12.01 to WP12.08, planned on 29 December 2026 by Opus 5.6 at `xhigh`
effort, the author's choice for this session (RUL-P12.1-1 to RUL-P12.1-12), and reviewed the same day
([the report](../../code_reviews/pr1185.md)). Release: v0.11, since Phase 15 closed first and took v0.10
(§2.7).**

## In brief

**What changes.** Version 0.11 is the first release whose numbers were checked against your paper and against your
measured currents. Every run says whether it is validated, extrapolated or outside, and why. PlyAB is solved as a second
pore. The water stands still at 0 mV in the classical model, as it should. The program can be installed from PyPI and
cited by its own DOI, and a tutorial works on ClyA with its charge.

**Cost.** About 14 sessions, 71 agent hours and 93 times you act, against 9, 41 and 58 first estimated: PlyAB, the split
into smaller steps, and the two small extras you chose make the difference. The runs take about 70
machine hours on GitHub, which are free. Small files made from your data on both pores become public, and that cannot be
undone.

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

### WP12.01 — delivered

*Delivered 30 December 2026.* [The plan](wp12.01-the-water-at-rest.md) (NUM-02 to NUM-04, NUM-07, NUM-14; VER-138;
REV-0.1127-3; RUL-12.01-1 to RUL-12.01-11). Live: a solution's `component("p")` is the physical pressure and `solved("p")`
the unknown, which leaves out the ions' osmotic part, so a new reader takes the first. A case with the flow solves for the
logarithms of the ions unless it says otherwise, and one that refuses them for third-order ions, at about twice the time
and memory. NUM-14's mode `willems2020` keeps the whole pressure and primitive ions, so its own false flow belongs in
WP12.03's marks. The full model's water still moves at 0 mV. WP12.08 writes `numerics.log_variables: true` into the interactive pages' case. At third order the force on an
analyte meets NUM-29's 0.1 pN only narrowly, which Phase 11 inherits (REV-8.19-1).

### WP12.02 — delivered

*Delivered 31 December 2026.* [The plan](wp12.02-the-pores-averages-and-the-reference-files.md) (FR-61, VER-154 to
VER-157; OPN-01, REV-7.09-1 and REV-12.01-1 closed; RUL-12.02-1 to RUL-12.02-7). Live: WP12.03 reads the committed files
through their index, sets the averaged potential beside `radial-potential.csv` at every salt and beside no printed peak,
and leaves out the last 0.1 nm at the wall as that file does. The charge file needs `inputs.charge.deposit: true`. The
measured currents are not corrected for the current at 0 V. The reference's water keeps neither its mass nor its volume,
so its flow stands up to 4.5 × 10⁻⁴ from ours by that alone. The source download holds 13.5 of its 15 MB (§7.6), which
leaves WP12.05 about 1.5 MB for PlyAB's files. The folded pins were not seen on macOS with Python 3.14, and VER-157 has
run on Linux alone, so the full run after the merge is the first of both.

### WP12.03 — delivered

*Delivered 1 January 2027.* [The plan](wp12.03-clya-as-against-the-paper-and-the-measurements.md) (VER-158; VAL-07 to
VAL-10, VAL-16, VAL-17; RUL-12.03-1 to RUL-12.03-6). Live: 160 of 1,835 comparisons with the paper miss, 17 of them from
WP12.04's run of the full set, and the author accepted them at their sizes, listed in
`src/nanopnp_dev/comparison/accepted.yaml` (RUL-12.03-5, RUL-12.04-8). Only the author's ruling adds to that
list, and a change that moves a result by more than 1 % of a mark past its listed size fails the night. `HELD` of
`comparison/sets.py`, which names a refused solve that a review item holds, is empty since WP12.04. WP12.05 gives the same
tool PlyAB. WP12.06 reads the range from `data/validation/clya-as.yaml` with `validated_range.load_range`, and its
`Grid.covers` holds RUL-12.03-2's rule, over a range that RUL-12.03-6 narrows. The validation page, since WP12.04, states each accepted miss
with its size; that no run has tested the likely cause of 143 of them, the fixed charge (REV-12.03-1); and that the cause
of the 17 at 4 and 5 M is not known (REV-12.04-1). No full set has passed on
GitHub yet: the one run failed on what was then neither accepted nor held, and passes when it is judged again. WP12.08
dispatches the full set on its own tree, about 24 machine hours, and `release.yml` refuses v0.11.0 without it. A later
change of `src/nanopnp/` outside its shells, or of `data/`, makes the set run again.

### WP12.04 — ClyA-AS on the program's own outline, and the edges of the range (VAL-16, VAL-17, FR-17, REV-61)

*Planned 2 January 2027.* [The plan](wp12.04-clya-as-on-the-programs-own-outline.md) (VER-160 to VER-163; RUL-12.04-1 to
RUL-12.04-8).

- **Scope, part 1, the runs:** The refused salts solve: a salt step that starts too full is split, and the packing limit
  stops only a model that gives ions a size (RUL-12.04-1). The full set of the comparison then runs again, with nothing
  held. Example 07's corners and its own point on finer meshes (REV-46, REV-7.15-1 to REV-7.15-3). The recorded leg on
  the outline of stages 1 to 5, drawn from the paper's 50 charge frames, with the paper's charge and with the program's
  own, and its radius beside HOLE's (RUL-12.04-3, RUL-12.04-5, REV-61); the refused histidine is traced on the way (REV-7.17-1).
- **Scope, part 2, the additions:** The wall check of generated meshes when a sweep is planned (RUL-12.04-4, REV-64), with
  REV-12.02-1; the settings that move the wall in a reference case's identity (RUL-12.04-2, REV-p979-1); the spline, off
  by default and recorded as a deviation when on (REV-61), with its switch in Meso.
- **Proposed tests:** VER-160 to VER-163.
- It runs in the cloud and on GitHub, and needs nothing from the author's computer. It arrives as a stack of two.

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
- **From the Monograph intake** ([§2](../sessions/monograph-intake.md#2-the-rest-of-the-bundle)), for the package's
  plan to take or leave: beside its class, a result says whether its current is the open pore's or a blocked one's. The
  program draws only open pores until Phase 11, but a mesh that the user brings can already hold an analyte
  (`mesh/ingest.py`). A third label, *preview*, is for an estimate that is not a solve, such as Phase 14's route on the
  open pore's fields, so the wording chosen here should leave room for it.

### WP12.07 — The tutorials, PyPI and the DOI (QR-15; RUL-P12.1-5)

- **Scope:** Two tutorials: ClyA-AS's current–voltage curve from the committed files, and a user's own structure from
  the entry to a classed run. The validation page, which WP12.04 started at the author's request (RUL-12.04-9):
  `src/nanopnp_dev/comparison_page.py` writes it from ClyA-AS's record at each build, with each accepted miss beside its
  size and the likely cause marked as untested (RUL-12.03-5). Extend that page, and make no second one: the recorded leg
  on the program's own outline, PlyAB, and the range that a run's class is read from. The release workflow's upload to PyPI and
  the DOI's archive, each tried on the services' test sites first; the install pages. The first tutorial's files stand
  where GitHub's download keeps them, which leaves out `tests/` (`.gitattributes`).
- **Verified by** VER-45, VER-46 on the first tutorial, and a trial upload installed on the three platforms.

### WP12.08 — The close

The interactive pages are computed again here, with `numerics.log_variables: true` written into
`docs/explainers/clya.case.yaml` first (RUL-12.01-8; WP12.01's D14). The 36 states of `docs/explainers/equations.json`
that the packing gate refused all lack the steric flux, so that gate no longer stops them (WP12.04, RUL-12.04-1). A note
in `docs/explore/equations.md` says so, and goes once the page is computed again.

- **Scope:** Each open decision resolved or carried, the full set and the numbers below on the package's own tree, the
  end-of-phase report, the `CHANGELOG.md` section and `CITATION.cff` with the DOI.
- The repository tags each merge in merge order, and this package's merge takes the release tag alone (§8.4.1).
  `/np-ship phase 12` ships it.

## Open decisions

| # | Decision | Owner and status |
|---|---|---|
| 1 | The data, where the check runs, the marks, the second pore, JOSS, a run's class, what the measurements decide, the order, the extras | **Settled by the author, 29 December 2026** (RUL-P12.1-1 to RUL-P12.1-10) |
| 2 | The bound of the water at rest, the repair, and the re-pin | **Bound and repair settled, 30 December 2026**, before the first run: VER-138, and a change in the solver on the present outline (RUL-12.01-1). **Re-pin approved by the author the same day** (RUL-12.01-9) |
| 3 | Whether the coupled models gain a quadrature order (NUM-07's NOTE). It moved no compared number by more than 1.7 × 10⁻⁷, so the comparison cannot judge it | **Settled by the author, 30 December 2026:** every model gains it, at WP12.01 (RUL-12.01-2) |
| 4 | Which continuity the model states | **Settled by the author, 31 December 2026:** mass conservation, by default (RUL-12.02-3) |
| 5 | How the parts of a mark are added; the mark of VAL-10's *same order*; which points are solved; how a range is drawn around a miss; which points run nightly | **Settled at WP12.03's plan, 1 January 2027,** before any run: the author ruled one mark for each quantity under the fixed ones, VAL-10's mark and the range's rule (RUL-12.03-1 to RUL-12.03-3), and that every salt of the tables is compared (RUL-12.03-4); the plan decided the rest (§7.4's and §7.5's NOTEs) |
| 6 | Whether a solve that stays refused at 5 M, or the classical model's at 3 and 5 M, narrows FR-17 or changes PHY-06's gate | **Settled by the author, 2 January 2027:** the gate stops only a model with the steric term, and FR-17 stands (RUL-12.04-1). A solve that the split ladder still refuses goes to the author at WP12.04 |
| 7 | Which of the outline's settings name a reference case | **Settled by the author, 2 January 2027:** those that move the wall (RUL-12.04-2) |
| 8 | The sign of E2's voltage | **Settled by the author, 29 December 2026:** as in the simulation and the file beside it |
| 9 | The two salts of the measurement near zero bias, and the side of each | The author, before WP12.05 |
| 10 | Whether PlyAB becomes a checked pore, for which salts, and whether one variant can stand for the other | The author, at WP12.05's result |
| 11 | The class at another temperature, of a pore narrower than ClyA-AS's 3.3 nm, and on a coarse mesh, which is no switch and so no deviation; and how a run's pore is recognised as the checked one | WP12.06's plan, which asks the author |
| 12 | Whether small files made from PlyAB's data may be public | **Settled by the author, 29 December 2026:** yes, as ClyA's (RUL-P12.1-11) |

## What the author supplies

| Item | Needed by | If it does not arrive |
|---|---|---|
| The paper's data, the measured currents, the frames and the model report | WP12.02 | Supplied, 29 December 2026 (RUL-P12.1-1) |
| A compressed copy of each of the six potential tables, below 10 MB a file, in the Drive folder that holds the frames (RUL-12.02-4) | WP12.02 | Supplied, 31 December 2026 |
| The word of whoever else has a say in the measured currents | WP12.02, before its files are pushed | The author agreed to publish them, 31 December 2026 (RUL-12.02-6) |
| One session on the author's computer, only if the check's two solves do not fit the cloud machine | WP12.02 | Not needed: both solves fitted the cloud machine |
| A session on the computer that holds the trajectory, for the recorded leg and the refused histidine | WP12.04 | Not needed: the 50 charge frames in the author's Drive hold the same atoms (RUL-12.04-3) |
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
| WP12.02 | 1, 2, 3 | VER-154 to VER-157: the averages against closed forms; a supplied map deposited; the reference files; QR-03 on the charge file. That file against the frames, at Tier 3. VER-62 and VER-80 pinned again |
| WP12.03 | 3, 4 | VAL-07 to VAL-10, VAL-16, VAL-17 |
| WP12.04 | 1, 2, 3 | VER-160 to VER-163: the split salt step and the limit; the spline; the wall check at planning; the leg's structure and HOLE's radius. The recorded leg of VAL-16 and VAL-17, the full set again, and the identity (VAL-03) |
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
   argued again. It missed, and the author accepted the misses on record (RUL-12.03-5; §7.4's NOTE): it passes where no
   other or larger miss appears.
5. **VAL-17 passes** the same way, with its accepted misses. Predicted for the potential and the averages: nothing, since none was compared.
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
