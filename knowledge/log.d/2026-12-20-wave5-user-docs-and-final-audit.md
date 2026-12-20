---
date: '2026-12-20'
scope: Wave 5 — user documentation pass and final repository audit
---

### 2026-12-20 — Wave 5 scientific rigour audit (user docs and final audit)

- **Scope:** Documentation-only edits across `README.md`, `docs/`, and `examples/*/README.md`
  (no changes to `src/`, `tests/`, `.claude/scripts/`, or `bibliography/references.yaml`, and no
  changes to `<!-- example: ... -->` markers or `console` blocks; note that
  `.github/scripts/prose-only.sh` exits `1` because `examples/*/README.md` are executed by
  `tests/tier2/test_examples_*.py`). All 114 bibliography entries were already present and matched
  `specification/12-references.md`.
- **Sign bug fixed:**
  - `docs/guide/outputs.md`: corrected the unequal-reservoir reversal potential instruction from
    "junction potential plus electrode offset; subtract `electrode_offset_V`" to
    `E_rev = E_j − electrode_offset_V` (junction potential **minus** electrode offset), instructing
    users to **add** `electrode_offset_V` when comparing against literature values that already
    removed the electrode offset (matching `specification/04-physics.md` PHY-09,
    `knowledge/02-electrokinetics-background/plancks-limit-and-the-reversal-potential.md`, and
    `src/nanopnp/post/reversal.py`).
  - `docs/guide/case-files.md`: clarified that `V_T ln(c_trans / c_cis)` enters the solution
    potential difference (`φ_S,trans − φ_S,cis = V_bias + V_T ln(c_trans / c_cis)`).
- **Citations and links added (without equations or internal IDs in user-facing guides/examples):**
  - `README.md`: linked `willems2020`, `dolinsky2004`, and `olsson2011`; added a *Bibliography* row
    to the *Documentation* table; aligned the BibTeX key `willems2020accurate` → `willems2020` and
    added `number = {32},` to match `docs/project/citing.md` and `bibliography/references.bib`.
  - `docs/index.md`, `docs/model/index.md`, `docs/reference/corrections.md`,
    `docs/project/index.md`, and `docs/project/physics-models.md`: linked `willems2020`,
    `willems2021thesis`, `willems2020comsol`, `borukhov1997`, `gavish2016`, `zhang1996`,
    `simakov2010`, and `baker2001`, and added *Bibliography* links.
  - `docs/guide/{outputs,case-files,charge,geometry,structures,stabilisation,provenance,sweeps,meshes}.md`:
    added concise reference-style citations (`planck1890`, `hughes2000`, `willems2020`,
    `willems2020comsol`, `borukhov1997`, `dolinsky2004`, `jurrus2018`, `olsson2011`, `best2012`,
    `li2013`, `taubin1995`, `douglas1973`, `stern1924`, `debye1923`, `michaudagrawal2011`,
    `mueller2009`, `song1996`, `faller2004`, `brooks1982`, `galeao1988`, `docarmo1991`,
    `taylor1973`, `siwy2006`, `roache1994`, `celik2008`).
  - `examples/{01-quickstart,02-charged-pore,03-iv-sweep,05-clya-reference,06-pdb-to-mesh,07-pdb-to-charged-run}/README.md`:
    added citations (`willems2020`, `willems2020comsol`, `siwy2006`, `daiguji2005`, `mueller2009`,
    `dolinsky2004`, `olsson2011`) while preserving all `<!-- example: ... -->` markers and `console`
    blocks verbatim.
- **British spelling fixes:**
  - `docs/guide/structures.md`: `α-hemolysin` → `α-haemolysin` and `toward` → `towards`.
  - `examples/06-pdb-to-mesh/README.md`: `toward` → `towards`.
- **Audited clean (no edits needed):** `docs/getting-started.md`, `docs/project/citing.md`, and
  the diagnostic wall-current density figures in `docs/guide/outputs.md` (`9.5 % / 5.1 %` at
  `0.35 nm`, `2.2 % / 1.7 %` at `0.1 nm`).
- **Final repository audit:** Zero bare `(unverified)` / `UNVERIFIED` physics markers remain in
  `specification/`, `knowledge/{01..06,08,09}*`, `README.md`, `docs/{index,getting-started}.md`,
  `docs/{guide,examples,reference,model}/`, `docs/project/{citing,physics-models}.md`, `examples/`,
  or `notebooks/` (only software metadata notes in `knowledge/07-software-stack/`, audit-history
  prose in `knowledge/log.d/`, and explicitly marked paywalled SI notes remain).
