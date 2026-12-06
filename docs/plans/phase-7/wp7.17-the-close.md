# WP7.17 — The close of Phase 7: the comparison with the paper, the end-of-phase report and v0.8.0

**Status: delivered, 6 December 2026.**
ClyA-AS with the paper's 50 charge frames converges at all 27 points; the current and conductance lie within 1.2 % of
the paper's, the transport number within 0.0019, the water flow within 1.1 %, the rectification within 1.5 %, and the
current moves 0.003 % across three meshes, its error bar 0.009 %, verdict `no-order` (BC8; RUL-7.17-1 to RUL-7.17-3;
item 2's Outcome; [the record](../../project/paper-comparison.json)). The comparison gates nothing; the author read
about 1 % as excellent. The five points on the generated outline are refused at one histidine's registration,
[REV-7.17-1](../../project/review/REV-7.17-1.md) (RUL-7.17-5). REV-7.12-1 and REV-7.18-3 are fixed, the five other items
placed (RUL-7.17-4). The Phase 7 plan's *End-of-phase report* holds the numbers run again on this tree; two speed-up
costs over their limit on 24 cores are [REV-7.17-2](../../project/review/REV-7.17-2.md). The ship adds the platforms,
QR-07's whole solve, the fold and `CITATION.cff`; the merge takes `v0.8.0`. The knowledge:
[the first comparison with the paper](../../../knowledge/08-validation-benchmarks/the-first-comparison-with-the-paper.md).

Drafted 5 December 2026 by Fable 5.2 at high effort under `/np-carry`, on
`ddc70e48` (WP7.16's merge, `v0.8.0-alpha.17`); the rulings recorded and the items written by a second helper on
Fable 5.2, the first solves read by a third on Opus 5.5 and RUL-7.17-5 recorded by a fourth on Opus 5.5, all at high
effort. Inherits §8.2.53 BC8, RUL-P7.1-5, RUL-P7.1-7, RUL-P7.1-8 and §8.2.4 D6.

The [Phase 7 plan](phase-7-library-foundations.md)'s WP7.17 entry sets this scope; `SPECIFICATION.md` governs, and
where it and this plan disagree this plan is wrong. Identifiers are pointers into it.

## In brief

**What changes.** Phase 7 closes and version 0.8.0 is released. For the first time the program solves the paper's
own pore, ClyA-AS with its fixed charge, at 27 points: nine voltages at each of three salt concentrations. The
close's report sets the current, the conductance, the ion selectivity, the rectification and the water flow beside
the paper's published values, and the current beside the measured one, in bands and not as a pass or a fail. Five
points are solved once more on the pore shape the program builds itself from the simulation's snapshots. Two small
review items are fixed, and five are placed for later phases.

**Cost.** One session, two to four agent hours and about five touches, as Phase 6's carried packages measured.
Three to four machine hours, within the six ruled. No cost to a user.

**What could go wrong.** A point may not converge; the report then says so in its row, and the others stand. The
program's own pore shape has never been solved with its charge; a refusal there is reported and the 27 rows stand.
A large gap from the paper would show in the bands, and the pull request would name it before you merge. The measured column
may be read as a verdict; it has no agreed tolerance until Phase 12.

**Your call.** You ruled four decisions: the pore and its charge, the charge files relabelled for the program's own
pore shape, the measured currents beside the published values, and the seven open items. The plan's merge approves
it.

## Execution brief

Scope: the phase plan's WP7.17 entry, its twelve criteria and its *End-of-phase report*. Depends on WP7.16,
merged. Pointers: BC8, RSK-15, NUM-24's sign, FR-46, VER-93, VER-99, §8.4.6. The rulings:
[the record](../../../specification/history/wp7.17-the-close.md), RUL-7.17-1 to RUL-7.17-5.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1. The pore the comparison solves** | ClyA-AS, never 2WCD. The shipped reference outline (`inputs.profile`) with the paper's 50 charge frames (`inputs.pqr`), each frame's protomers relabelled chains A to L, in the frozen cases' electrolyte, physics and numerics; the frozen files stay as written. The five frozen points once more on the outline stages 1 to 5 build from the trajectory, the same file beside `structure:`, so that the two columns differ in the outline alone | Ruled by the author (RUL-7.17-1, RUL-7.17-2, RUL-7.17-5); the generated case's keys decided by the plan |
| **D2. The grid** | 27 solves: 0.05, 0.5 and 3 M at ±200, ±150, ±100, ±50 and +10 mV, one sweep rooted at +10 mV. The five frozen points are members; four opposite pairs a salt give the rectification | RUL-P7.1-7; NUM-26 divides by the current, so no zero bias. Decided by the plan |
| **D3. The published values** | The paper's COMSOL table of the ePNP-NS model: current, conductance and water flow, the transport number and the rectification derived from its currents. Each column is declared with its unit and sign before it is read. Only the 27 rows and the figure are committed | §8.2.4 D6; VAL-16's NOTE. Decided by the plan |
| **D4. What is set beside ours** | At the 21 rows from −150 to +150 mV, the measured current with its standard deviation, on the figure too. Ours and the published value each get their relative difference from it, in D5's bands; no verdict | Ruled by the author (RUL-7.17-3) |
| **D5. The bands and the bar** | Registered here, before any run. Current, conductance, rectification and water flow by `\|ours − published\| / \|published\|`: within 1, 2, 5, 10 or 20 %, or over; an edge takes the tighter band. The transport number by `\|ours − published\|`: within 0.005, 0.01, 0.02 or 0.05, or over. FR-46's bar from `Session.mesh_error` at 0.5 M and +50 mV, three meshes at a ratio of 1.25. No band passes or fails | BC8; RUL-P7.1-7; RUL-P7.1-8. Decided by the plan |
| **D6. The stabilisation mode** | `none` on P2 potential, concentrations and velocity with P1 pressure, the frozen cases' rung 0, named in the table | BC8. Settled |
| **D7. The machine time** | One worker on every core: a second worker pins each to one thread. Projected 3.1 to 3.9 hours; over six the sweep runs 0.5 M alone and the report says so | RUL-P7.1-7. Settled; the worker count decided by the plan |
| **D8. The reference folder** | `$NANOPNP_REFERENCE_DATA` where set; else `<git dir>/wp7.17/reference/`, built from the author's two repositories, which the session only reads. About 0.5 GB, outside the tree | §8.2.4 D6. Decided by the plan |
| **D9. The seven open items** | REV-7.12-1 fixed: a manufactured solution's sources refuse a fit outside its range or off its branch. REV-7.18-3 fixed: VER-93 (c) loses its two schema cases and their words; VER-47's test stays, a guard of the case file's provenance. REV-7.09-1 and REV-7.15-1 to REV-7.15-3 `accepted` for Phase 12; REV-7.16-1 `deferred` to stage 3's next package | Ruled by the author (RUL-7.17-4); each fix's shape decided by the plan |
| **D10. The report and the release** | The build fills each number of the *End-of-phase report* that runs on its tree, with its command; another names its record. The ship adds the platform legs, QR-07's whole solve, the fold and `CITATION.cff`; the pull request is a draft until then | `np-ship/phase.md`, step 3; RUL-P7.1-5. Settled |
| **D11. The comparison's code** | A kept module, `validation/paper.py`, run with `python -m`: it writes the cases and sweeps, and from the collected sweeps `docs/project/paper-comparison.json` and `.svg`. Matplotlib is imported inside the figure's function | Phase 12's VAL-16 starts from it. Decided by the plan |
| **D12. Lanes** | Serial | Serial 160 minutes; lanes of the module (45) and the two fixes (40), 135. The saving, 25, is under 30. Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `ddc70e48`.

**D1.**

- `docs/validation/cases/clya-*.case.yaml`, the five frozen cases: schema `nanopnp/case/v0.6`, `inputs.mesh` alone,
  no `inputs.charge` and no `inputs.pqr`. `pipeline/run.py` deposits no charge for such a case, so each solves an
  uncharged ClyA-AS outline.
- The published values are of ClyA-AS at −72 e: at 0.05 M and +50 mV the paper's transport number is 0.941, and the
  bulk's is 0.35 (`knowledge/04-clya-geometry-and-charge/06-validation-targets.md`).
- `data/geometry/clya_reference_profile.yaml` is the ClyA-AS reference outline. A case naming it as `inputs.profile`
  has its mesh generated by stage 6, so `numerics.mesh.size_scale` moves it and `Session.mesh_error` runs on it; a
  case naming `inputs.mesh` cannot (`sweep/plan.py` reads no wall size for it, and `post/mesh_error.py`'s
  `MIN_GROWTH` refuses three equal meshes).
- The paper's charge frames are `prod5_protein_aligned_100ps_01` to `_99.pdb.pqr` in the author's
  `will2018-data/md_data/prod5_trajectory_last_10ns/prod5_trajectory_last_10ns.7z`; frames 50 to 99 are the paper's
  50 (`tests/tier3/test_charge_archive.py:ARCHIVED`). Each is PDB2PQR 2.1.1 at pH 7.5 with CHARMM, 54,075 atoms,
  −72 e.
- Probed: that outline with the 50 frames bundled as models of one PQR file, as
  `test_charge_archive.py:_bundle` writes it, runs `nanopnp run --upto charge` in 2 min 35 s on 24 cores: the mesh
  44,316 elements, the published mesh's count; the charge −72 e, producer leg −6 × 10⁻¹⁵, consumer leg 2 × 10⁻¹⁴,
  solid share 0.929. The case, the bundle and the store are in `<git dir>/wp7.17/`.
- The reference model's own charge table, `prod5_clya_charge`, is refused on this mesh by
  `charge/fields.py:check_conservation` (consumer leg 0.99 % against 0.1 %; VAL-15).
- `tests/tier3/conftest.py:ENSEMBLE_CASE` is the route from the trajectory (`prod5_clya_as.pdb` and `.dcd`, 50
  frames, C12); both files are in `will2018-data/md_data/`. Its deposit takes about 16 minutes.

**D2.**

- `docs/sweeps/phase1-reference.sweep.yaml` roots its bias axis at a small bias and its salt axis at 0.05 M, and
  holds no zero bias (NUM-26).
- `docs/validation/comsol-ladder.sweep.yaml`'s `case` axis reproduces the frozen points by salt and bias alone.
- The paper's table holds 21 concentrations by 35 biases; 50, 500 and 3,000 mM and each of the nine biases are rows.
- A sweep collects `rectification` from members whose biases are exactly opposite (§5.3.1's NOTE on `outputs`).

**D3.**

- The author's two repositories, `will2018-data` and `phdthesis-data`, are read at `/home/willemsk/repos/`.
- `will2018-data/figure_data/conductance/fluxes_v8_NaCl_ePNP-NS_5mM_to_5M_-500mV_to+500mV.csv`: 735 rows; its
  header names the model `npgrid_clya_v8_NaCl.mph`, COMSOL 5.4.0.295, 18 February 2019, and the expression
  `F_const*(tds.z_cpos*tds.ntflux_cpos+tds.z_cneg*tds.ntflux_cneg)`. Columns: `c_salt (mM)`, `V_bias (mV)`,
  `current (pA)`, `current_cation (pA)`, `current_anion (pA)`, three conductances in nS, `current_water (nm^3/ns)`
  and `conductance_water (nm^3/(ns*V))`.
- `phdthesis-data/notebooks/transport/data/comsol/conductance_data_all.csv`, dataset `ePNP-NS`: the paper's 735 rows to
  4 × 10⁻¹⁶, with the rectification and the transport numbers.
- The same folder holds the classical model, three ablations and `fluxes_exp_25C.csv`, the measured currents
  (D4).
- §6.7's NOTE: our current is positive from trans to cis, referenced to the grounded cis electrode. The paper's is
  positive at a positive bias, 211.8 pA at 0.05 M and +200 mV, with G(+200)/G(−200) = 1.64 there.
- `uv run nanopnp --env` prints `reference none (NANOPNP_REFERENCE_DATA=unset)` here.

**D5, D7.**

- `api/sweep.py:mesh_error` takes `meshes` (three at least) and `ratio` (1.1 at least), and solves the case's own
  mesh first; the ladder's sizes are `size_scale / ratio**k`. The machine has 24 cores and 15 GiB.
- The timing run, `$G/first-solves.sh`, one worker: the centre case cold, 670 s and 3.32 GiB at peak; the sweep's
  points 0 to 2 cold, 301, 539 and 596 s; point 3 warm, 77 s. At a ratio of 1.25 the finest mesh has 2.44 times the
  elements, 12.7 GiB were the whole peak to grow as n^1.5. The projection: 1,436 s cold and 24 warm at 77 to
  200 s; the generated outline's stages 1 to 5, its charge and five cold solves, about 4,300 s; the ladder, about
  3,700 s.
- Point 2, 3 M: `materials/electrolyte.py` clamps the Na⁺ concentration correction at 5.3 M at 1,927 samples, the
  peak 7.2 M; logged, and the row's `clamp_activations`.

**D9.**

- `docs/project/review/`: seven files read `status: open`: REV-7.09-1 (medium), REV-7.12-1 (low), REV-7.15-1 to
  REV-7.15-3 (medium), REV-7.16-1 (low), REV-7.18-3 (low). Each holds its reviewer's recommendation.

**D10.**

- `CITATION.cff`: `version: 0.7.0`. `CHANGELOG.md`: `[Unreleased]`, then `[0.7.0]`. `changelog.d/` holds 19 files
  and `knowledge/log.d/` 17, their READMEs among them.

**D1, at the second helper.**

- §5.3.1's NOTE on `inputs.pqr`: it stands beside `structure:`, and there holds exactly the ensemble's frames, in
  order. `frames: {count: 50}` selects DCD frames 48 to 97, which are PQR frames 50 to 99
  (`knowledge/04-clya-geometry-and-charge/01-geometry-pipeline-as-executed.md`, §1.1).
- `tests/tier3/test_val05_ensemble.py:GEOMETRY` is `{density: {atoms: as_loaded}, membrane: {centre_z_nm: 0.0}}`.
  The author ran it on 30 September 2026: the generated outline's uncharged frozen-case conductance is 4.40 % under
  the reference outline's, on 45,272 triangles; stages 1 to 5 took 12 min 54 s (the same note, §1.5).
- `nanopnp validate case` passes both cases of `<git dir>/wp7.17/`. Their resolved
  `numerics` equals the frozen cases' block: P2, P2, P2, P1; `none`; `default_ladder`; rtol 10⁻⁶; UMFPACK.
- `nanopnp sweep plan` of `<git dir>/wp7.17/clya-as-close.sweep.yaml` takes 10 s: 27 points in five waves, one
  mesh of 44,316 elements at every salt and one charge build. Points 0 to 2 are 0.05, 0.5 and 3 M at +10 mV, cold:
  a warm start cannot cross the salt axis. Point 3 is 0.05 M at −50 mV, warm from point 0.
- `nanopnp sweep run --help`: above one worker, each is pinned to one thread. With one, the solve assembles on
  every core (QR-07's NOTE on threads).
- The generated case refuses at its charge: `charge/protonation.py:_supplied` maps the frames' chain letters to the
  ensemble's (`_rechain`), then `_residue_mismatch` finds frame 0 "lacks the ensemble's GLU 7 of chain 'A'". The
  paper's frames name all twelve protomers `P`, their fifth whitespace field: each line runs one column right of
  the PDB's, so `charge/pqr.py:_columns` reads no atom and `_fields` reads them all. `prod5_clya_as.pdb` names A to L.
  Relabelled A to L at each fall of the residue number, frame 0 matches the PDB's 3,432 residues and each protomer's
  C-alpha centroid within 1.5 Å. `_register` matches atoms by chain, refusing a wrong order; without `structure:`,
  `_supplied` checks no residue.
- At 0.5 M and +50 mV, `run-centre/run.json`: `current_A` +245.4 pA, `eof_m3_s` +0.577 nm³/ns, `transport_number`
  0.6557, a scalar, the cation's share. At 0.05 M and −50 mV both are negative and `conductance_S` positive, as in
  the paper's columns. A `dataset.json` row holds `status`, `quantities` with
  `run.json`'s keys, `seconds` and `warm_start`.

**D4.**

- `fluxes_exp_25C.csv`: 305 rows after five `%` lines; columns `c_salt (mM)`, `V_bias (mV)`, `Current (pA)`,
  `Current SD (pA)`, `Conductance (nS)`, `Conductance SD (nS)`. At 50, 500 and 3,000 mM it holds −150, −100, −50,
  +10, +50, +100 and +150 mV: 21 rows of the grid. The conductance's deviation is negative at a negative bias.
  At 500 mM and +50 mV: 249.97 ± 3.62 pA. `fluxes_exp_25C_0corrected.csv` beside it is not read.

**D9, at the second helper.**

- `validation/mms.py:_SympyOps.where_positive` records each branch's condition and `clip` is the identity;
  `ManufacturedSolution.branch_conditions` returns the conditions and `coefficients.driver_M` the fit's driver.
  `sources` checks neither. `tests/tier2/test_mms.py:_assert_in_the_fits_range` checks both on a grid of 41 radii
  by 81 heights, called for the three solutions with `varying`; `ManufacturedSolution.polynomial` is called with
  `varying` four times, all in that file.
- `tests/tier1/test_names.py:test_ver93_c_a_name_no_name_or_held_twice_is_refused_by_the_schema` is VER-93 (c)'s
  two schema cases. `tests/tier1/test_case_schema.py:test_ver47_v08_validates_v06_reads_as_its_upgrade_and_another_identifier_is_refused`
  is the other test the item names.

**D10, at the second helper.**

- `np-ship/phase.md`, step 3, runs the fold, sets `CITATION.cff`, dispatches the platforms and times QR-07's whole
  solve: none is a build item. The build writes its own notes for the fold.
- `tests/conftest.py` prints each walk's largest relative drift in pytest's summary. Nine files of `tests/` read
  the stability golden; `tests/data/ledger.json` holds VER-98, VER-99, VER-100, VER-18 and eight more cases, written
  by `uv run just ledger`. `tests/tier2/test_reversal_potential.py` logs its numbers at INFO;
  `tests/tier1/test_field_read.py` logs none. WP7.15's trial file is deleted: its numbers are its Outcome's.
- `open:` stands in 14 lines of `holds-now.yaml` that name Phase 7 and in the `.holds.yaml` files of `wp7.01` to
  `wp7.16` and `phase-7.1`. RUL-P7.1-1 (Phase 8's amendment), BC14 (Phase 10), AM2's Phase 12 part and RUL-7.01-6
  (the nightly run) name a later owner.

**D11.**

- `validation/speedup.py`: `main` with legs, `RECORD_PATH = Path("docs/project/speed-up.json")`,
  `--repository`, and `# pragma: no cover` on each function that runs a solve. `docs/project/modularity-layering.yaml`
  holds `validation` to `api`, `core`, `io`, `post` and `sweep`, static; none to `plot`. `pipeline/run.py` and
  `api/sweep.py` import Matplotlib inside a function.
- A sweep's folder, `<store>/sweeps/<name>-<hash12>/`, holds `plan.json`, and after `sweep collect --csv`
  `dataset.json` (`rows`, `rectification`, `mesh_error` where asked) and `dataset.csv`.
- The record keys: `current_A`, `currents_A`, `conductance_S`, `transport_number`, `eof_m3_s`
  (`post/outputs.py`). `post/qoi.py:rectification_ratio` is `|I(+V)| / |I(−V)|`.
- `core/paths.py:reference_file(name)` reads `$NANOPNP_REFERENCE_DATA/<name>`, flat.

### Implementation details

**The reference folder (item 1).** `R` is `$NANOPNP_REFERENCE_DATA`, or `$G/reference` with
`G=$(git rev-parse --absolute-git-dir)/wp7.17`. It holds, flat: `prod5_clya_as.pdb` and `prod5_clya_as.dcd`
(links into `will2018-data/md_data/`); `prod5_protein_aligned_100ps_50.pdb.pqr` to `_99.pdb.pqr` (from the `7z`
archive of D1's grounding); `fluxes_v8_NaCl_ePNP-NS_5mM_to_5M_-500mV_to+500mV.csv` and `fluxes_exp_25C.csv`
(links into `will2018-data/figure_data/conductance/`). Every command below runs with `NANOPNP_REFERENCE_DATA=$R`.

**`validation/paper.py` (item 1).** Constants: `RELATIVE_BANDS = (0.01, 0.02, 0.05, 0.10, 0.20)`,
`TRANSPORT_BANDS = (0.005, 0.01, 0.02, 0.05)`, `SALTS_M`, `BIASES_V`, `FROZEN_POINTS`, the two file names,
`RECORD_PATH`, `FIGURE_PATH`, and `PUBLISHED`, a table from our record key to the column's name, its factor to
SI and its sign: pA to A, nS to S, nm³/ns to m³/s (10⁻¹⁸); each sign +1, the paper's being ours (D1's
grounding). Functions:

- `band(difference, edges)` returns the first edge the difference does not pass, or `None` beyond the last.
- `read_published(path)` and `read_measured(path)` skip `%` lines, check the header against the declared names
  and return rows keyed by `(concentration_M, bias_V)` in SI and
  in our sign. The published transport number is `current_cation / current`; the rectification is
  `rectification_ratio` of the published currents at each opposite pair.
- `write_cases(directory)` writes four files. `clya-as.case.yaml`: the frozen centre case's `electrolyte`,
  `boundary_conditions`, `physics`, `numerics` and `outputs` read from
  `docs/validation/cases/clya-0.5M-plus50mV.case.yaml`, schema `nanopnp/case/v0.8`, `inputs.profile` from
  `core.paths.profile_file("clya_reference_profile")` and `inputs.pqr` the 50 frames bundled into
  `directory/clya-as-frames-50-99.pqr` as `_bundle` writes them, the chain field of each `ATOM` line A, the next letter at
  each fall of the residue number, twelve a frame or it raises. `clya-as-generated.case.yaml`: the same, with
  `structure:` and `geometry:` as `<git dir>/wp7.17/clya-as-generated-0.5M-plus50mV.case.yaml` has them and no `inputs.profile`.
  `clya-as-close.sweep.yaml`: as `<git dir>/wp7.17/clya-as-close.sweep.yaml`. `clya-as-generated.sweep.yaml`: one
  axis `case`, origin 2, with `comsol-ladder.sweep.yaml`'s five assignments.
- `compare(dataset, generated, published, measured, bar)` returns the record: `schema`
  (`nanopnp/paper-comparison/v0.8`), `commit`, `machine`, `stabilisation`, `elements`, each reference file's name
  and SHA-256, the bands, `rows`, `rectification`, `mesh_error` and `machine_seconds`. A row holds
  `concentration_M`, `bias_V`, `status`, `clamp_activations`, and per quantity `ours`, `published`, `difference` and `band`; where
  measured, `measured_A`, `sd_A` and the two bands of D4; at a frozen point, `generated` with its own `ours` and
  `band`. A member whose status is not `ok` gives a row with its status and no numbers.
- `figure(record, path)`: three panels, one a salt: the current against the bias, ours a line with markers, the
  published a dashed line, the measured points with error bars, the generated outline's points.
- `main`: legs `cases --out DIR`, `bar --case FILE --store DIR --out FILE` (D5's ladder through
  `Session.mesh_error`, `meshes=3`, `ratio=1.25`) and `table --sweep DIR --generated DIR --bar FILE`, which writes the record and the figure.

**The runs (item 2), one `RUN`.** Each output goes to a log under `$G`; `W=$G/cases`, `S=$G/store`:

```bash
uv run python -m nanopnp.validation.paper cases --out "$W"
uv run nanopnp sweep plan "$W/clya-as-close.sweep.yaml" --store "$S"
uv run nanopnp sweep run "$S/sweeps/<its folder>/plan.json" --store "$S" -v
uv run nanopnp sweep collect "$S/sweeps/<its folder>/plan.json" --store "$S" --csv
```

Then the same three for `clya-as-generated.sweep.yaml`, then `paper bar`. `$G/store` holds the timing run's
stages; the relabelled bundle's charge and solves run anew. `paper table` follows in the item's own helper.

**The two fixes (items 4 and 5).** `ManufacturedSolution` gains `radius_nm` and `length_nm`, refused as missing
where `varying` is not empty, and `polynomial` passes them through. A public
`assert_in_the_fits_range(driver, conditions, validity_M, radius_nm, length_nm)` evaluates on 41 radii by 81
heights and raises `ComputedValueError`, naming the driver's range or the condition; `sources` calls it where
`varying` is not empty. The test file's own `_assert_in_the_fits_range` and its three calls go. VER-99's NOTE ends
"which the sources check on the domain". Item 5 deletes the first test of D9's grounding and, wherever
`specification/` holds them, VER-93 (c)'s words "and a value that is no name and two keys of one value by the
schema, each naming `physics.names`,".

**The report's numbers (item 7).** Written into the phase plan's `## End-of-phase report`, each beside its command:

| Line | Source |
|---|---|
| The walks' and guards' drift | `uv run pytest --nightly -n 4 -rP` over the nine files of D10's grounding: the summary's table. A `RUN` |
| The quadratic's read error | `uv run pytest tests/tier1/test_field_read.py -k ver91`; it logs no number, so the report gives the bound it holds |
| The ledger's rows; the orders and bars | `uv run just ledger`, then `tests/data/ledger.json`; a moved file is committed |
| The reversal potential | `uv run pytest tests/tier2/test_reversal_potential.py -rP --log-level=INFO` |
| The trial | WP7.15's Outcome, named as a record |
| The speed-up's costs, the tube's time | `uv run python -m nanopnp.validation.speedup tube`, then `walks`, each with `--out "$G/speed-up.json"`. A `RUN`. QR-07's whole solve is the ship's |
| The comparison | `docs/project/paper-comparison.json`, its 27 rows as a table, its figure and its machine seconds |
| The dependencies | WP7.01's Outcome, named as a record |
| The phase's cost | Each package's pull request, its **Measured** lines, against §8.3's estimate |

The two `RUN`s of this item are one hand-back, in sequence, so that no timing shares the machine.

### Work items

- [x] 1. `src/nanopnp/validation/paper.py` and `tests/tier1/test_paper_comparison.py`: the readers, the bands, the
  cases, the record and the figure; the reference folder built (D1 to D5, D8, D11); done when
  `tests/tier1/test_paper_comparison.py` passes. **Executor:** main
  > **Outcome — the module as built.** `compare` takes the commit, machine, stabilisation, element count and the
  > reference files' digests as `context`, and sorts its rows by salt and bias; `markdown(record)` writes the rows
  > and the rectification as the report's tables (`table --markdown FILE`); the figure adds a lower row, each
  > current over the paper's less one, the 5 and 20 % bands dotted. Read on the timing run's four solved points,
  > the current is within 0.1, 0.9, 1.1 and 0.3 % of the paper's.
- [x] 2. The comparison's runs: the 27 points, the five on the generated outline and the centre's bar, then
  `docs/project/paper-comparison.json` and `docs/project/paper-comparison.svg` (D1, D2, D5 to D7); done when the
  record holds 27 rows, each solved or with its status, and the code and review say so. A row over 20 % is named in the
  pull request's In brief.
  **Executor:** main, the runs a `RUN`
  > **Outcome — 27 of 27 solved, the generated outline refused.** One worker, 24 cores, at `fd681b03` (`de1efb60` once
  > landed on `main`), 6 December 2026: the sweep 3,110 s and 3.75 GiB at peak, the generated sweep 117 s, the bar
  > 2,710 s and 7.71 GiB; the whole `RUN` 1.6 hours against the projected 3.1 to 3.9. Every row is `ok`, stabilisation `none`,
  > 44,316 elements. Against the paper: the current and conductance within 1.2 %, all at 0.05 M within 1.0 %, all at 3 M
  > 1.1 %; the transport number within 0.0019; the water flow within 1.1 %; the twelve rectifications within 1.5 %. Our
  > current's magnitude is above the paper's at every row but 0.05 M from −200 to +10 mV, and the gap grows with the
  > salt. The 3 M rows clamp the Na⁺ correction at 1,517 to 2,321 samples (`clamp_activations`). The bar at 0.5 M and
  > +50 mV, meshes of 44,316, 64,398 and 95,852 elements: the current moves 0.003 %, verdict `no-order`, its bar
  > 2.2 × 10⁻¹⁴ A, 0.009 % of it; the 1 % gap from the paper is not this mesh's. Against the 21 measured currents, ours is
  > within 0.1 to 19.1 % and the paper's within 0.4 to 19.2 %; the largest, 0.05 M at +10 mV, sits in the 20 % band; no
  > row is over 20 %. The measured file gives 3 M at −150 mV a deviation of 0. The five generated points are `failed`:
  > the charge step refuses the bundle's registration to stage 1's frame, CG of HIS 292 of chain C 1.063 Å from every
  > heavy atom of its residue, the only heavy atom off in 33 of the 50 frames; recorded as
  > [REV-7.17-1](../../project/review/REV-7.17-1.md), and the 27 rows stand (RUL-7.17-2). The record and the figure are
  > `docs/project/paper-comparison.json` and `.svg`; `paper table --markdown` writes its tables.
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. REV-7.12-1: `src/nanopnp/validation/mms.py`, `tests/tier2/test_mms.py` and VER-99's NOTE, as
  *Implementation details* says; the item's file `fixed` (D9); done when `tests/tier2/test_mms.py` passes.
  **Executor:** main
  > **Outcome — as planned.** `tests/tier2/test_mms.py`: 9 passed in 54 s. The bulk above the range is 6 M on the
  > corrected solution; the test file keeps a `_corrected(model)` builder for it.
- [x] 5. REV-7.18-3: `tests/tier1/test_names.py` and VER-93 (c), as *Implementation details* says; the item's
  file `fixed`, saying why VER-47's test stays (D9); done when `tests/tier1/test_names.py` passes.
  **Executor:** main
- [x] 6. The records: REV-7.09-1 and REV-7.15-1 to REV-7.15-3 `accepted`, REV-7.16-1 `deferred`, each `ruling`
  gaining RUL-7.17-4 and its owner; each `open:` of D10's grounding whose package is merged dropped, a later
  owner kept; this record's four lines (D9, D10); done when `uv run .claude/scripts/decisions.py --check` passes.
  **Executor:** `general-purpose` on Sonnet, high effort
  > **Outcome — as planned, one line more.** `1c365416`: five review records, `holds-now.yaml` and 14 `.holds.yaml`
  > files; `decisions.py --check` passes. RUL-P7.1-7's `open: WP7.17, the close` went too, the comparison BC8
  > names. AM2 keeps its Phase 12 part, BC14 its Phase 10, RUL-P7.1-1 and RUL-7.01-6 their later owners; no value
  > ended empty.
- [x] 7. The *End-of-phase report* of `docs/plans/phase-7/phase-7-library-foundations.md`, by *Implementation
  details*' table, its criteria 2 to 12 each answered, and the plan's WP7.17 entry as delivered (D10); done when
  the code and review say so. **Executor:** main, two runs a `RUN`
  > **Outcome — written, two speed-up costs carried.** The `RUN` on `3b8ca49a` (`c6bece2c` once landed on `main`), one
  > step after the other: the drift 438 s (48 passed, the largest same-mesh drift 3.4 × 10⁻¹⁴), the tube 118 s, the
  > walks 251 s. The ledger moved by at most 9.7 × 10⁻⁹ relative and is committed. On 24 cores `union_deposit` is 10.2 %
  > of 2WCD's walk and `corrections` 5.1 % of the plan, over RUL-7.16-1's twentieth; `reduce_map` is 4.7 %, under. The
  > two are [REV-7.17-2](../../project/review/REV-7.17-2.md), `deferred` at the ship to the next package that touches stage 3;
  REV-7.17-1 is `accepted` for Phase 12 (the author's answers, as the reviewers recommended).
  > The phase's cost is summed from the seventeen pull requests' **Measured** lines: 54.2 agent hours and 98 touches,
  > the merges not among them.
- [x] 8. `changelog.d/wp7.17.md`, `knowledge/log.d/<date>-wp7.17.md`, the note
  `knowledge/08-validation-benchmarks/the-first-comparison-with-the-paper.md`, each number `[verified]` against
  the record, and `docs/plans/phase-7/current.md`;
  done when `uv run just docs` passes. **Executor:** main
  > **Outcome — reviewed, nine findings fixed, one left.** `np-reviewer` on PR #757, base `30f05203`, head `f7a30a2e`
  > (the branch after its land onto `main`), with the hunt's seven findings; its report is
  > [`docs/code_reviews/wp7.17.md`](../../code_reviews/wp7.17.md), its commits `9cf37f49` (four tests outside the test
  > scope dropped), `7578e18b` (stale shas in the records, in-code prose, the 0.009 % bar called the mesh's error,
  > zero-bias rows, the refusals of `compare` and the range gate) and `1dea3872` (the report). The tenth, that the
  > report's numbers ran on `3b8ca49a` and not on the landed tree, which adds `main`'s keying change and no solver
  > code, is not a row: the ship's platforms, whole solve and drift run on the head are its check. The package's cost,
  > whole and not summed, to the review (`usage.py --label carry`): 1 session, 13 sub-agents, 4.8 agent hours, 11
  > touches; `claude-fable-5-2` 0.15 M out and 18 M cached, `claude-opus-5-5` 0.36 M out and 45 M cached,
  > `claude-sonnet-5-5` 0.06 M out and 13 M cached, against the estimate of two to four agent hours and about five
  > touches. The author's view of the comparison ("Given the differences in tech stack and mesh with COMSOL, I would
  > say that ~1% difference is excellent!") is in the report.

### Verification

| Test file | Tier | Identifiers | Oracle and how it gets its object | Command |
|---|---|---|---|---|
| `tests/tier1/test_paper_comparison.py` | 1 | BC8; NUM-24's sign | Two-row tables written to `tmp_path` in the paper's and the measurement's layouts: each quantity reads in SI and in our sign, exactly. `band` at each edge and beyond the last. `compare` on a synthetic dataset of three rows, one not `ok`: its row holds the status and no number; a measured row holds both bands. The paper's row at 0.5 M and +50 mV, typed in the test, reads 243.09 pA, 4.862 nS and 0.6565 | `uv run pytest tests/tier1/test_paper_comparison.py` |
| `tests/tier2/test_mms.py` | 2 | VER-99, VER-98, VER-18 | The file's own fixtures, now passing the domain. Two new assertions: `sources` of the corrected solution at a bulk concentration above the fit's range raises `ComputedValueError`; `assert_in_the_fits_range` on the condition `RADIAL − 1` raises it, naming the condition. The marks of VER-18, VER-98 and VER-99 are unmoved | `uv run pytest tests/tier2/test_mms.py` |
| `tests/tier1/test_names.py` | 1 | VER-93 | The file's fixtures; the other cases of (c) stay | `uv run pytest tests/tier1/test_names.py` |

The comparison is recorded and gates nothing (BC8).

### Out of scope

- VAL-16's and VAL-17's tolerances, the reference model's own discretisation and the classical model: Phase 12.
- The fold, `CITATION.cff`, the platforms' run and QR-07's whole solve: `/np-ship phase 7`.
- REV-7.09-1 and REV-7.15-1 to REV-7.15-3: Phase 12. REV-7.16-1: the next package that touches stage 3.

### Open questions

None.
