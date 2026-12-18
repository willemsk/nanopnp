# WP8.24 hand-off, plan

- **Step:** Plan. The draft is committed and stops at *Putting the decisions to the author* (`np-plan/wp.md`);
  three questions are handed back as `ASK`.
- **Done:** This commit, `docs: WP8.24 plan draft`: `docs/plans/phase-8/wp8.24-the-results-extended.md`, through
  `### Open questions`.
- **Measured:** On `cylindrical_pore_case`, restored through `post.export.restored` and read by
  `post.qoi.indicator_currents` over eight bands inside the membrane's span (−3 to 3 nm), 0.02 to 0.6 nm wide: the
  total within 2.9 × 10⁻⁸ of the recorded `current_A` (3.617 × 10⁻¹¹ A), each species within 8.7 × 10⁻⁸ of it. A
  band at 3.5 to 4.5 nm: `IndicatorError`, 9.8% off unchecked. The recorded route gap: 3.3 × 10⁻¹⁰. The run: 0.8 s; a restore: 0.01 s; each band's
  currents: under 0.01 s. The draft: 2,540 words, 800 of them Grounding and 290 Implementation details.
- **Decided:** D9 (residuals by straight lines between solved points) is a close call decided by the plan; the
  `ASK` brief says so, and an objection from the author makes it a ruling. Nothing is defined yet: VER-114 is the
  next free number, and `specification/history/wp8.24-the-results-extended.md` does not exist. The stream's
  `current.md` is untouched. The words outside Grounding and Implementation details are already 1,400 of the 1,650
  allowed, before the work items, *Verification* and *Out of scope*: under "One package" the report says the caps
  are exceeded by the count of the decisions, and D13's ruling covers it.
- **Open:**
  1. "WP8.24, the results extended, is entered in the Phase 8 plan as one step holding nine additions to Analysis.
     Planned out, it is about the size of the tree of results (WP8.12), and its plan runs past the length a plan is
     allowed, which the workflow settles by a split or by your ruling. Should it stay one package or become two?"
  2. "The Phase 8 plan promises the current through every cross-section, computed by the library's exact method and
     equal to the run's current (criterion 18). That method needs a section that separates the two electrodes,
     which holds between the membrane's two faces and fails in the reservoirs, where it was 9.8% off on the test
     pore and is refused. Where should the current through a section be offered?"
  3. "The package saves any plot as a figure for a paper: SVG, PDF or PNG, 85 or 175 mm wide, on white, with the
     run's fingerprints in the file. Today a view's Save PNG and Save SVG save the picture the browser drew. What
     should draw the new figure?"
- **Next:** Read the draft, then record the three answers as RUL-8.24-1 to RUL-8.24-3 in
  `specification/history/wp8.24-the-results-extended.md` with its `.holds.yaml` (`np-plan/rulings.md`), and replace
  each "**The author's (question n).** Drafted:" cell in D13, D4 and D10 with the ruled choice. Then follow
  `np-plan/write.md` from *Work items*.
  - If question 1 is answered "Two packages", run the phase amendment first (`np-plan/amend.md`): WP8.24 keeps D1
    to D7, and a new package after it, the next free number, takes D8 to D11.
  - If question 2 is answered "Between the membrane's faces only", amend criterion 18's second mark in the phase
    plan to "every cross-section between the membrane's faces", the old text to `phase-8-record.md`, and write
    VER-114's row with the 10⁻⁶ gate and the measure above. If it is answered "Also in the reservoirs", add the
    labelled sum and a NOTE on NUM-23; if "Leave it out", drop D4, the `current` key and the mark by the ruling.
  - If question 3 is answered "The browser's own picture", rewrite D10 and D11's figure half, drop
    `nanopnp project figure`, and vet a PDF library under CON-09 or drop PDF.
