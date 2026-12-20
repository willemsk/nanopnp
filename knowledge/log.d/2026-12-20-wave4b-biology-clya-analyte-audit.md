---
date: '2026-12-20'
scope: Wave 4b — nanopore biology, ClyA geometry/charge, analytes/forces, and COMSOL settings
---

### 2026-12-20 — Wave 4b scientific rigour audit (biology, ClyA, analytes, COMSOL)

- **Bibliography:** Added 31 verified entries to `bibliography/references.yaml` (83 → 114 total),
  covering primary nanopore structures (`song1996`, `wallace2000`, `peng2019`, `soskine2012`,
  `soskine2013`, `franceschini2016`, `tanaka2015`, `huang2017`, `huang2019`, `lukoyanova2015`,
  `faller2004`, `iacovache2016`, `goyal2014`), electrophysiology and analyte context (`montal1972`,
  `hille2001`, `park2006`, `kramers1940`), force-field/solvent models (`jorgensen1983`,
  `beglov1994`, `best2012`), software tools (`dolinsky2004`, `jurrus2018`, `olsson2011`,
  `callenberg2010`, `smart1996`, `michaudagrawal2011`, `phillips2005`, `humphrey1996`), and
  numerical methods (`douglas1973`, `taubin1995`, `schenk2004`). Added the ChemRxiv preprint
  experimental SI link (`10.26434/chemrxiv-2021-7gb4h`) to `huang2022`. Indexed all additions in
  `specification/12-references.md` (including a new `§12.6 Nanopore structures and experimental
  biology` subsection).
- **Mathematical and sign fixes:**
  1. `knowledge/04-clya-geometry-and-charge/03-fixed-charge-pipeline.md`: corrected the radial
     centroid shift `w²/(4 r_i)` at `w = 0.1 nm`, `r_i = 1.6 nm` from `0.6 pm` to **`1.56 pm`**.
  2. `knowledge/04-clya-geometry-and-charge/13-tier-3-test-evidence-the-charged-tube.md`: corrected
     the azimuthal-mean areal peak shift from `w²/2r` (`8.7 × 10⁻⁴ nm`) to **`w²/(4r)`**
     (`4.3 × 10⁻⁴ nm`) for `2πr ρ̄_i(r) ∝ r^(1/2) exp(−(r − r_i)²/w²)`.
  3. `knowledge/05-analyte-and-forces/06-from-energy-landscape-to-rates-no.md`: fixed the missing
     minus sign and factor of `e` in `E_ext(z)` so the piecewise profile is continuous at
     `z = −3 nm` and satisfies `F_z = −dE_ext/dz = e N_tot V_b / L`.
  4. `knowledge/05-analyte-and-forces/10-gaps-and-ambiguities.md`: added the explicit `dk/dV_b = 0`
     derivation of `V_thresh` / `|V_thresh|` and noted both 25 °C (`kT/e = 25.69 mV`) and the
     experimental 28 °C (`kT/e = 25.95 mV`).
- **Unverified claims reconciled:** Cleared all 28 bare `(unverified)` markers across
  `knowledge/03-nanopore-biology/` (MspA via `faller2004`, aerolysin via `iacovache2016`, CsgG
  added via `goyal2014`, ClyA-RR at 0.15 M via `franceschini2016`) and
  `knowledge/05-analyte-and-forces/` (charge-location sensitivity via `willems2019`; all 24
  main-text and experimental PlyAB+Hb items via `huang2022` PMC9541544 and ChemRxiv preprint SI
  Tables S2–S3, fixing `~64 kDa` → `64.5 kDa` and `Lukoyanova & Kondos 2015` → `Lukoyanova et al.
  (2015)`). Remaining paywalled SI-only details in `11-correction-continuum-force-computation.md`
  are explicitly tagged `[unverified — OPN-03 / paywalled SI]`, and `huang2020` (`PMC7227020`)
  PlyAB variant definitions are recorded.
- **COMSOL settings:** Added bibliography citations across
  `knowledge/09-comsol-reference-settings/{00,03,04,05,06,07}*.md` and
  `specification/b-comsol-settings.md`.
