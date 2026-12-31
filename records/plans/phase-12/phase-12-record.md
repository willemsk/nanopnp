# Phase 12 plan: the record

Entries of [the Phase 12 plan](phase-12-validation-of-the-published-model.md) as they stood before an amendment, copied
verbatim (§8.2.16 R4). Read it on demand; the plan states what holds now. A later amendment appends a dated section below

---

## Amended 31 December 2026 (RUL-12.02-1, RUL-12.02-3)

### WP12.02 — The pore's averages, and the reference files (VAL-16, VAL-17; RUL-P12.1-1, RUL-P12.1-2)

- **Scope:** Library quantities, each a record key and a word of `outputs`: each ion's average over the pore, the mobile
  charge with its wall and bulk parts at 0.5 nm, the radially averaged potential with its peaks, and the flow over the
  bias. The pore's region is read from the mesh of any pore, not from ClyA's numbers. The paper's tables and the
  measured currents are committed with source, unit and sign. The charge file is made from the 50 frames.
- **The charge file's form is open.** A gridded table can be refused on our mesh as the delivered one was, because the
  mesh under-resolves it (PHY-19's NOTE; VAL-15). So the package first shows a form that the program accepts and whose
  charge it conserves. If no small file meets QR-03, the author rules on the gated leg's charge before WP12.03.
- **First:** the pins of macOS and Windows, folded in from the records that their runs print (REV-12.01-1).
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

## Amended 31 December 2026 (RUL-12.02-4)

### WP12.02 — The pore's averages, and the reference files (VAL-16, VAL-17; RUL-P12.1-1, RUL-P12.1-2)

*Planned 31 December 2026.* [The plan](wp12.02-the-pores-averages-and-the-reference-files.md) (FR-61, VER-154 to VER-157;
RUL-12.02-1 to RUL-12.02-3).

- **Scope:** Library quantities, each a record key and a word of `outputs`: each ion's average over the pore, the mobile
  charge with its wall and bulk parts at 0.5 nm, the radially averaged potential with its peaks, and the flow over the
  bias. The pore's region is read from the mesh of any pore, not from ClyA's numbers. The paper's tables and the
  measured currents are committed with source, unit and sign. The charge file is made from the 50 frames.
- **The charge file** is a map at 0.02 nm that a case has deposited (`inputs.charge.deposit`), a setting for any supplied
  map (RUL-12.02-1). It is shown once against the frames, on the author's computer.
- **Mass conservation becomes the default** (RUL-12.02-3), with grad-div made to agree with it (REV-7.09-1). The stored
  numbers are pinned again on the author's approval, and then those of macOS and Windows are folded in (REV-12.01-1).
- **Settled here:** OPN-01, from the reference's averaged potential at 0.15 M.
- **It runs partly on the author's computer,** where the frames are.
