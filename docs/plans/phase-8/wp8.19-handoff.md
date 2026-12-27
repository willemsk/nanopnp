# WP8.19 hand-off, implement, item 52's checkpoint: every mark is measured and the report is next

- **Step:** Implement, part 4 of the stack (D2), at item 57. Items 57 and 58 are open.
- **Done:** on `633ae41`: `f7e094f` fix: Analysis's exactness mark reads the page as it is ruled since WP8.12; `4e44bb0`
  docs: the card's second measure meets criterion 7, and REV-258 closes; `26e127d` docs: every mark measured again at the
  close, and K4 met; this one.
- **Measured:** every number is in [the audit](../../design/audit/wp8.19.json), each with its line and commit. For the
  report's lines on sizes, taken on `26e127d` and held nowhere else:
  - Hand-written lines (`.ts`, `.tsx`, `.css`): the host (`web/src`) 18,702; the plugins: views 11,878, study 1,065,
    library 987, console 950, analysis 437, about 127, molecular 84, meso 69, continuum 66, physics 54.
  - Built bytes: `gui/workbench/static` 13,146,075 in all; the plugins: views 10,877,244, study 21,524, console 20,014,
    library 19,269, analysis 6,583, about 3,588, molecular 1,163, meso 873, continuum 814, physics 783. The wheel is
    6,260,167 bytes.
  - Versions: React 19.3.1, React Aria Components 1.23.0, Lumino's widgets 2.11.0 (patched), plotly.js 4.3.1, Mol\*
    5.13.1, vtk.js 38.2.13; Chromium 159.0.8154.112. The plugin interface is version 0.
- **Decided,** for every helper until part 4 ends: the author is away since the evening of 26 December and wrote: "I will
  go to bed now. Work autonomously. Take decisions using your best judgement, and in the long-term usability and
  maintainability of the program." The main session answers an `ASK`, recorded as its choice on that delegation, never as
  the author's ruling. Merging remains the author's alone.
- **To tell the author:** REV-8.19-7 (medium). K3 once left LYS 8 in *Charge edit*'s box where GLU 129 was typed. An
  earlier note called it a slip beside another lane; it was a wrong residue. It held in the eight theme runs since, and
  105 tries in a component test did not repeat it, so its cause is not known.
- **The card:** two runs of RUL-8.19-9 are unused, and none is needed.
- **Results,** in `<git common dir>/wp8.19/`, untracked: `audit/`, `audit-keys-final/`, `speed/` (Analysis's first take in
  `speed/first/`), `card/`, `card-2/`.
- **Tools:** browser tests need `NANOPNP_REQUIRE_BROWSER=1` and
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. Run `uv run just web` after a change under
  `web/`.
- **Open:** nothing.
- **Next:**
  1. Item 57: fill *End-of-phase report* at the end of `phase-8-the-workbench-rebuilt.md`, line by line, in the form of
     [Phase 7's](../phase-7/phase-7-library-foundations.md). Say what was measured where and on which commit:
     - the trial's marks name `docs/design/trial/report.md`, and WP8.02's `docs/design/trial/map-report.md`;
     - the marks, the card's too, from the audit; the walks from `wp8.19-criteria.md` and `wp8.19-ledger.md`;
     - what today's shell did, from WP8.13's plan; the verdicts, from the ruling records and the digests' plans;
     - each criterion's test, from the phase plan's *Verification*; the cost, from the pull requests' **Measured** lines;
     - the platform legs, QR-07's whole solve, the fold and `CITATION.cff` are the ship's, and the report says so;
     - the next step is `/np-plan project`, with each review item carried to it.
  2. In the same item: `docs/project/speed-up.json` holds a speed-up between two machines (`pardiso.against_umfpack`,
     0.54: `pardiso` on 4 cores of a Xeon, `whole` on 24 of a Ryzen). Time `whole` again, or say that they cannot be
     compared. Bring the card's row of *What the author supplies* up to date.
  3. Item 58, from its own list in the plan; REV-258's and REV-8.15-2's fixes need no line beyond item 50's.
